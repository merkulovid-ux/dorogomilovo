# Unified Skill Router

Updated: 2026-09-08

## Goal

Provide one routing layer from free-text request to:
1. primary project scope
2. top candidate skills

## Routing Model

1. Keyword routing:
- deterministic matching from `skill_router_keywords.json`

2. Semantic fallback:
- activates when keyword confidence is low
- uses token and character n-gram similarity

3. Hybrid merge:
- combines keyword and semantic results
- keeps highest score per skill

4. Embedding semantic stage:
- optional second-stage semantic ranking from embedding index
- supports providers:
  - `hash` (fast local baseline)
  - `sbert` (SentenceTransformer model)

## Inputs

- request text
- `workspace_standards/skill_router_keywords.json`

## Outputs

- `project_scope` ranked candidates (`ai_workspace`, `telegram_ai_bot`, `arma`, `nutrition_bot`, `alfavibecoding`)
- `scope_status`: `unresolved` when no evidence, `candidates` for inferred scopes, `selected` for an explicit scope
- `skills` ranked candidates with score, method, and matched terms

## Runtime Rule

1. Apply precedence and determine the request boundary from `PRECEDENCE_AND_ROUTING.md`.
2. Route scope and skills within that boundary.
3. Select one lead skill and optional supporting skills.
4. If ambiguity changes the task outcome, ask one focused question and continue independent authorized work.

In normal `auto` routing, a registered skill ID named as a complete query token
is a strong keyword signal; hash embedding similarity must not displace it.
Substring mentions do not get this preference. Explicit semantic exploration
modes retain their behavior; routing still supplies candidates, not authorization.

## Scope Selection Contract

In `auto` and `keywords` modes, scope requires a keyword match. Semantic similarity alone
does not choose the project. Semantic skill ranking remains available independently.
Explicit semantic modes remain available for exploration; their scope results are candidates.

`AI workplace` and `AI Workspace` identify the center. Configured reference phrases such as
`по стандартам AI workplace` do not identify a target. Only that reference occurrence is removed;
a separate target mention still counts. This is a bounded phrase rule, not a full intent parser.

Use `--project-scope <id>` when the caller already knows the target from current project context
or an explicit user path. The ID must exist in the configuration. It overrides inferred scopes,
but never overrides higher-priority instructions or permissions.

Use `--project-path <existing-path>` for an explicit file or directory. The deepest matching
`project_roots` entry wins; roots are relative to the config directory unless absolute.
Unknown paths, duplicate deepest roots and a conflicting `--project-scope` fail explicitly.
Paths resolve filesystem components and symlinks before containment checks; no string-prefix matching.
The current roots cover the center, Telegram and alfavibecoding; other scopes remain selectable by ID.
Do not infer a target path from every quoted source link in a prompt. The caller supplies the target.
Default config, embedding and log paths are anchored to this router's center, independent of cwd.

An empty scope list with `scope_mode: none` and `scope_status: unresolved` is a valid result.
Do not replace it with an arbitrary project. Multiple inferred matches remain candidates;
the highest numeric score is not proof of the user's intended project.

## CLI Usage

```bash
python scripts/route_skills.py "Need user story mapping for MVP release"
```

```bash
python scripts/route_skills.py "Need PST scrum supervision and assessment" --top 7
```

Machine output:

```bash
python scripts/route_skills.py "backend fastapi migration" --json
```

Build embedding index:

```bash
python scripts/build_router_embedding_index.py --provider hash
```

Optional multilingual model:

```bash
python -m pip install -r requirements-router-embeddings.txt
python scripts/build_router_embedding_index.py --provider sbert --model-name sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

## Observability

- Route events log:
  - `memory-bank/router_logs/route_events.jsonl`
- Manual correction log:
  - `memory-bank/router_logs/route_feedback.jsonl`
- Weekly report:
  - `python scripts/router_weekly_report.py --append-changelog`
- Auto changelog:
  - `workspace_standards/ROUTER_CHANGELOG.md`

## Maintenance

- Update `skill_router_keywords.json` when adding/removing skills.
- Rebuild `memory-bank/router_embeddings/index.json` after major matrix updates.
- Update `tests/router_cases.json` for behavior changes.
- Run:
  - `python scripts/test_router.py`
