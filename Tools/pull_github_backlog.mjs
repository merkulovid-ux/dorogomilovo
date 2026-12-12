#!/usr/bin/env node
/**
 * GitHub Backlog Single Source of Truth checker & pull-sync utility.
 * Reads live GitHub Issues from merkulovid-ux/dorogomilovo (via `gh auth token` or GITHUB_TOKEN)
 * and compares/updates the local mirror BACKLOG.md so GitHub remains the canonical task source.
 *
 * Usage:
 *   node Tools/pull_github_backlog.mjs --check   # exit 0 if BACKLOG.md matches GitHub Issues
 *   node Tools/pull_github_backlog.mjs --apply   # sync GitHub Issue open/closed states & new issues into BACKLOG.md
 */
import fs from "node:fs";
import path from "node:path";
import { execSync } from "node:child_process";

const OWNER = "merkulovid-ux";
const REPO = "dorogomilovo";
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1")), "..");
const BACKLOG_PATH = path.join(ROOT, "BACKLOG.md");

const mode = process.argv.includes("--apply") ? "apply" : "check";

function getToken() {
  if (process.env.GITHUB_TOKEN) return process.env.GITHUB_TOKEN.trim();
  return execSync("gh auth token", { encoding: "utf8" }).trim();
}

async function fetchAllIssues() {
  const raw = execSync(
    `gh issue list --repo ${OWNER}/${REPO} --state all --limit 2000 --json number,title,state,labels,body`,
    { encoding: "utf8", maxBuffer: 10 * 1024 * 1024 }
  );
  return JSON.parse(raw).map((x) => ({
    ...x,
    state: String(x.state || "").toLowerCase(),
  }));
}

function parseBacklog(text) {
  const map = new Map();
  const re = /^## ([A-Z0-9]+(?:-[A-Z0-9]+)+) — (.*?)$([\s\S]*?)(?=^## [A-Z0-9]+(?:-[A-Z0-9]+)+ — |$(?![\s\S]))/gm;
  let m;
  while ((m = re.exec(text)) !== null) {
    const id = m[1];
    const title = m[2].trim();
    const body = m[3];
    const st = body.match(/^Статус: ([\w-]+)\./m)?.[1] ?? "todo";
    map.set(id, { id, title, status: st });
  }
  return map;
}

const issues = await fetchAllIssues();
const board = JSON.parse(execSync(
  `gh project item-list 5 --owner ${OWNER} --limit 2000 --format json`,
  { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }
));
if (issues.length >= 2000 || board.items.length !== board.totalCount)
  throw new Error("Incomplete GitHub snapshot");
const byNumber = new Map(board.items.filter(x => x.content?.url?.startsWith(
  `https://github.com/${OWNER}/${REPO}/issues/`)).map(x => [x.content.number, x.status]));
const conflicts = [], duplicates = [];
const ghMap = new Map();
for (const iss of issues) {
  const m = iss.title.match(/^([A-Z0-9]+(?:-[A-Z0-9]+)+)\s*(?:[—:-]\s*)?(.*)$/);
  if (!m) { conflicts.push(iss.number); continue; }
  const id = m[1];
  const cleanTitle = (m[2] || iss.title).trim();
  const labels = (iss.labels || []).map((l) => (typeof l === "string" ? l : l.name));
  let expectedStatus = iss.state === "closed" ? "done" : "todo";
  if (iss.state === "open") {
    if (labels.includes("status:now") || labels.includes("status:in-progress")) expectedStatus = "in_progress";
    else if (labels.includes("status:review") || labels.includes("needs-review") || labels.includes("status:needs-review")) expectedStatus = "needs_review";
  }
  const expectedBoard = { done: "Done", todo: "Backlog", needs_review: "In review", in_progress: "In progress" };
  if (labels.filter(l => l.startsWith("status:")).length !== 1 ||
      byNumber.get(iss.number) !== expectedBoard[expectedStatus] ||
      (iss.state === "closed") !== labels.includes("status:done")) conflicts.push(iss.number);
  if (expectedStatus === "todo") {
    const detail = iss.body?.match(/^Статус: (waiting_source|queued|continuous)\./m);
    if (detail) expectedStatus = detail[1];
  }
  if (ghMap.has(id)) {
    const prior = ghMap.get(id);
    duplicates.push([id, prior.number, iss.number]);
    if (prior.expectedStatus !== expectedStatus || prior.title !== cleanTitle) conflicts.push(iss.number);
    continue;
  }
  ghMap.set(id, { id, number: iss.number, state: iss.state, title: cleanTitle, expectedStatus, body: iss.body || "" });
}

if (conflicts.length || byNumber.size !== issues.length)
  throw new Error("Check Issues and Project #5 before writing: " + JSON.stringify(conflicts));
let backlogText = fs.readFileSync(BACKLOG_PATH, "utf8");
const localMap = parseBacklog(backlogText);

const missingInLocal = [];
const stateDrift = [];
for (const [id, gh] of ghMap.entries()) {
  const loc = localMap.get(id);
  if (!loc) {
    missingInLocal.push(gh);
  } else if (loc.title !== gh.title) {
    throw new Error("Title differs, reconcile manually: " + id);
  } else if (gh.expectedStatus !== loc.status && !(gh.expectedStatus === "todo" && ["waiting_source","queued","continuous"].includes(loc.status))) {
    stateDrift.push({ id, ghState: gh.state, expectedStatus: gh.expectedStatus, localStatus: loc.status });
  }
}
const extraInLocal = [...localMap.keys()].filter((id) => !ghMap.has(id));

console.log(
  JSON.stringify(
    {
      mode,
      githubIssues: issues.length, uniqueIds: ghMap.size, duplicates,
      localBacklog: localMap.size,
      missingInLocal: missingInLocal.map((x) => `${x.id} (#${x.number})`),
      extraInLocal,
      stateDrift,
    },
    null,
    2
  )
);

if (mode === "apply" && (missingInLocal.length > 0 || stateDrift.length > 0)) {
  for (const d of stateDrift) {
    const re = new RegExp(`(^## ${d.id} — [\\s\\S]*?^Статус: )[\\w-]+(\\.)`, "m");
    if (!re.test(backlogText)) throw new Error("Status not found: " + d.id);
    backlogText = backlogText.replace(re, `$1${d.expectedStatus}$2`);
  }
  for (const gh of missingInLocal) {
    backlogText += `\n\n## ${gh.id} — ${gh.title}\n\nСтатус: ${gh.expectedStatus}. Источник: [GitHub #${gh.number}](https://github.com/${OWNER}/${REPO}/issues/${gh.number}).\n\n${gh.body}\n`;
  }
  fs.writeFileSync(BACKLOG_PATH, backlogText, "utf8");
  console.log("BACKLOG.md mirror updated from GitHub.");
} else if (mode === "check" && (missingInLocal.length > 0 || extraInLocal.length > 0 || stateDrift.length > 0)) {
  process.exitCode = 1;
}
