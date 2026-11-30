# How To Use The Unified Center

## Quick Start

Execution order: `precedence -> routing -> retrieval-first -> execution -> validation`.
The instruction hierarchy in `PRECEDENCE_AND_ROUTING.md` applies before skill selection.
Local rules override inherited defaults, not system, developer, or user instructions.

Default skill discovery applies to every user task: use `find-skills` automatically
at the routing stage. Check installed skills first and select relevant ones before
execution. Search skills.sh/CLI when a needed capability is missing; use public task
keywords. A brief catalog check is sufficient for a simple task. Candidate installation
follows the task's actual authorization and supply-chain review. Report selected skills
concisely when they materially contribute to the work.

User standing instruction 2026-10-14: always apply `grill-me` / `grilling` for a
proportional goal, assumptions and decision check. Ask only material unresolved
questions; do not repeat approved decisions or block a clear authorized task.
Details: `GRILL_ME_ADOPTION_2026-10-14.md`.

1. Open `MASTER_INDEX.md`.
2. Read `PRECEDENCE_AND_ROUTING.md`.
3. Route request with `SKILL_ROUTER.md` (`python scripts/route_skills.py "<request>"`).
4. Select role skills via `ROLE_SKILL_MATRIX.md`.
5. If request is prompt-driven supervision/facilitation, route through `PROMPT_SKILL_MATRIX.md`.
6. For non-trivial tasks, run retrieval-first (`RETRIEVAL_FIRST.md`).
7. Execute task under the active project's hard rules.
8. For data/analytics/import/traceability tasks, also apply `EXECUTION_PRINCIPLES_FOR_DATA_AND_ANALYTICS_2026-04-15.md`.
9. For substantial code/UI/data/AI/parser/dashboard/integration work, apply `EVIDENCE_DRIVEN_DELIVERY_STANDARD_2026-07-20.md` and use the `evidence-driven-delivery` skill.
10. Close substantial work with evidence: checks, artifacts, skipped gates, exclusions, risks, and next item.

## Start A New Project

1. Create or choose an empty project directory.
2. Run `python scripts/project_knowledge_system.py init --project "<path>" --name "<name>" --register`.
3. Fill `.ai-workspace/PROJECT_CONTEXT.md`, `CURRENT_STATE.md`, and `HANDOFF.md`.
4. Register every material input in `.ai-workspace/data/sources.json` and every derived output in
   `.ai-workspace/data/artifacts.json`.
5. Use `status` before substantial work and `update` when the center publishes a new baseline.
6. Put reusable findings in `.ai-workspace/LEARNINGS_INBOX.md`; promote them only after review.

The full contract is `PROJECT_KNOWLEDGE_INHERITANCE_STANDARD_2026-08-11.md`. The center remains
canonical, project memory remains local, and Zettelkasten remains the human-facing knowledge map.

## Domain Standard Routing

- Explicit plan/decision interview: `grill-me` plus its sibling `grilling`.
  Read `GRILL_ME_ADOPTION_2026-10-14.md`. Installation does not start an interview;
  facts are investigated, decisions need user confirmation before implementation.

- Search for a missing agent capability: `find-skills` (Vercel Labs adaptation).
  Check installed skills first, then skills.sh/CLI; review external candidates with
  `skill-supply-chain-auditor`. Installation follows the task's actual authorization.

- PDF extraction, PDF to Markdown, scan/OCR triage: `markitdown-pdf`.

- Browser extension or live-page parser: `BROWSER_EXTENSION_AND_PAGE_PARSER_STANDARD_2026-07-22.md`.
- Multi-file analytics upload: `ATOMIC_ANALYTICS_SOURCE_SET_STANDARD_2026-07-22.md`.
- Impediment, signal, case or evidence matching: `SIGNAL_CASE_AND_EVIDENCE_STANDARD_2026-07-22.md`.
- Follow-up, decision log or effect verification: `ACTION_DECISION_EVIDENCE_LOOP_STANDARD_2026-07-22.md`.
- Quarterly planning and process redesign: `OUTCOME_ROADMAP_AND_PROCESS_CHANGE_STANDARD_2026-07-22.md`.
- Generated PPTX/HTML/PDF: `PRESENTATION_AUTOMATION_STANDARD_2026-07-22.md`.
- Importing knowledge from another project: `CROSS_PROJECT_KNOWLEDGE_INTAKE_STANDARD_2026-07-22.md`.
- Human-facing Russian text, headings, explanations, and analytical conclusions: `human-centered-business-writing`.
- UI design, implementation, or visual audit: `ai-ui-delivery-quality-gate`.
- KPI or analytical dashboard architecture: `decision-dashboard-design`.
- Chrome extension or live-page parser implementation: `browser-extension-engineering` plus the browser extension standard.
- Third-party skill or prompt bundle adoption: `skill-supply-chain-auditor` before execution or installation.
- AI knowledge vault or atomic-note work: use the separate-vault contract and backlog in
  `ZETTELKASTEN_OBSIDIAN_BACKLOG_2026-07-22.md`; never target the personal
  `Zettelkasten-Obsidian` vault.
- Codex memory, global instructions, skill deduplication, or memory promotion: `CODEX_MEMORY_AND_DEVELOPMENT_WORKFLOW_STANDARD_2026-07-22.md`.
- New project, project memory, data lineage, handoff, or center inheritance:
  `PROJECT_KNOWLEDGE_INHERITANCE_STANDARD_2026-08-11.md`.

- Structured LLM output failures, `analysis_contract` / `review_contract`, safe debug packets or offline replay: `llm-contract-debugging`. Read `LLM_CONTRACT_DEBUGGING_AND_OFFLINE_REPLAY_STANDARD_2026-10-16.md`; reuse the production validator and distinguish local regression from live acceptance.

## Memory-Clear Recovery Rule
After any context reset/memory clear:
1. Re-open `PRECEDENCE_AND_ROUTING.md`.
2. Re-open project-specific source rules in `source_snapshots/.../team_rules`.
3. Re-apply role routing from `ROLE_SKILL_MATRIX.md` before coding.

## Change Policy
- Never edit files in `source_snapshots/` manually.
- Put all adaptations in `workspace_standards/`.
- If a source changes, re-copy snapshot then refresh matrix/registry.

## Sync Routine
- Update snapshots from source projects.
- Rebuild `ROLE_SKILL_MATRIX.md` and `SOURCES_REGISTRY.md`.
- Rebuild `PROMPT_SKILL_MATRIX.md` when `docs/Промты Alfa AI.docx` changes.
- Update `skill_router_keywords.json` when adding/removing skills.
- Rebuild router embedding index with `python scripts/build_router_embedding_index.py`.
- Run router smoke checks with `python scripts/route_skills.py "<sample request>"`.
- Run router regression with `python scripts/test_router.py`.
- Rebuild retrieval index with `python scripts/index_center_docs.py`.
- Validate prompt contracts with `python scripts/validate_prompt_contracts.py`.
- Build weekly routing quality report and changelog with `python scripts/router_weekly_report.py --append-changelog`.
- Build docs with `python -m mkdocs build --strict`.
- Validate links from `MASTER_INDEX.md`.
- For a cross-project audit, rebuild the inventory and adoption report before creating a new snapshot.

## Global Defaults For Any Project
- Sync global defaults and regenerate user-level `AGENTS.md`:
  - `powershell -ExecutionPolicy Bypass -File scripts/sync_codex_global_defaults.ps1`
- Result:
  - skills are mirrored to `~/.codex/skills/ai-workplace`
  - compact retrieval-first instructions are written to `C:\Users\U_M16X2\AGENTS.md`
  - the full runtime skill catalog remains installed but is not duplicated in the global prompt
- Priority:
  - project-local `AGENTS.md` and project rules override global defaults
  - global defaults are fallback behavior when project-local rules are absent

## Process roles and AI/human acceptance

For role cards, AI persona reviews, human acceptance and feedback triage, use `persona-acceptance-review` and its templates. Read `PERSONA_REVIEW_AND_HUMAN_ACCEPTANCE_STANDARD_2026-10-16.md`. For temporary external LLM debugging, read `SYNTHETIC_LLM_SANDBOX_STANDARD_2026-10-16.md` through `llm-contract-debugging`; localhost does not imply local inference. Choose roles/data appropriate to the current project, not the historical example's exact six roles or eight fixtures.
