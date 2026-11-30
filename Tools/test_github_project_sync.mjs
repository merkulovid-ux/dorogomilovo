/**
 * Fake-API unit & integration test for Tools/sync_github_project.mjs (Dogapp rule: test before real sync).
 */
import test from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawn } from "node:child_process";

function runChild(args, env) {
  return new Promise((resolvePromise, reject) => {
    const child = spawn(process.execPath, args, { env, windowsHide: true });
    let stdout = "";
    let stderr = "";
    child.stdout.on("data", (d) => { stdout += d.toString("utf8"); });
    child.stderr.on("data", (d) => { stderr += d.toString("utf8"); });
    child.on("error", reject);
    child.on("close", (status) => resolvePromise({ status, stdout, stderr }));
  });
}

test("sync_github_project creates issues, retries transient 503, sets Estimate/Status, and is idempotent", async () => {
  const workDir = mkdtempSync(join(tmpdir(), "dorogo-gh-sync-"));
  const backlogPath = join(workDir, "BACKLOG.md");
  const estimatesPath = join(workDir, "BACKLOG_ESTIMATES.json");

  writeFileSync(
    backlogPath,
    [
      "# Бэклог — Example Mapping",
      "",
      "## GITHUB-001 — Перенести проект в GitHub",
      "",
      "Статус: in_progress. Уточнение карты: examples_recorded.",
      "",
      "- 🔵 **GITHUB-001-R01**: Репозиторий и Project синхронизированы.",
      "",
      "## H4-003A — Детальная дворовая секция",
      "",
      "Статус: needs_review. Уточнение карты: open_questions.",
      "",
      "- 🔵 **H4-003A-R01**: 38 проёмов открыты.",
      "",
      "## PROCESS-074 — Проверка SHA кадров",
      "",
      "Статус: done. Уточнение карты: examples_recorded.",
      "",
      "- 🔵 **PROCESS-074-R01**: Манифест проверяет sourceSHA.",
      "",
    ].join("\n"),
    "utf8",
  );
  writeFileSync(
    estimatesPath,
    JSON.stringify({
      estimates: {
        "GITHUB-001": { sp: 2 },
        "H4-003A": { sp: 8 },
        "PROCESS-074": { sp: 1 },
      },
    }),
    "utf8",
  );

  const labels = new Map();
  const issues = [];
  const projectItems = [];
  let transient503Count = 0;

  const server = http.createServer(async (req, res) => {
    let raw = "";
    for await (const chunk of req) raw += chunk;
    const body = raw ? JSON.parse(raw) : {};

    const send = (status, data) => {
      res.writeHead(status, { "Content-Type": "application/json" });
      res.end(JSON.stringify(data));
    };

    if (req.url === "/graphql") {
      if (transient503Count === 0) {
        transient503Count += 1;
        return send(503, { message: "Temporary outage" });
      }
      const q = body.query ?? "";
      if (q.includes("projectV2(number:")) {
        return send(200, {
          data: {
            user: {
              projectV2: {
                id: "PVT_FAKE",
                fields: {
                  nodes: [
                    {
                      id: "FLD_STATUS",
                      name: "Status",
                      options: [
                        { id: "OPT_TODO", name: "Todo" },
                        { id: "OPT_IP", name: "In Progress" },
                        { id: "OPT_DONE", name: "Done" },
                      ],
                    },
                    { id: "FLD_EST", name: "Estimate", dataType: "NUMBER" },
                  ],
                },
              },
            },
          },
        });
      }
      if (q.includes("items(first: 100")) {
        return send(200, {
          data: {
            node: {
              items: {
                pageInfo: { hasNextPage: false, endCursor: null },
                nodes: projectItems,
              },
            },
          },
        });
      }
      if (q.includes("addProjectV2ItemById")) {
        const issue = issues.find((i) => i.node_id === body.variables.contentId);
        const item = {
          id: `ITEM_${projectItems.length + 1}`,
          content: {
            number: issue.number,
            title: issue.title,
            state: issue.state,
            labels: { nodes: issue.labels.map((name) => ({ name })) },
          },
          fieldValues: { nodes: [] },
        };
        projectItems.push(item);
        return send(200, { data: { addProjectV2ItemById: { item: { id: item.id } } } });
      }
      if (q.includes("updateProjectV2ItemFieldValue")) {
        const item = projectItems.find((it) => it.id === body.variables.itemId);
        if (body.variables.fieldId === "FLD_STATUS") {
          const map = { OPT_TODO: "Todo", OPT_IP: "In Progress", OPT_DONE: "Done" };
          item.fieldValues.nodes = item.fieldValues.nodes.filter((n) => n.field?.name !== "Status");
          item.fieldValues.nodes.push({ name: map[body.variables.optionId], field: { name: "Status" } });
        } else if (body.variables.fieldId === "FLD_EST") {
          item.fieldValues.nodes = item.fieldValues.nodes.filter((n) => n.field?.name !== "Estimate");
          item.fieldValues.nodes.push({ number: body.variables.estimate, field: { name: "Estimate" } });
        }
        return send(200, { data: { updateProjectV2ItemFieldValue: { projectV2Item: { id: item.id } } } });
      }
    }

    if (req.url.startsWith("/repos/merkulovid-ux/dorogomilovo/labels")) {
      if (req.method === "GET") {
        const name = decodeURIComponent(req.url.split("/labels/")[1] ?? "");
        return labels.has(name) ? send(200, labels.get(name)) : send(404, { message: "Not Found" });
      }
      if (req.method === "POST") {
        labels.set(body.name, body);
        return send(201, body);
      }
    }

    if (req.url.startsWith("/repos/merkulovid-ux/dorogomilovo/issues")) {
      if (req.method === "GET") {
        return send(200, issues);
      }
      if (req.method === "POST") {
        const issue = {
          number: issues.length + 1,
          node_id: `NODE_${issues.length + 1}`,
          title: body.title,
          body: body.body,
          labels: body.labels ?? [],
          state: "open",
        };
        issues.push(issue);
        return send(201, issue);
      }
      if (req.method === "PATCH") {
        const num = Number(req.url.split("/issues/")[1]);
        const issue = issues.find((i) => i.number === num);
        if (body.labels) issue.labels = body.labels;
        if (body.state) issue.state = body.state;
        const pItem = projectItems.find((it) => it.content.number === num);
        if (pItem && body.labels) {
          pItem.content.labels = { nodes: body.labels.map((name) => ({ name })) };
        }
        return send(200, issue);
      }
    }

    return send(404, { message: `Unhandled ${req.method} ${req.url}` });
  });

  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address();
  const env = {
    ...process.env,
    GITHUB_TOKEN: "fake-token-for-unit-test",
    GITHUB_OWNER: "merkulovid-ux",
    GITHUB_REPO: "dorogomilovo",
    GITHUB_PROJECT_NUMBER: "5",
    GITHUB_API_URL: `http://127.0.0.1:${port}`,
    GITHUB_SYNC_RETRY_BASE_DELAY_MS: "10",
    BACKLOG_FILE: backlogPath,
    BACKLOG_ESTIMATES_FILE: estimatesPath,
  };

  try {
    const run1 = await runChild(["Tools/sync_github_project.mjs"], env);
    assert.equal(run1.status, 0, run1.stderr + run1.stdout);
    assert.equal(issues.length, 3);
    assert.equal(projectItems.length, 3);
    assert.equal(transient503Count, 1);

    const ghItem = projectItems.find((it) => it.content.title.startsWith("GITHUB-001:"));
    assert.equal(ghItem.fieldValues.nodes.find((n) => n.field.name === "Status")?.name, "In Progress");
    assert.equal(ghItem.fieldValues.nodes.find((n) => n.field.name === "Estimate")?.number, 2);

    const h4Item = projectItems.find((it) => it.content.title.startsWith("H4-003A:"));
    assert.ok(h4Item.content.labels.nodes.some((l) => l.name === "needs-review"));
    assert.equal(h4Item.fieldValues.nodes.find((n) => n.field.name === "Estimate")?.number, 8);

    const procIssue = issues.find((i) => i.title.startsWith("PROCESS-074:"));
    assert.equal(procIssue.state, "closed");

    // Second run must be completely idempotent
    const run2 = await runChild(["Tools/sync_github_project.mjs"], env);
    assert.equal(run2.status, 0, run2.stderr + run2.stdout);
    assert.match(run2.stdout, /Created 0, added 0, statusUpdated 0, estimateUpdated 0, labelUpdated 0/);
  } finally {
    server.closeAllConnections?.();
    await new Promise((resolveClose) => server.close(resolveClose));
    rmSync(workDir, { recursive: true, force: true });
  }
});
