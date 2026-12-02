/**
 * Fake-API unit & integration test for Tools/sync_github_project.mjs (100% Dogapp parity — GITHUB-002).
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

test("sync_github_project syncs 5-column Status, Priority, Size, Estimate, Iteration, Milestone, retries 503, and is idempotent", async () => {
  const workDir = mkdtempSync(join(tmpdir(), "dorogo-gh-sync-"));
  const backlogPath = join(workDir, "BACKLOG.md");
  const estimatesPath = join(workDir, "BACKLOG_ESTIMATES.json");
  const eventsPath = join(workDir, "SPRINT_EVENTS.json");

  writeFileSync(
    backlogPath,
    [
      "# Бэклог — Example Mapping",
      "",
      "## GITHUB-002 — Настроить GitHub на 100%",
      "",
      "Статус: in_progress. Уточнение карты: examples_recorded.",
      "",
      "- 🔵 **GITHUB-002-R01**: Все 17 полей синхронизированы.",
      "",
      "## H4-007 — Правка кладки Q07 и подъездов",
      "",
      "Статус: needs_review. Уточнение карты: examples_recorded.",
      "",
      "- 🔵 **H4-007-R01**: Горизонтальные швы через угол.",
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
        "GITHUB-002": { sp: 2 },
        "H4-007": { sp: 3 },
        "PROCESS-074": { sp: 1 },
      },
    }),
    "utf8",
  );
  writeFileSync(
    eventsPath,
    JSON.stringify({
      current_sprint: 6,
      sprints: {
        "4": { committed: [{ backlog_id: "PROCESS-074", sp: 1 }] },
        "6": { committed: [{ backlog_id: "GITHUB-002", sp: 2 }, { backlog_id: "H4-007", sp: 3 }] },
      },
    }),
    "utf8",
  );

  const labels = new Map();
  const milestones = [
    { number: 4, title: "Sprint 4", state: "closed" },
    { number: 6, title: "Sprint 6", state: "open" },
  ];
  const issues = [];
  const projectItems = [];
  let transient503Count = 0;

  const statusMap = { OPT_BL: "Backlog", OPT_RD: "Ready", OPT_IP: "In progress", OPT_IR: "In review", OPT_DN: "Done" };
  const prioMap = { OPT_P0: "P0", OPT_P1: "P1", OPT_P2: "P2" };
  const sizeMap = { OPT_XS: "XS", OPT_S: "S", OPT_M: "M", OPT_L: "L", OPT_XL: "XL" };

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
                      options: Object.entries(statusMap).map(([id, name]) => ({ id, name })),
                    },
                    { id: "FLD_EST", name: "Estimate", dataType: "NUMBER" },
                    {
                      id: "FLD_PRIO",
                      name: "Priority",
                      options: Object.entries(prioMap).map(([id, name]) => ({ id, name })),
                    },
                    {
                      id: "FLD_SIZE",
                      name: "Size",
                      options: Object.entries(sizeMap).map(([id, name]) => ({ id, name })),
                    },
                    {
                      id: "FLD_ITER",
                      name: "Iteration",
                      configuration: { iterations: [{ id: "ITER_S6", title: "Sprint 6" }] },
                    },
                  ],
                },
              },
            },
          },
        });
      }
      if (q.includes("items(first: 100")) {
        return send(200, {
          data: { node: { items: { pageInfo: { hasNextPage: false, endCursor: null }, nodes: projectItems } } },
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
            milestone: issue.milestone,
            labels: { nodes: issue.labels.map((name) => ({ name })) },
          },
          fieldValues: { nodes: [] },
        };
        projectItems.push(item);
        return send(200, { data: { addProjectV2ItemById: { item: { id: item.id } } } });
      }
      if (q.includes("updateProjectV2ItemFieldValue")) {
        const item = projectItems.find((it) => it.id === body.variables.itemId);
        const fid = body.variables.fieldId;
        if (fid === "FLD_STATUS") {
          item.fieldValues.nodes = item.fieldValues.nodes.filter((n) => n.field?.name !== "Status");
          item.fieldValues.nodes.push({ name: statusMap[body.variables.optionId], field: { name: "Status" } });
        } else if (fid === "FLD_EST") {
          item.fieldValues.nodes = item.fieldValues.nodes.filter((n) => n.field?.name !== "Estimate");
          item.fieldValues.nodes.push({ number: body.variables.number, field: { name: "Estimate" } });
        } else if (fid === "FLD_PRIO") {
          item.fieldValues.nodes = item.fieldValues.nodes.filter((n) => n.field?.name !== "Priority");
          item.fieldValues.nodes.push({ name: prioMap[body.variables.optionId], field: { name: "Priority" } });
        } else if (fid === "FLD_SIZE") {
          item.fieldValues.nodes = item.fieldValues.nodes.filter((n) => n.field?.name !== "Size");
          item.fieldValues.nodes.push({ name: sizeMap[body.variables.optionId], field: { name: "Size" } });
        } else if (fid === "FLD_ITER") {
          item.fieldValues.nodes = item.fieldValues.nodes.filter((n) => n.field?.name !== "Iteration");
          item.fieldValues.nodes.push({ iterationId: body.variables.iterationId, title: "Sprint 6", field: { name: "Iteration" } });
        }
        return send(200, { data: { updateProjectV2ItemFieldValue: { projectV2Item: { id: item.id } } } });
      }
    }

    if (req.url.startsWith("/repos/merkulovid-ux/dorogomilovo/milestones")) {
      return send(200, milestones);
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
      if (req.method === "GET") return send(200, issues);
      if (req.method === "POST") {
        const ms = milestones.find((m) => m.number === body.milestone) ?? null;
        const issue = {
          number: issues.length + 1,
          node_id: `NODE_${issues.length + 1}`,
          title: body.title,
          body: body.body,
          labels: body.labels ?? [],
          milestone: ms,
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
        if (body.state_reason) issue.state_reason = body.state_reason;
        if (body.milestone != null) issue.milestone = milestones.find((m) => m.number === body.milestone) ?? null;
        const pItem = projectItems.find((it) => it.content.number === num);
        if (pItem) {
          if (body.labels) pItem.content.labels = { nodes: body.labels.map((name) => ({ name })) };
          if (body.state) pItem.content.state = body.state;
          if (body.milestone != null) pItem.content.milestone = issue.milestone;
        }
        return send(200, issue);
      }
    }
    return send(404, { message: `Unhandled ${req.method} ${req.url}` });
  });

  await new Promise((resolveListen) => server.listen(0, "127.0.0.1", resolveListen));
  const { port } = server.address();
  const env = {
    ...process.env,
    GITHUB_TOKEN: "fake-token-for-unit-test",
    GITHUB_OWNER: "merkulovid-ux",
    GITHUB_REPO: "dorogomilovo",
    GITHUB_PROJECT_NUMBER: "5",
    GITHUB_API_URL: `http://127.0.0.1:${port}`,
    GITHUB_GRAPHQL_URL: `http://127.0.0.1:${port}/graphql`,
    GITHUB_SYNC_RETRY_BASE_DELAY_MS: "10",
    BACKLOG_FILE: backlogPath,
    BACKLOG_ESTIMATES_FILE: estimatesPath,
    SPRINT_EVENTS_FILE: eventsPath,
  };

  try {
    const run1 = await runChild(["Tools/sync_github_project.mjs"], env);
    assert.equal(run1.status, 0, run1.stderr + run1.stdout);
    assert.equal(issues.length, 3);
    assert.equal(projectItems.length, 3);
    assert.equal(transient503Count, 1);

    const h4Item = projectItems.find((it) => it.content.title.startsWith("H4-007:"));
    assert.equal(h4Item.fieldValues.nodes.find((n) => n.field.name === "Status")?.name, "In review");
    assert.equal(h4Item.fieldValues.nodes.find((n) => n.field.name === "Priority")?.name, "P0");
    assert.equal(h4Item.fieldValues.nodes.find((n) => n.field.name === "Size")?.name, "M");
    assert.equal(h4Item.fieldValues.nodes.find((n) => n.field.name === "Estimate")?.number, 3);
    assert.equal(h4Item.fieldValues.nodes.find((n) => n.field.name === "Iteration")?.iterationId, "ITER_S6");
    assert.equal(h4Item.content.milestone?.number, 6);
    assert.ok(h4Item.content.labels.nodes.some((l) => l.name === "status:review"));
    assert.ok(h4Item.content.labels.nodes.some((l) => l.name === "needs-review"));
    assert.ok(h4Item.content.labels.nodes.some((l) => l.name === "type:sprint"));

    const procIssue = issues.find((i) => i.title.startsWith("PROCESS-074:"));
    assert.equal(procIssue.state, "closed");
    assert.equal(procIssue.milestone?.number, 4);

    // Second run must be 100% idempotent across all fields
    const run2 = await runChild(["Tools/sync_github_project.mjs"], env);
    assert.equal(run2.status, 0, run2.stderr + run2.stdout);
    assert.match(
      run2.stdout,
      /Created 0, added 0, statusUpdated 0, estimateUpdated 0, priorityUpdated 0, sizeUpdated 0, iterationUpdated 0, labelUpdated 0, stateUpdated 0/,
    );

    // Third run: PROCESS-083 — auto-close existing open issue when moved to done & reopen when moved back
    writeFileSync(
      backlogPath,
      [
        "# Бэклог — Example Mapping",
        "",
        "## GITHUB-002 — Настроить GitHub на 100%",
        "",
        "Статус: done. Уточнение карты: examples_recorded.",
        "",
        "- 🔵 **GITHUB-002-R01**: Все 17 полей синхронизированы.",
        "",
        "## H4-007 — Правка кладки Q07 и подъездов",
        "",
        "Статус: needs_review. Уточнение карты: examples_recorded.",
        "",
        "- 🔵 **H4-007-R01**: Горизонтальные швы через угол.",
        "",
        "## PROCESS-074 — Проверка SHA кадров",
        "",
        "Статус: in_progress. Уточнение карты: examples_recorded.",
        "",
        "- 🔵 **PROCESS-074-R01**: Манифест проверяет sourceSHA.",
        "",
      ].join("\n"),
      "utf8",
    );
    const run3 = await runChild(["Tools/sync_github_project.mjs"], env);
    assert.equal(run3.status, 0, run3.stderr + run3.stdout);
    assert.match(run3.stdout, /stateUpdated 2/);
    const gh2Issue = issues.find((i) => i.title.startsWith("GITHUB-002:"));
    assert.equal(gh2Issue.state, "closed");
    assert.equal(gh2Issue.state_reason, "completed");
    assert.equal(procIssue.state, "open");
    assert.equal(procIssue.state_reason, "reopened");

    const run4 = await runChild(["Tools/sync_github_project.mjs"], env);
    assert.equal(run4.status, 0, run4.stderr + run4.stdout);
    assert.match(
      run4.stdout,
      /Created 0, added 0, statusUpdated 0, estimateUpdated 0, priorityUpdated 0, sizeUpdated 0, iterationUpdated 0, labelUpdated 0, stateUpdated 0/,
    );
  } finally {
    server.closeAllConnections?.();
    await new Promise((resolveClose) => server.close(resolveClose));
    rmSync(workDir, { recursive: true, force: true });
  }
});
