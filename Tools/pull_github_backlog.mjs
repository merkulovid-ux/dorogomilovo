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
    `gh issue list --repo ${OWNER}/${REPO} --state all --limit 200 --json number,title,state,labels,body`,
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
const ghMap = new Map();
for (const iss of issues) {
  const m = iss.title.match(/^([A-Z0-9]+(?:-[A-Z0-9]+)+)\s*(?:[—:-]\s*)?(.*)$/);
  if (!m) continue;
  const id = m[1];
  const cleanTitle = (m[2] || iss.title).trim();
  const labels = (iss.labels || []).map((l) => (typeof l === "string" ? l : l.name));
  let expectedStatus = iss.state === "closed" ? "done" : "todo";
  if (iss.state === "open") {
    if (labels.includes("status:now") || labels.includes("status:in-progress")) expectedStatus = "in_progress";
    else if (labels.includes("status:review") || labels.includes("needs-review") || labels.includes("status:needs-review")) expectedStatus = "needs_review";
  }
  ghMap.set(id, { id, number: iss.number, state: iss.state, title: cleanTitle, expectedStatus, body: iss.body || "" });
}

let backlogText = fs.readFileSync(BACKLOG_PATH, "utf8");
const localMap = parseBacklog(backlogText);

const missingInLocal = [];
const stateDrift = [];
for (const [id, gh] of ghMap.entries()) {
  const loc = localMap.get(id);
  if (!loc) {
    missingInLocal.push(gh);
  } else if ((gh.state === "closed" && loc.status !== "done") || (gh.state === "open" && loc.status === "done")) {
    stateDrift.push({ id, ghState: gh.state, expectedStatus: gh.expectedStatus, localStatus: loc.status });
  }
}
const extraInLocal = [...localMap.keys()].filter((id) => !ghMap.has(id));

console.log(
  JSON.stringify(
    {
      mode,
      githubIssues: ghMap.size,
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
    const re = new RegExp(`(## ${d.id} — [^\\n]+\\n\\nСтатус: )[\\w-]+(\\.)`);
    backlogText = backlogText.replace(re, `$1${d.expectedStatus}$2`);
  }
  for (const gh of missingInLocal) {
    backlogText += `\n\n## ${gh.id} — ${gh.title}\n\nСтатус: ${gh.expectedStatus}. Источник: GitHub Issue #${gh.number}.\n`;
  }
  fs.writeFileSync(BACKLOG_PATH, backlogText, "utf8");
  console.log("BACKLOG.md mirror updated from GitHub.");
} else if (mode === "check" && (missingInLocal.length > 0 || extraInLocal.length > 0 || stateDrift.length > 0)) {
  process.exitCode = 1;
}
