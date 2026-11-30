# Process Model

Updated: 2026-09-08

## Goal

Run a consistent delivery process for rules, skills, and knowledge across ARMA, telegram-ai-bot, and Nutrition Bot.

## Base Principles

1. Source-first:
- Keep original project materials in `source_snapshots/` as immutable copies.

2. Adaptation-second:
- Put all cross-project governance updates in `workspace_standards/`.

3. Precedence before routing:
- Determine applicable instructions and task scope before using `scripts/route_skills.py` to select skills.

4. Retrieval-first (non-trivial tasks):
- Retrieve relevant context chunks before final recommendations or edits.

5. Evidence and QA:
- Validate changes via tests, policy checks, and docs quality gates.

6. Full-cycle closure:
- Complete the authorized result and its applicable checks. Read-only analysis does not authorize implementation.
- For implementation tasks, complete implementation -> validation -> docs update -> runtime verification as applicable.

7. Value-first prioritization:
- Prefer backlog order `P0 -> P1 -> P2 -> P3` unless project-specific rules override it.

8. Example Mapping for behavior changes:
- For gameplay/product behavior changes, capture `Rule/Example/Decision/Owner/Test`.

9. AI guardrail baseline:
- AI-related changes require input contract, fallback chain, and decision/evidence logs.

10. Backlog contract for substantial work:
- Bind delivery to one primary objective with scope, acceptance, DoD, validation, and evidence.

11. Vertical delivery:
- Deliver input/data -> rule -> user-visible output -> validation -> evidence.

12. Deterministic verification:
- Control fixtures, time, randomness, state, viewport, filters, network, and AI responses when applicable.

13. Evidence-driven handoff:
- Report exact checks, artifacts, skipped gates, exclusions, risks, and next action.

14. Cross-project knowledge intake:
- Inventory and classify before copying.
- Treat hash uniqueness as a review signal, not an adoption decision.
- Keep immutable selected snapshots with provenance and place adaptations in `workspace_standards/`.
- Follow `CROSS_PROJECT_KNOWLEDGE_INTAKE_STANDARD_2026-07-22.md`.

Reference sync note:
- `workspace_standards/CROSS_PROJECT_PRINCIPLES_SYNC_2026-02-27.md`

## Runtime Order (Per Request)

1. Apply precedence and determine task scope:
- `workspace_standards/PRECEDENCE_AND_ROUTING.md`
- Read applicable project rules; preserve the user's authorized scope.

2. Route skills within the determined scope:
- `python scripts/route_skills.py "<request>"`
- Use `--project-scope <id>` for a known registered scope; unresolved scope is not a reason to invent a project.

3. Load only relevant supporting skills:
- Skill guidance cannot override the higher-priority instructions already identified.

4. Run retrieval step for complex tasks:
- `python scripts/retrieve_center_context.py "<request>" --top 5`

5. Execute the authorized task and validate:
- regression checks, policy checks, docs checks

- for substantial delivery, apply `workspace_standards/EVIDENCE_DRIVEN_DELIVERY_STANDARD_2026-07-20.md`

6. Log outcomes:
- route events and feedback in `memory-bank/router_logs/`
- weekly changelog in `workspace_standards/ROUTER_CHANGELOG.md`
