# Retrieval-First Workflow

Updated: 2026-02-25

## Goal

Reduce stale/manual context usage by indexing approved docs and retrieving relevant chunks before non-trivial responses.

## Approved Sources

- `workspace_standards/`
- `team_rules/`
- `skills/prompt-pack/`
- `skills/project-rules/`
- `docs/` (`.md`, `.txt`)
- selected snapshot rules:
  - `source_snapshots/telegram_ai_bot/team_rules/`
  - `source_snapshots/arma/team_rules/`

## Build Index

```bash
python scripts/index_center_docs.py
```

Default output:

- `memory-bank/retrieval/index.json`

## Retrieve Context

```bash
python scripts/retrieve_center_context.py "PST supervision and org constraints" --top 5
```

## Operating Rule

Each retrieved chunk exposes `source_role` and `instruction_authority`. Roles explicitly
declared in `artifact_registry.json` distinguish rule, skill, proposal, historical and context.
Retired/superseded entries are historical. Undeclared files are context; old indexes without
roles return unknown. Neither context nor proposals acquire authority from a high search score.
Only rule/skill roles request an applicability check; they never grant permission themselves.
The registry hash is included in the index manifest, including custom subset builds.

Keep Codex memory as complementary context and verify its pointers against current center
sources under `CODEX_MEMORY_AND_DEVELOPMENT_WORKFLOW_STANDARD_2026-07-22.md`.

For any request with architecture/process/policy impact:
1. run retrieval
2. use top relevant chunks as context
3. then produce final recommendation or change

## Maintenance

- Rebuild index after updates in standards, rules, or prompt-pack skills.
- Keep retrieval sources curated to avoid noise.
