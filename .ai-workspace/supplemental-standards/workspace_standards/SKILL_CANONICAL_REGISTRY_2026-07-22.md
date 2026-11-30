# Реестр канонических skills

Дата: 2026-07-22

## Правило

Добавление 14.10.2026: `grill-me` и его обязательный sibling `grilling` —
`skills/domain-experts/`, источник `mattpocock/skills@49dd158d1076134a641b33efb035946536778336`, MIT.
Исходники сохранены в `source_snapshots/mattpocock-grill-me-2026-10-14/`;
адаптация и трансляция: `GRILL_ME_ADOPTION_2026-10-14.md`.

Одно активное имя соответствует одной канонической реализации. Полезные элементы
конкурирующих версий объединяются до архивации, а исходники сохраняются для rollback.

## Решения по найденным повторениям

| Группа | Найдено | Каноническая версия | Решение |
|---|---:|---|---|
| Dogapp expert skills | 23 пары | `ai-workplace/dogapp-experts/*` | Все файлы старого каталога оказались нормализованно идентичным подмножеством; старый каталог архивирован. |
| `ai-ui-delivery-quality-gate` | 2 | Версия центра | Исправлены терминология и путь к checker. |
| `human-centered-business-writing` | 2 | Версия центра | Исправлен путь к checker, добавлен routing. |
| `data-auditor-analytics-ru` | 3 | Версия центра | Объединены traceability, integration и quality gates. |
| `skill-creator` | 2 | `.system/skill-creator` | Системная реализация совместима с runtime; community-версия сохранена как `community-skill-creator-extended`. |
| `skill-installer` | 2 | `.system/skill-installer` | Системная реализация совместима с runtime; community-версия сохранена как `community-skill-installer-extended`. |

## Vercel Labs Find Skills

Canonical active version: `skills/domain-experts/find-skills` in AI Workspace.
Codex mirror: `~/.codex/skills/ai-workplace/domain-experts/find-skills`.
Pinned upstream: `vercel-labs/skills@3694740352eeef5cdd689af694c485f1ff62eec3`.
Immutable original and MIT license: `source_snapshots/vercel_labs_skills_2026-10-01/`.
Adaptation adds local discovery first, supply-chain review and scoped installation.

## Dogapp Canonical Names

`accessibility-mobile-health-app`, `canine-behavior-consultant`,
`canine-nutrition-consultant`, `canine-preventive-care-protocols`,
`clinic-partnership-integration-advisor`, `customer-support-ux-writer-ru`,
`expert-evidence-librarian`, `localization-medical-ru-style`,
`medical-content-plain-language-ru`, `medical-legal-disclaimer-compliance`,
`notification-clinical-priority-designer`, `pet-insurance-claims-advisor`,
`privacy-health-data-compliance`, `product-analytics-pet-health`,
`qa-health-critical-flows`, `retention-lifecycle-crm-pet-owner`,
`supabase-health-data-architect`, `support-triage-playbook`,
`tele-vet-escalation-protocol`, `vaccination-scheduler-expert`,
`vet-medical-safety-reviewer`, `vet-records-documentation-expert`,
`veterinary-pharmacology-safety`.

## Rollback

Архив исходных версий:

`C:/Users/U_M16X2/.codex/backups/skill-consolidation-20260722`

Возврат выполняется только после повторного comparison audit, чтобы не восстановить
конфликтующие имена автоматически.

## LLM contract debugging — 2026-10-16

Canonical active implementation: `skills/domain-experts/llm-contract-debugging`.
Codex mirror: `~/.codex/skills/ai-workplace/domain-experts/llm-contract-debugging`.
This locally authored skill adds precise failure boundaries, safe packets and production replay; generic evidence-driven development remains in its existing skill. No upstream bundle/global plugin installed. See `LLM_CONTRACT_DEBUGGING_AND_OFFLINE_REPLAY_STANDARD_2026-10-16.md`.

## Persona acceptance review — 16.10.2026

Canonical active implementation: `skills/domain-experts/persona-acceptance-review`.
Codex mirror: `~/.codex/skills/ai-workplace/domain-experts/persona-acceptance-review`.
Locally authored instructions and five templates, no third-party runtime installed. `llm-contract-debugging` extended with bounded quote matching and the synthetic sandbox reference; both mirrors synchronized individually. Existing `grill-me`, `grilling` and `evidence-driven-delivery` remain canonical for their existing functions.
