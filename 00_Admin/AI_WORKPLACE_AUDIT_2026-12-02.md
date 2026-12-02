# Аудит `C:\Users\U_M16X2\Documents\AI workplace` и перенос практик (`PROCESS-080`, `02.12.2026`)

## 1. Цель
Проверить актуальные стандарты, шаблоны и практики в центре правил `C:\Users\U_M16X2\Documents\AI workplace` и перенести в `DorogomilovoUnity` только те, что дают измеримую пользу для 3D-реконструкции Blender → Unity (без копирования неприменимых корпоративных/аналитических стандартов).

## 2. Матрица аудита стандартов центра

| Стандарт / артефакт в `AI workplace` | Статус в `DorogomilovoUnity` | Применимость | Решение / перенесённый артефакт |
|---|---|---|---|
| `GRILL_ME_ADOPTION_2026-10-14.md` + `skills/grill-me`, `grilling` | Уже внедрён | Высокая | Активно используется перед каждым новым узлом/инкрементом |
| `OMNIROUTE_DEVELOPMENT_WORKFLOW.md` | Уже внедрён | Высокая | Используется через `Tools/consultant.ps1` (`EXTERNAL_AI_CURRENT_POLICY.md`) |
| `PERSONA_REVIEW_AND_HUMAN_ACCEPTANCE_STANDARD_2026-10-16.md` | Уже внедрён | Высокая | Применяется в `SPRINT_N_REVIEW.md` с раздельными статусами `technical_verification / ai_review / human_acceptance` |
| `workspace_standards/adr/` (`ADR` + `0002-policy-as-code.md`) | **Перенесено (`PROCESS-080`)** | Высокая | Создан `00_Admin/ADR/ADR-0001-github-ssot-and-visual-atlas.md`; Policy-as-Code воплощён в `THIN_COLLIDER_AUDIT`, `WALKABILITY_AUDIT_PASS`, `sprint_process.py`, `pull_github_backlog.mjs` |
| `SIGNAL_CASE_AND_EVIDENCE_STANDARD_2026-07-22.md` | **Адаптировано (`PROCESS-073` + `PROCESS-080`)** | Средняя | Цепочка `Signal (симптом в Berezhki.exe) → Evidence (фото/дамп) → Case (GitHub Issue) → Intervention (фикс + автоаудит)` закреплена в `00_Admin/TEAM_RULES.md` |
| `EVIDENCE_DRIVEN_DELIVERY_STANDARD_2026-07-20.md` | Уже внедрён | Высокая | Все изменения сопровождаются SHA-256 и просмотренными глазами рендерами |
| `BROWSER_EXTENSION_AND_PAGE_PARSER_STANDARD`, `PRESENTATION_AUTOMATION_STANDARD`, `ATOMIC_ANALYTICS_SOURCE_SET_STANDARD` | Не переносится | Неприменимо | Относятся к браузерным расширениям и BI-дашбордам, не к 3D/Unity |

## 3. Итог (`PROCESS-080`)
- Релевантные бесплатные практики (`ADR`, `Policy-as-Code`, `Signal → Evidence → Case → Intervention`) перенесены и интегрированы с `PROCESS-073`, `PROCESS-081` и `PROCESS-082`.
- Управляемый слой `.ai-workspace/rules` вручную не редактировался.
