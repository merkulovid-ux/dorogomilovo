/**
 * Mirror canonical BACKLOG.md and 00_Admin/BACKLOG_ESTIMATES.json to GitHub Issues & Project V2.
 * Adapted from Dogapp scripts/sync-github-project-status.mjs (GITHUB-001).
 */
import { existsSync, readFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const owner = process.env.GITHUB_OWNER ?? "merkulovid-ux";
const repo = process.env.GITHUB_REPO ?? "dorogomilovo";
const projectNumber = Number(process.env.GITHUB_PROJECT_NUMBER ?? "5");
const maxAttempts = Number(process.env.GITHUB_SYNC_MAX_ATTEMPTS ?? "3");
const retryBaseDelayMs = Number(process.env.GITHUB_SYNC_RETRY_BASE_DELAY_MS ?? "500");
const githubApiUrl = process.env.GITHUB_API_URL ?? "https://api.github.com";
const githubGraphqlUrl = process.env.GITHUB_GRAPHQL_URL ?? `${githubApiUrl}/graphql`;
const backlogFile = process.env.BACKLOG_FILE ?? "BACKLOG.md";
const estimatesFile = process.env.BACKLOG_ESTIMATES_FILE ?? "00_Admin/BACKLOG_ESTIMATES.json";
const syncScope = (process.env.GITHUB_SYNC_SCOPE ?? "all").toLowerCase(); // "all" or "active_and_open"

export const projectStatusByBacklogStatus = new Map([
  ["done", "Done"],
  ["in_progress", "In progress"],
  ["in-progress", "In progress"],
  ["now", "In progress"],
  ["needs_review", "In progress"],
  ["ready", "Ready"],
  ["next", "Ready"],
  ["todo", "Backlog"],
  ["queued", "Backlog"],
  ["waiting_source", "Backlog"],
  ["blocked", "Backlog"],
]);

const issueLabelByProjectStatus = new Map([
  ["Done", "status:done"],
  ["In progress", "status:now"],
  ["Ready", "status:next"],
  ["Backlog", "status:later"],
]);

const transientHttpStatuses = new Set([408, 429, 500, 502, 503, 504]);
const wait = (delayMs) => new Promise((resolve) => setTimeout(resolve, delayMs));

export function resolveGithubToken() {
  const envToken = process.env.GITHUB_TOKEN?.trim();
  if (envToken) {
    return { token: envToken, source: "GITHUB_TOKEN" };
  }
  const result = spawnSync("gh", ["auth", "token"], {
    encoding: "utf8",
    windowsHide: true,
  });
  const cliToken = result.stdout?.trim();
  if (result.status === 0 && cliToken) {
    return { token: cliToken, source: "gh auth token" };
  }
  return {
    token: "",
    source: "unavailable",
    error: result.error?.message || result.stderr?.trim() || "gh auth token returned no token",
  };
}

export function parseExampleMappingBacklog(filePath = backlogFile) {
  const text = readFileSync(filePath, "utf8").replace(/^\uFEFF/, "");
  const sections = text.split(/^## ([A-Z0-9]+(?:-[A-Z0-9]+)+) — ([^\r\n]+)$/m);
  const statuses = new Map();
  const rawStatuses = new Map();
  const cards = new Map();

  for (let i = 1; i + 2 < sections.length; i += 3) {
    const id = sections[i].trim();
    const title = sections[i + 1].trim();
    const body = sections[i + 2];
    const statusMatch = body.match(/^Статус:\s*([\w-]+)\./m);
    if (!statusMatch) continue;
    const rawStatus = statusMatch[1].trim();
    const mappedStatus = projectStatusByBacklogStatus.get(rawStatus) ?? "Backlog";

    const rules = [...body.matchAll(/^- 🔵 \*\*([^*]+)\*\*:\s*(.+)$/gm)].map((m) => `- **${m[1]}**: ${m[2].trim()}`);
    const type = id.startsWith("PROCESS-") || id.startsWith("GITHUB-") || id.startsWith("TOOLS-") ? "process" : "product";

    statuses.set(id, mappedStatus);
    rawStatuses.set(id, rawStatus);
    cards.set(id, {
      id,
      type,
      title,
      rawStatus,
      acceptanceCriteria: rules.length ? rules.slice(0, 5).join("\n") : "См. правила в BACKLOG.md.",
    });
  }

  return { statuses, rawStatuses, cards };
}

export function parseEstimates(filePath = estimatesFile) {
  if (!existsSync(filePath)) return new Map();
  const payload = JSON.parse(readFileSync(filePath, "utf8").replace(/^\uFEFF/, ""));
  const source = payload.estimates ?? payload;
  const estimates = new Map();
  for (const [id, value] of Object.entries(source)) {
    const raw = typeof value === "object" && value !== null ? value.sp : value;
    const number = Number(raw);
    if (!Number.isFinite(number) || number <= 0) continue;
    estimates.set(id, number);
  }
  return estimates;
}

export function findBacklogId(title) {
  const match = String(title ?? "").match(/^\[?([A-Z0-9]+(?:-[A-Z0-9]+)+)\]?(?:\s*[:\-–—]|\s|$)/);
  return match?.[1] ?? null;
}

function normalizeTitle(title) {
  return String(title ?? "").replace(/\s+/g, " ").trim();
}

function stripBacklogIdFromTitle(title, id) {
  const escaped = id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return normalizeTitle(title)
    .replace(new RegExp(`^\\[${escaped}\\]\\s*`), "")
    .replace(new RegExp(`^${escaped}\\s*[:\\-–—]\\s*`), "")
    .trim();
}

function assertIssueMatchesBacklogCard(issue, card, context) {
  const actualTitle = normalizeTitle(issue?.title ?? issue?.content?.title);
  const expectedTitle = normalizeTitle(`${card.id}: ${card.title}`);
  if (
    actualTitle === expectedTitle ||
    stripBacklogIdFromTitle(actualTitle, card.id) === normalizeTitle(card.title)
  ) {
    return;
  }
  const issueNumber = issue?.number ?? issue?.content?.number ?? "unknown";
  throw new Error(
    `GitHub Project sync blocked: backlog ID/title mismatch for ${card.id} (${context}). Expected "${expectedTitle}", found issue #${issueNumber} "${actualTitle}".`,
  );
}

function isTransientGraphqlError(errors = []) {
  return errors.some((error) => {
    const type = error.type ?? error.extensions?.type ?? error.extensions?.code;
    const message = error.message ?? "";
    return (
      ["INTERNAL", "RATE_LIMITED", "SERVICE_UNAVAILABLE", "TIMEOUT"].includes(type) ||
      /rate limit|temporar|timeout|service unavailable|internal server error/i.test(message)
    );
  });
}

function createRequestError(message, retryable = false) {
  const error = new Error(message);
  error.retryable = retryable;
  return error;
}

async function withRetry(label, operation) {
  let lastError;
  for (let attempt = 1; attempt <= maxAttempts; attempt += 1) {
    try {
      return await operation();
    } catch (error) {
      lastError = error;
      const retryable = error.retryable === true || error instanceof TypeError;
      if (!retryable || attempt === maxAttempts) throw error;
      const delayMs = retryBaseDelayMs * 2 ** (attempt - 1);
      console.warn(`${label} failed temporarily. Retry ${attempt + 1}/${maxAttempts} in ${delayMs}ms.`);
      await wait(delayMs);
    }
  }
  throw lastError;
}

export async function runSync() {
  const resolvedToken = resolveGithubToken();
  const token = resolvedToken.token;
  if (!token) {
    throw new Error(
      `GitHub token is required. Set GITHUB_TOKEN or run gh auth login. Fallback status: ${resolvedToken.error}`,
    );
  }
  console.log(`GitHub Project sync authentication: ${resolvedToken.source}. Token value is hidden.`);

  async function github(query, variables = {}) {
    return withRetry("GitHub GraphQL request", async () => {
      const response = await fetch(githubGraphqlUrl, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
          "User-Agent": "dorogomilovo-project-sync",
        },
        body: JSON.stringify({ query, variables }),
      });
      const payload = await response.json();
      if (!response.ok || payload.errors) {
        const details = payload.errors ? JSON.stringify(payload.errors, null, 2) : response.statusText;
        const retryable = transientHttpStatuses.has(response.status) || isTransientGraphqlError(payload.errors);
        throw createRequestError(details, retryable);
      }
      return payload.data;
    });
  }

  async function githubRest(path, options = {}) {
    return withRetry(`GitHub REST ${options.method ?? "GET"} ${path}`, async () => {
      const response = await fetch(`${githubApiUrl}${path}`, {
        ...options,
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
          "User-Agent": "dorogomilovo-project-sync",
          ...(options.headers ?? {}),
        },
      });
      if (!response.ok) {
        const text = await response.text();
        throw createRequestError(
          `${options.method ?? "GET"} ${path} failed: ${response.status} ${text}`,
          transientHttpStatuses.has(response.status),
        );
      }
      if (response.status === 204) return null;
      return response.json();
    });
  }

  async function getProject() {
    const data = await github(
      `query($owner: String!, $number: Int!) {
        user(login: $owner) {
          projectV2(number: $number) {
            id
            fields(first: 50) {
              nodes {
                ... on ProjectV2Field { id name dataType }
                ... on ProjectV2SingleSelectField { id name options { id name } }
              }
            }
          }
        }
      }`,
      { owner, number: projectNumber },
    );
    const project = data.user?.projectV2;
    if (!project) throw new Error(`Project ${owner}/${projectNumber} was not found.`);
    const statusField = project.fields.nodes.find((f) => f?.name === "Status");
    if (!statusField) throw new Error("Project Status field was not found.");
    const estimateField = project.fields.nodes.find((f) => f?.name === "Estimate" && f?.dataType === "NUMBER");
    return { project, statusField, estimateField };
  }

  function pickOptionId(statusField, targetStatus) {
    const exact = statusField.options.find((o) => o.name.toLowerCase() === targetStatus.toLowerCase());
    if (exact) return exact.id;
    const fallbacks = {
      Backlog: ["Todo", "Backlog"],
      Ready: ["Ready", "Todo", "Backlog"],
      "In progress": ["In Progress", "In progress"],
      Done: ["Done"],
    };
    for (const candidate of fallbacks[targetStatus] ?? [targetStatus]) {
      const found = statusField.options.find((o) => o.name.toLowerCase() === candidate.toLowerCase());
      if (found) return found.id;
    }
    throw new Error(`Project status option was not found for ${targetStatus}`);
  }

  async function listProjectItems(projectId) {
    const items = [];
    let cursor = null;
    do {
      const data = await github(
        `query($projectId: ID!, $cursor: String) {
          node(id: $projectId) {
            ... on ProjectV2 {
              items(first: 100, after: $cursor) {
                pageInfo { hasNextPage endCursor }
                nodes {
                  id
                  content {
                    ... on Issue {
                      number
                      title
                      state
                      labels(first: 30) { nodes { name } }
                    }
                  }
                  fieldValues(first: 20) {
                    nodes {
                      ... on ProjectV2ItemFieldSingleSelectValue {
                        name
                        field { ... on ProjectV2SingleSelectField { name } }
                      }
                      ... on ProjectV2ItemFieldNumberValue {
                        number
                        field { ... on ProjectV2Field { name } }
                      }
                    }
                  }
                }
              }
            }
          }
        }`,
        { projectId, cursor },
      );
      const page = data.node.items;
      items.push(...page.nodes);
      cursor = page.pageInfo.hasNextPage ? page.pageInfo.endCursor : null;
    } while (cursor);
    return items.filter((item) => item.content?.title);
  }

  async function listRepoIssues() {
    const issues = [];
    let page = 1;
    while (true) {
      const batch = await githubRest(`/repos/${owner}/${repo}/issues?state=all&per_page=100&page=${page}`);
      issues.push(...batch.filter((issue) => !issue.pull_request));
      if (batch.length < 100) return issues;
      page += 1;
    }
  }

  async function ensureRepoLabel(name, color, description) {
    try {
      await githubRest(`/repos/${owner}/${repo}/labels/${encodeURIComponent(name)}`);
    } catch (error) {
      if (!String(error.message).includes("failed: 404")) throw error;
      await githubRest(`/repos/${owner}/${repo}/labels`, {
        method: "POST",
        body: JSON.stringify({ name, color, description }),
      });
    }
  }

  function getIssueLabelNames(issue) {
    if (Array.isArray(issue.labels?.nodes)) return issue.labels.nodes.map((l) => l.name);
    if (Array.isArray(issue.labels)) return issue.labels.map((l) => (typeof l === "string" ? l : l.name)).filter(Boolean);
    return [];
  }

  function desiredLabels(existingLabels, card, targetStatus) {
    const next = new Set(existingLabels.filter((l) => !l.startsWith("status:") && l !== "needs-review"));
    const statusLabel = issueLabelByProjectStatus.get(targetStatus);
    if (statusLabel) next.add(statusLabel);
    if (card.type === "process") next.add("process");
    if (card.rawStatus === "needs_review") next.add("needs-review");
    return [...next].sort();
  }

  async function updateIssueMeta(issueNumber, existingLabels, currentState, card, targetStatus) {
    const nextLabels = desiredLabels(existingLabels, card, targetStatus);
    const currentSorted = [...new Set(existingLabels)].sort().join("\n");
    const targetState = targetStatus === "Done" ? "closed" : "open";
    const normalizedCurrentState = String(currentState ?? "open").toLowerCase();
    if (currentSorted === nextLabels.join("\n") && normalizedCurrentState === targetState) {
      return false;
    }
    await githubRest(`/repos/${owner}/${repo}/issues/${issueNumber}`, {
      method: "PATCH",
      body: JSON.stringify({ labels: nextLabels, state: targetState }),
    });
    return true;
  }

  const { statuses: backlogStatuses, cards: backlogCards } = parseExampleMappingBacklog();
  const backlogEstimates = parseEstimates();
  const { project, statusField, estimateField } = await getProject();

  await ensureRepoLabel("process", "1d76db", "Process and tooling improvement");
  await ensureRepoLabel("needs-review", "d93f0b", "Technical verification done; awaiting human review");
  for (const [status, label] of issueLabelByProjectStatus) {
    await ensureRepoLabel(label, status === "Done" ? "0e8a16" : "fbca04", `Backlog mirror status: ${status}`);
  }

  const items = await listProjectItems(project.id);
  const projectItemById = new Map(items.map((it) => [findBacklogId(it.content.title), it]).filter(([id]) => id));
  const repoIssues = await listRepoIssues();
  const repoIssueById = new Map(repoIssues.map((iss) => [findBacklogId(iss.title), iss]).filter(([id]) => id));

  const summary = { created: [], added: [], statusUpdated: [], estimateUpdated: [], labelUpdated: [] };

  for (const card of backlogCards.values()) {
    const targetStatus = backlogStatuses.get(card.id);
    if (syncScope === "active_and_open" && targetStatus === "Done" && !projectItemById.has(card.id) && !repoIssueById.has(card.id)) {
      continue;
    }

    if (!projectItemById.has(card.id)) {
      let issue = repoIssueById.get(card.id);
      if (!issue) {
        const labels = desiredLabels([], card, targetStatus);
        issue = await githubRest(`/repos/${owner}/${repo}/issues`, {
          method: "POST",
          body: JSON.stringify({
            title: `${card.id}: ${card.title}`,
            body: [
              `## Статус в BACKLOG.md: \`${card.rawStatus}\``,
              "",
              "## Правила / критерии приёмки",
              card.acceptanceCriteria,
              "",
              "Источник истины: `BACKLOG.md`.",
            ].join("\n"),
            labels,
          }),
        });
        if (targetStatus === "Done") {
          await githubRest(`/repos/${owner}/${repo}/issues/${issue.number}`, {
            method: "PATCH",
            body: JSON.stringify({ state: "closed" }),
          });
        }
        summary.created.push(`${card.id}: #${issue.number}`);
      } else {
        assertIssueMatchesBacklogCard(issue, card, "adding existing issue to Project");
      }

      const addData = await github(
        `mutation($projectId: ID!, $contentId: ID!) {
          addProjectV2ItemById(input: { projectId: $projectId, contentId: $contentId }) { item { id } }
        }`,
        { projectId: project.id, contentId: issue.node_id },
      );
      const itemId = addData.addProjectV2ItemById.item.id;
      const optionId = pickOptionId(statusField, targetStatus);
      await github(
        `mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $optionId: String!) {
          updateProjectV2ItemFieldValue(input: {
            projectId: $projectId, itemId: $itemId, fieldId: $fieldId, value: { singleSelectOptionId: $optionId }
          }) { projectV2Item { id } }
        }`,
        { projectId: project.id, itemId, fieldId: statusField.id, optionId },
      );

      const est = backlogEstimates.get(card.id);
      if (estimateField && est) {
        await github(
          `mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $estimate: Float!) {
            updateProjectV2ItemFieldValue(input: {
              projectId: $projectId, itemId: $itemId, fieldId: $fieldId, value: { number: $estimate }
            }) { projectV2Item { id } }
          }`,
          { projectId: project.id, itemId, fieldId: estimateField.id, estimate: est },
        );
        summary.estimateUpdated.push(`${card.id}: unset -> ${est}`);
      }

      if (await updateIssueMeta(issue.number, getIssueLabelNames(issue), targetStatus === "Done" ? "closed" : issue.state, card, targetStatus)) {
        summary.labelUpdated.push(`${card.id}: #${issue.number}`);
      }
      projectItemById.set(card.id, { id: itemId, content: issue });
      summary.added.push(`${card.id}: #${issue.number} -> ${targetStatus}`);
      continue;
    }

    const item = projectItemById.get(card.id);
    const currentStatus = item.fieldValues?.nodes?.find((v) => v?.field?.name === "Status")?.name;
    const targetOptionId = pickOptionId(statusField, targetStatus);
    const targetOptionName = statusField.options.find((o) => o.id === targetOptionId)?.name;
    const currentEstimate = item.fieldValues?.nodes?.find((v) => v?.field?.name === "Estimate")?.number;
    const targetEstimate = backlogEstimates.get(card.id);
    const existingLabels = getIssueLabelNames(item.content);
    const nextLabels = desiredLabels(existingLabels, card, targetStatus);
    const targetState = targetStatus === "Done" ? "closed" : "open";
    const currentState = String(item.content?.state ?? "open").toLowerCase();
    const labelsNeedUpdate = [...new Set(existingLabels)].sort().join("\n") !== nextLabels.join("\n") || currentState !== targetState;

    const willMutate =
      currentStatus !== targetOptionName ||
      (estimateField && targetEstimate && currentEstimate !== targetEstimate) ||
      labelsNeedUpdate;
    if (willMutate) {
      assertIssueMatchesBacklogCard(item.content, card, "updating existing Project item");
    }

    if (currentStatus !== targetOptionName) {
      await github(
        `mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $optionId: String!) {
          updateProjectV2ItemFieldValue(input: {
            projectId: $projectId, itemId: $itemId, fieldId: $fieldId, value: { singleSelectOptionId: $optionId }
          }) { projectV2Item { id } }
        }`,
        { projectId: project.id, itemId: item.id, fieldId: statusField.id, optionId: targetOptionId },
      );
      summary.statusUpdated.push(`${card.id}: ${currentStatus ?? "unset"} -> ${targetOptionName}`);
    }

    if (estimateField && targetEstimate && currentEstimate !== targetEstimate) {
      await github(
        `mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $estimate: Float!) {
          updateProjectV2ItemFieldValue(input: {
            projectId: $projectId, itemId: $itemId, fieldId: $fieldId, value: { number: $estimate }
          }) { projectV2Item { id } }
        }`,
        { projectId: project.id, itemId: item.id, fieldId: estimateField.id, estimate: targetEstimate },
      );
      summary.estimateUpdated.push(`${card.id}: ${currentEstimate ?? "unset"} -> ${targetEstimate}`);
    }

    if (labelsNeedUpdate) {
      await updateIssueMeta(item.content.number, existingLabels, item.content.state, card, targetStatus);
      summary.labelUpdated.push(`${card.id}: #${item.content.number}`);
    }
  }

  console.log(
    `GitHub Project sync complete. Created ${summary.created.length}, added ${summary.added.length}, statusUpdated ${summary.statusUpdated.length}, estimateUpdated ${summary.estimateUpdated.length}, labelUpdated ${summary.labelUpdated.length}.`,
  );
  return summary;
}

if (process.argv[1] && fileURLToPath(import.meta.url).toLowerCase() === resolve(process.argv[1]).toLowerCase()) {
  runSync().catch((error) => {
    console.error(error?.stack || String(error));
    process.exit(1);
  });
}
