# Unified Rules Center

Updated: 2026-08-11

## Structure
- `source_snapshots/` - immutable source copies from projects.
- `workspace_standards/` - unified operating docs (priority, routing, process, matrix).
- `skills/prompt-pack/` - normalized skill-pack created from Alfa AI prompt library.
- `memory-bank/` - active context notes.

## Start Here
1. `workspace_standards/PRECEDENCE_AND_ROUTING.md`
2. `workspace_standards/SKILL_ROUTER.md`
3. `workspace_standards/PROCESS_MODEL.md`
4. `workspace_standards/RETRIEVAL_FIRST.md`
5. `workspace_standards/ROLE_SKILL_MATRIX.md`
6. `workspace_standards/PROMPT_SKILL_MATRIX.md`
7. `workspace_standards/PROMPT_SCHEMA.md`
8. `workspace_standards/SOURCES_REGISTRY.md`
9. `workspace_standards/HOW_TO_USE.md`
10. `workspace_standards/adr/README.md`
11. `workspace_standards/ROUTER_CHANGELOG.md`
12. `workspace_standards/CENTER_IMPROVEMENT_BACKLOG.md`
13. `workspace_standards/CROSS_PROJECT_PRINCIPLES_SYNC_2026-02-27.md`
14. `workspace_standards/GLOBAL_DEFAULTS_SYNC_REPORT_2026-02-27.md`
15. `workspace_standards/DOGAPP_VISUAL_LAYOUT_INTEGRATION_PLAYBOOK_2026-02-28.md`
16. `workspace_standards/EXECUTION_PRINCIPLES_FOR_DATA_AND_ANALYTICS_2026-04-15.md`
17. `workspace_standards/EVIDENCE_DRIVEN_DELIVERY_STANDARD_2026-07-20.md`
18. `workspace_standards/BROWSER_EXTENSION_AND_PAGE_PARSER_STANDARD_2026-07-22.md`
19. `workspace_standards/SIGNAL_CASE_AND_EVIDENCE_STANDARD_2026-07-22.md`
20. `workspace_standards/ATOMIC_ANALYTICS_SOURCE_SET_STANDARD_2026-07-22.md`
21. `workspace_standards/ACTION_DECISION_EVIDENCE_LOOP_STANDARD_2026-07-22.md`
22. `workspace_standards/OUTCOME_ROADMAP_AND_PROCESS_CHANGE_STANDARD_2026-07-22.md`
23. `workspace_standards/PRESENTATION_AUTOMATION_STANDARD_2026-07-22.md`
24. `workspace_standards/CROSS_PROJECT_KNOWLEDGE_INTAKE_STANDARD_2026-07-22.md`
25. `workspace_standards/CENTER_STORAGE_IMPROVEMENT_BACKLOG_2026-07-22.md`
26. `workspace_standards/ZETTELKASTEN_OBSIDIAN_BACKLOG_2026-07-22.md`
27. `workspace_standards/CODEX_MEMORY_AND_DEVELOPMENT_WORKFLOW_STANDARD_2026-07-22.md`
28. `workspace_standards/SKILL_CANONICAL_REGISTRY_2026-07-22.md`
29. `workspace_standards/CENTER_GOVERNANCE_STANDARD_2026-08-11.md`
30. `workspace_standards/PROJECT_KNOWLEDGE_INHERITANCE_STANDARD_2026-08-11.md`

## Reusable LLM Debugging Practice

- [Contract diagnostics and offline replay](LLM_CONTRACT_DEBUGGING_AND_OFFLINE_REPLAY_STANDARD_2026-10-16.md) — transport/JSON/schema/semantic failure classes, safe packets, production replay and sequential environment access.
- Canonical skill: `skills/domain-experts/llm-contract-debugging/SKILL.md`.
- Intake evidence: `memory-bank/project-audits/2026-10-16-llm-contract-debugging/ADOPTION_REPORT.md`.

## Machine-readable Governance

Plan interviews: [Grill Me adoption](GRILL_ME_ADOPTION_2026-10-14.md), canonical
`skills/domain-experts/grill-me` and required sibling `grilling`.

Development second-opinion tools: [OmniRoute workflow](OMNIROUTE_DEVELOPMENT_WORKFLOW.md).

- Artifact classes and lifecycle: `workspace_standards/artifact_registry.json`
- Canonical path contracts: `workspace_standards/path_contracts.json`
- Cross-document assertions: `workspace_standards/rule_consistency_contract.json`
- Source lifecycle: `workspace_standards/source_lifecycle.json`
- DOCX/TXT parity pairs: `workspace_standards/document_parity_pairs.json`
- New-project baseline: `workspace_standards/project_inheritance_profile.json`
- Project catalogue and inheritance state: `workspace_standards/project_registry.json`

## New Project Bootstrap

- Initialize rules, memory, data lineage, evidence, and handoff:
  `python scripts/project_knowledge_system.py init --project "<path>" --name "<name>" --register`
- Check drift from the center:
  `python scripts/project_knowledge_system.py status --project "<path>"`
- Update only unchanged managed rules:
  `python scripts/project_knowledge_system.py update --project "<path>"`
- Operating contract:
  `workspace_standards/PROJECT_KNOWLEDGE_INHERITANCE_STANDARD_2026-08-11.md`.
- GPT-6 operating pack: `workspace_standards/GPT6_OPERATING_PACK_2026-09-08.md`.
- GPT-6 profile: `workspace_standards/GPT6_PROFILE.json`.
- Pilot decision template: `workspace_standards/GPT6_PILOT_DECISION_TEMPLATE.md`.

## Snapshot Sources
- ARMA: `source_snapshots/arma/`
- telegram-ai-bot: `source_snapshots/telegram_ai_bot/`
- Nutrition Bot: `source_snapshots/nutrition_bot/`
- Alfa browser extensions: `source_snapshots/alfa_plugins_2026-07-22/`
- Contracting analytics backend: `source_snapshots/alfavibecoding_2026-07-22/`
- Current Delivery Cockpit rules: `source_snapshots/alfavibecoding_2026-08-11/`
- Impediment analytics: `source_snapshots/impediments_analyzer_2026-07-22/`
- Multi-role orchestration: `source_snapshots/agilta_orchestration_2026-07-22/`
- Presentation automation: `source_snapshots/presentation_service_2026-07-22/`
- Quarterly outcome roadmap: `source_snapshots/quarterly_outcome_roadmap_2026-07-22/`
- Process restart audit: `source_snapshots/process_restart_audit_pack_2026-07-22/`
- Action/decision/evidence model: `source_snapshots/ksm_action_decision_evidence_2026-07-22/`
- Reviewed reusable Codex skills: `source_snapshots/codex_internal_skills_2026-07-22/`
- Codex memory refactor sources: `source_snapshots/codex_memory_refactor_sources_2026-07-22/`

## Audit Reports

- Documents inventory: `memory-bank/project-audits/2026-07-22/README.md`
- Adoption decisions: `memory-bank/project-audits/2026-07-22/ADOPTION_REPORT.md`
- Codex skill adoption: `memory-bank/project-audits/2026-07-22/CODEX_SKILL_ADOPTION_REPORT.md`
- Codex memory refactor: `memory-bank/project-audits/2026-07-22/CODEX_MEMORY_REFACTOR_REPORT.md`
- Center governance refactor: `memory-bank/project-audits/2026-08-11/AI_WORKSPACE_REFACTOR_REPORT.md`
- Delivery Cockpit snapshot diff: `memory-bank/project-audits/2026-08-11/DELIVERY_COCKPIT_SNAPSHOT_DIFF.md`

## Normalized Readable Copies
- `workspace_standards/normalized/arma/team_rules`
- `workspace_standards/normalized/telegram_ai_bot/team_rules`

## UI Design Skills
Canonical adoption and guards: [UI_DESIGN_SKILLS_ADOPTION_2026-10-14.md](UI_DESIGN_SKILLS_ADOPTION_2026-10-14.md). UI UX Pro Max, Impeccable and Web Design Guidelines are installed in skills/domain-experts and keyword routing.

## Role review and synthetic LLM sandbox — 16.10.2026

- [Persona reviews and human acceptance](PERSONA_REVIEW_AND_HUMAN_ACCEPTANCE_STANDARD_2026-10-16.md) — process role cards, behavioral scenarios, versioned feedback and separate real decisions.
- [Synthetic LLM sandbox](SYNTHETIC_LLM_SANDBOX_STANDARD_2026-10-16.md) — fixed corpus, isolated profiles, egress guards, cancellation and rollback.
- Canonical skill and templates: `skills/domain-experts/persona-acceptance-review/SKILL.md`.
- Reviewed source: `source_snapshots/persona_and_synthetic_practices_2026-10-16/PROVENANCE.json`.
- Adoption: `memory-bank/project-audits/2026-10-16-persona-and-synthetic-practices/ADOPTION_REPORT.md`.
