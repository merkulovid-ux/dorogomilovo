/**
 * Mirror canonical BACKLOG.md, 00_Admin/BACKLOG_ESTIMATES.json and 00_Admin/SPRINT_EVENTS.json
 * to GitHub Issues, Milestones, Labels & Project V2 (100% Dogapp parity — GITHUB-002).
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
const sprintEventsFile = process.env.SPRINT_EVENTS_FILE ?? "00_Admin/SPRINT_EVENTS.json";
const syncScope = (process.env.GITHUB_SYNC_SCOPE ?? "all").toLowerCase();

export const projectStatusByBacklogStatus = new Map([
  ["done", "Done"],
  ["needs_review", "In review"],
  ["in_progress", "In progress"],
  ["in-progress", "In progress"],
  ["now", "In progress"],
  ["ready", "Ready"],
  ["next", "Ready"],
  ["todo", "Backlog"],
  ["queued", "Backlog"],
  ["waiting_source", "Backlog"],
  ["blocked", "Backlog"],
]);

const issueLabelByProjectStatus = new Map([
  ["Done", "status:done"],
  ["In review", "status:review"],
  ["In progress", "status:now"],
  ["Ready", "status:next"],
  ["Backlog", "status:later"],
]);

const transientHttpStatuses = new Set([408, 429, 500, 502, 503, 504]);
const wait = (delayMs) => new Promise((resolvePromise) => setTimeout(resolvePromise, delayMs));

export function resolveGithubToken() {
  const envToken = process.env.GITHUB_TOKEN?.trim();
  if (envToken) return { token: envToken, source: "GITHUB_TOKEN" };
  const result = spawnSync("gh", ["auth", "token"], { encoding: "utf8", windowsHide: true });
  const cliToken = result.stdout?.trim();
  if (result.status === 0 && cliToken) return { token: cliToken, source: "gh auth token" };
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

export function parseSprintAssignments(filePath = sprintEventsFile) {
  const sprintByBacklogId = new Map();
  let currentSprint = null;
  if (!existsSync(filePath)) return { currentSprint, sprintByBacklogId };
  const payload = JSON.parse(readFileSync(filePath, "utf8").replace(/^\uFEFF/, ""));
  currentSprint = payload.current_sprint ? Number(payload.current_sprint) : null;
  const sprints = payload.sprints ?? {};
  for (const [numStr, sData] of Object.entries(sprints)) {
    const num = Number(numStr);
    for (const item of [...(sData.committed ?? []), ...(sData.stretch ?? [])]) {
      if (item?.backlog_id) sprintByBacklogId.set(item.backlog_id, num);
    }
  }
  return { currentSprint, sprintByBacklogId };
}

export function sizeFromSp(sp) {
  if (!sp || !Number.isFinite(sp)) return null;
  if (sp <= 1) return "XS";
  if (sp <= 2) return "S";
  if (sp <= 3) return "M";
  if (sp <= 5) return "L";
  return "XL";
}

export function derivePriority(card, targetStatus, sprintNum, currentSprint, sp) {
  if (sprintNum === currentSprint && targetStatus !== "Done") return "P0";
  if (targetStatus === "In progress" || targetStatus === "In review") return "P0";
  if (sp || ["H4-009", "H4-010", "YARD-010", "ENV-003"].includes(card.id)) return "P1";
  return "P2";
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
  if (actualTitle === expectedTitle || stripBacklogIdFromTitle(actualTitle, card.id) === normalizeTitle(card.title)) {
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
                ... on ProjectV2IterationField { id name configuration { iterations { id title } } }
              }
            }
          }
        }
      }`,
      { owner, number: projectNumber },
    );
    const project = data.user?.projectV2;
    if (!project) throw new Error(`Project ${owner}/${projectNumber} was not found.`);
    const fields = project.fields.nodes;
    const statusField = fields.find((f) => f?.name === "Status");
    if (!statusField) throw new Error("Project Status field was not found.");
    const estimateField = fields.find((f) => f?.name === "Estimate" && f?.dataType === "NUMBER");
    const priorityField = fields.find((f) => f?.name === "Priority" && Array.isArray(f?.options));
    const sizeField = fields.find((f) => f?.name === "Size" && Array.isArray(f?.options));
    const iterationField = fields.find((f) => f?.name === "Iteration" && f?.configuration);
    return { project, statusField, estimateField, priorityField, sizeField, iterationField };
  }

  function pickOption(field, target, fallbackMap = {}) {
    if (!field || !target) return null;
    const exact = field.options.find((o) => o.name.toLowerCase() === target.toLowerCase());
    if (exact) return exact;
    for (const candidate of fallbackMap[target] ?? [target]) {
      const found = field.options.find((o) => o.name.toLowerCase() === candidate.toLowerCase());
      if (found) return found;
    }
    return null;
  }

  const statusFallbacks = {
    Backlog: ["Backlog", "Todo"],
    Ready: ["Ready", "Todo", "Backlog"],
    "In progress": ["In progress", "In Progress"],
    "In review": ["In review", "In Review", "In progress", "In Progress"],
    Done: ["Done"],
  };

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
                      milestone { number title }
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
                      ... on ProjectV2ItemFieldIterationValue {
                        iterationId
                        title
                        field { ... on ProjectV2IterationField { name } }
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

  async function listMilestones() {
    try {
      const ms = await githubRest(`/repos/${owner}/${repo}/milestones?state=all&per_page=100`);
      return new Map(ms.map((m) => [m.title, m.number]));
    } catch {
      return new Map();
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

  function desiredLabels(existingLabels, card, targetStatus, priority, inSprint) {
    const next = new Set(
      existingLabels.filter(
        (l) => !l.startsWith("status:") && !l.startsWith("priority:") && !l.startsWith("type:") && l !== "needs-review",
      ),
    );
    const statusLabel = issueLabelByProjectStatus.get(targetStatus);
    if (statusLabel) next.add(statusLabel);
    if (priority) next.add(`priority:${priority}`);
    next.add("source:local-backlog");
    next.add(inSprint ? "type:sprint" : "type:backlog");
    if (card.type === "process") next.add("process");
    if (card.rawStatus === "needs_review") next.add("needs-review");
    return [...next].sort();
  }

  async function updateIssueMeta(issueNumber, existingLabels, currentState, currentMilestoneNum, card, targetStatus, priority, inSprint, targetMilestoneNum) {
    const nextLabels = desiredLabels(existingLabels, card, targetStatus, priority, inSprint);
    const currentSorted = [...new Set(existingLabels)].sort().join("\n");
    const targetState = targetStatus === "Done" ? "closed" : "open";
    const normalizedCurrentState = String(currentState ?? "open").toLowerCase();
    const labelsChanged = currentSorted !== nextLabels.join("\n");
    const stateChanged = normalizedCurrentState !== targetState;
    const milestoneMismatch = targetMilestoneNum != null && currentMilestoneNum !== targetMilestoneNum;
    if (!labelsChanged && !stateChanged && !milestoneMismatch) {
      return { updated: false, stateChanged: false, labelsOrMilestoneChanged: false };
    }
    const patchBody = { labels: nextLabels, state: targetState };
    if (stateChanged) {
      patchBody.state_reason = targetState === "closed" ? "completed" : "reopened";
    }
    if (targetMilestoneNum != null) patchBody.milestone = targetMilestoneNum;
    await githubRest(`/repos/${owner}/${repo}/issues/${issueNumber}`, {
      method: "PATCH",
      body: JSON.stringify(patchBody),
    });
    return {
      updated: true,
      stateChanged,
      labelsOrMilestoneChanged: labelsChanged || milestoneMismatch,
      fromState: normalizedCurrentState,
      toState: targetState,
    };
  }

  async function setSingleSelect(projectId, itemId, fieldId, optionId) {
    await github(
      `mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $optionId: String!) {
        updateProjectV2ItemFieldValue(input: {
          projectId: $projectId, itemId: $itemId, fieldId: $fieldId, value: { singleSelectOptionId: $optionId }
        }) { projectV2Item { id } }
      }`,
      { projectId, itemId, fieldId, optionId },
    );
  }

  async function setNumber(projectId, itemId, fieldId, number) {
    await github(
      `mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $number: Float!) {
        updateProjectV2ItemFieldValue(input: {
          projectId: $projectId, itemId: $itemId, fieldId: $fieldId, value: { number: $number }
        }) { projectV2Item { id } }
      }`,
      { projectId, itemId, fieldId, number },
    );
  }

  async function setIteration(projectId, itemId, fieldId, iterationId) {
    await github(
      `mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $iterationId: String!) {
        updateProjectV2ItemFieldValue(input: {
          projectId: $projectId, itemId: $itemId, fieldId: $fieldId, value: { iterationId: $iterationId }
        }) { projectV2Item { id } }
      }`,
      { projectId, itemId, fieldId, iterationId },
    );
  }

  const { statuses: backlogStatuses, cards: backlogCards } = parseExampleMappingBacklog();
  const backlogEstimates = parseEstimates();
  const { currentSprint, sprintByBacklogId } = parseSprintAssignments();
  const { project, statusField, estimateField, priorityField, sizeField, iterationField } = await getProject();
  const milestoneByTitle = await listMilestones();

  for (const [name, color, desc] of [
    ["process", "1d76db", "Process and tooling improvement"],
    ["needs-review", "d93f0b", "Technical verification done; awaiting human review"],
    ["source:local-backlog", "6E7781", "Mirrored from canonical BACKLOG.md"],
    ["type:sprint", "5319E7", "Committed sprint item"],
    ["type:backlog", "0969DA", "Product backlog story"],
    ["priority:P0", "B60205", "Critical priority"],
    ["priority:P1", "D93F0B", "High priority"],
    ["priority:P2", "0969DA", "Medium priority"],
    ["status:done", "238636", "Backlog mirror status: Done"],
    ["status:review", "D93F0B", "Backlog mirror status: In review"],
    ["status:now", "A371F7", "Backlog mirror status: In progress"],
    ["status:next", "FBCA04", "Backlog mirror status: Ready"],
    ["status:later", "D0D7DE", "Backlog mirror status: Backlog"],
  ]) {
    await ensureRepoLabel(name, color, desc);
  }

  const items = await listProjectItems(project.id);
  const projectItemById = new Map(items.map((it) => [findBacklogId(it.content.title), it]).filter(([id]) => id));
  const repoIssues = await listRepoIssues();
  const repoIssueById = new Map(repoIssues.map((iss) => [findBacklogId(iss.title), iss]).filter(([id]) => id));

  const summary = {
    created: [],
    added: [],
    statusUpdated: [],
    estimateUpdated: [],
    priorityUpdated: [],
    sizeUpdated: [],
    iterationUpdated: [],
    labelUpdated: [],
    stateUpdated: [],
  };

  for (const card of backlogCards.values()) {
    const targetStatus = backlogStatuses.get(card.id);
    if (syncScope === "active_and_open" && targetStatus === "Done" && !projectItemById.has(card.id) && !repoIssueById.has(card.id)) {
      continue;
    }

    const sp = (sprintByBacklogId.get(card.id) ?? 0) >= 26 ? null : backlogEstimates.get(card.id) ?? null;
    const sprintNum = sprintByBacklogId.get(card.id) ?? null;
    const inSprint = sprintNum != null;
    const targetPriority = derivePriority(card, targetStatus, sprintNum, currentSprint, sp);
    const targetSize = sizeFromSp(sp);
    const targetMilestoneNum = sprintNum != null ? (milestoneByTitle.get(`Sprint ${sprintNum}`) ?? null) : null;
    const targetIteration =
      iterationField && sprintNum != null
        ? iterationField.configuration.iterations.find((it) => it.title === `Sprint ${sprintNum}`) ?? null
        : null;

    const statusOption = pickOption(statusField, targetStatus, statusFallbacks);
    if (!statusOption) throw new Error(`Project status option was not found for ${targetStatus}`);
    const priorityOption = pickOption(priorityField, targetPriority);
    const sizeOption = pickOption(sizeField, targetSize);

    if (!projectItemById.has(card.id)) {
      let issue = repoIssueById.get(card.id);
      if (!issue) {
        const labels = desiredLabels([], card, targetStatus, targetPriority, inSprint);
        const createBody = {
          title: `${card.id}: ${card.title}`,
          body: [
            `## Статус в BACKLOG.md: \`${card.rawStatus}\``,
            sprintNum ? `**Спринт:** Sprint ${sprintNum}` : "",
            sp ? `**Оценка:** ${sp} SP (${targetSize})` : "",
            "",
            "## Правила / критерии приёмки",
            card.acceptanceCriteria,
            "",
            "Источник истины: `BACKLOG.md`.",
          ]
            .filter(Boolean)
            .join("\n"),
          labels,
        };
        if (targetMilestoneNum != null) createBody.milestone = targetMilestoneNum;
        issue = await githubRest(`/repos/${owner}/${repo}/issues`, {
          method: "POST",
          body: JSON.stringify(createBody),
        });
        if (targetStatus === "Done") {
          await githubRest(`/repos/${owner}/${repo}/issues/${issue.number}`, {
            method: "PATCH",
            body: JSON.stringify({ state: "closed", state_reason: "completed" }),
          });
          issue.state = "closed";
          summary.stateUpdated.push(`${card.id}: #${issue.number} open -> closed`);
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
      await setSingleSelect(project.id, itemId, statusField.id, statusOption.id);
      if (estimateField && sp) {
        await setNumber(project.id, itemId, estimateField.id, sp);
        summary.estimateUpdated.push(`${card.id}: unset -> ${sp}`);
      }
      if (priorityOption) {
        await setSingleSelect(project.id, itemId, priorityField.id, priorityOption.id);
        summary.priorityUpdated.push(`${card.id}: unset -> ${priorityOption.name}`);
      }
      if (sizeOption) {
        await setSingleSelect(project.id, itemId, sizeField.id, sizeOption.id);
        summary.sizeUpdated.push(`${card.id}: unset -> ${sizeOption.name}`);
      }
      if (targetIteration) {
        await setIteration(project.id, itemId, iterationField.id, targetIteration.id);
        summary.iterationUpdated.push(`${card.id}: unset -> ${targetIteration.title}`);
      }
      const metaRes = await updateIssueMeta(
        issue.number,
        getIssueLabelNames(issue),
        issue.state,
        issue.milestone?.number ?? null,
        card,
        targetStatus,
        targetPriority,
        inSprint,
        targetMilestoneNum,
      );
      if (metaRes.labelsOrMilestoneChanged) {
        summary.labelUpdated.push(`${card.id}: #${issue.number}`);
      }
      if (metaRes.stateChanged) {
        summary.stateUpdated.push(`${card.id}: #${issue.number} ${metaRes.fromState} -> ${metaRes.toState}`);
        issue.state = metaRes.toState;
      }
      projectItemById.set(card.id, { id: itemId, content: issue });
      summary.added.push(`${card.id}: #${issue.number} -> ${statusOption.name}`);
      continue;
    }

    const item = projectItemById.get(card.id);
    const fvals = item.fieldValues?.nodes ?? [];
    const currentStatus = fvals.find((v) => v?.field?.name === "Status")?.name;
    const currentEstimate = fvals.find((v) => v?.field?.name === "Estimate")?.number;
    const currentPriority = fvals.find((v) => v?.field?.name === "Priority")?.name;
    const currentSize = fvals.find((v) => v?.field?.name === "Size")?.name;
    const currentIterationId = fvals.find((v) => v?.field?.name === "Iteration")?.iterationId;
    const existingLabels = getIssueLabelNames(item.content);
    const nextLabels = desiredLabels(existingLabels, card, targetStatus, targetPriority, inSprint);
    const targetState = targetStatus === "Done" ? "closed" : "open";
    const currentState = String(item.content?.state ?? "open").toLowerCase();
    const currentMilestoneNum = item.content?.milestone?.number ?? null;
    const metaNeedsUpdate =
      [...new Set(existingLabels)].sort().join("\n") !== nextLabels.join("\n") ||
      currentState !== targetState ||
      (targetMilestoneNum != null && currentMilestoneNum !== targetMilestoneNum);

    const statusChanged = currentStatus !== statusOption.name;
    const estimateChanged = Boolean(estimateField && sp && currentEstimate !== sp);
    const priorityChanged = Boolean(priorityOption && currentPriority !== priorityOption.name);
    const sizeChanged = Boolean(sizeOption && currentSize !== sizeOption.name);
    const iterationChanged = Boolean(targetIteration && currentIterationId !== targetIteration.id);

    if (statusChanged || estimateChanged || priorityChanged || sizeChanged || iterationChanged || metaNeedsUpdate) {
      assertIssueMatchesBacklogCard(item.content, card, "updating existing Project item");
    }

    if (statusChanged) {
      await setSingleSelect(project.id, item.id, statusField.id, statusOption.id);
      summary.statusUpdated.push(`${card.id}: ${currentStatus ?? "unset"} -> ${statusOption.name}`);
    }
    if (estimateChanged) {
      await setNumber(project.id, item.id, estimateField.id, sp);
      summary.estimateUpdated.push(`${card.id}: ${currentEstimate ?? "unset"} -> ${sp}`);
    }
    if (priorityChanged) {
      await setSingleSelect(project.id, item.id, priorityField.id, priorityOption.id);
      summary.priorityUpdated.push(`${card.id}: ${currentPriority ?? "unset"} -> ${priorityOption.name}`);
    }
    if (sizeChanged) {
      await setSingleSelect(project.id, item.id, sizeField.id, sizeOption.id);
      summary.sizeUpdated.push(`${card.id}: ${currentSize ?? "unset"} -> ${sizeOption.name}`);
    }
    if (iterationChanged) {
      await setIteration(project.id, item.id, iterationField.id, targetIteration.id);
      summary.iterationUpdated.push(`${card.id}: unset -> ${targetIteration.title}`);
    }
    if (metaNeedsUpdate) {
      const metaRes = await updateIssueMeta(
        item.content.number,
        existingLabels,
        item.content.state,
        currentMilestoneNum,
        card,
        targetStatus,
        targetPriority,
        inSprint,
        targetMilestoneNum,
      );
      if (metaRes.labelsOrMilestoneChanged) {
        summary.labelUpdated.push(`${card.id}: #${item.content.number}`);
      }
      if (metaRes.stateChanged) {
        summary.stateUpdated.push(`${card.id}: #${item.content.number} ${metaRes.fromState} -> ${metaRes.toState}`);
      }
    }
  }

  console.log(
    `GitHub Project sync complete. Created ${summary.created.length}, added ${summary.added.length}, statusUpdated ${summary.statusUpdated.length}, estimateUpdated ${summary.estimateUpdated.length}, priorityUpdated ${summary.priorityUpdated.length}, sizeUpdated ${summary.sizeUpdated.length}, iterationUpdated ${summary.iterationUpdated.length}, labelUpdated ${summary.labelUpdated.length}, stateUpdated ${summary.stateUpdated.length}.`,
  );
  return summary;
}

if (process.argv[1] && fileURLToPath(import.meta.url).toLowerCase() === resolve(process.argv[1]).toLowerCase()) {
  runSync().catch((error) => {
    console.error(error?.stack || String(error));
    process.exit(1);
  });
}
