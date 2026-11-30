# PROCESS-061 — перенос процесса Dogapp в Game

11.11.2026. Основание: пользователь попросил после корректной игровой сборки изучить указанный чат Dogapp и перенести спринты, роли и все используемые события в той же форме под наш контекст. До переноса подтверждён `Evidence/UnityMaterials/verified-runtime.txt`: pipeline active, magenta fraction 0, ground/movement PASS; это техническое свидетельство, не приёмка сходства.

## Происхождение

Чат: `019976d5-778d-7980-9aa5-1d48b18ace68`. Через read_thread просмотрены последние шесть turns; это не заявление о чтении всей многолетней переписки. Сохранены только релевантные процессу выдержки: [thread-process-excerpts.json](../../Evidence/ProcessAdoptionDogapp/thread-process-excerpts.json). Они подтверждают работу Sprint18, WIP1, передачи ролей и отдельный QA gate. Актуальные правила/шаблоны определены по файлам.

Рабочий источник: `C:\Users\U_M16X2\Documents\Dogapp`. В старом пути `Documents\ChatGPT\Dogapp` выбранные правила отсутствуют. 22 файла скопированы побайтно в новый неизменяемый snapshot с SHA256: [source-manifest.json](../../Evidence/ProcessAdoptionDogapp/source-manifest.json). Dogapp не изменяется. Полные журналы, зависимости, приватные данные и чужие исполняемые sync-скрипты не копируются.

## Карта переноса

| Источник Dogapp | Решение | Артефакт Game |
|---|---|---|
| AGENTS + TEAM_RULES, актуальные роли и handoffs | adopt; роли реализации/DevOps адаптированы к Unity/tools; ИИ-перспективы явно обозначены | `00_Admin/TEAM_RULES.md` |
| AI_DEVELOPMENT_WORKFLOW + STORY_WORKFLOW | adopt; Intake/Plan/Implement/Verify/Handoff; User Story/Story Mapping/Example Mapping | `00_Admin/AI_DEVELOPMENT_WORKFLOW.md`, canonical BACKLOG.json |
| CLEAN_CODE + KARPATHY | adopt; малые функции, границы эффектов, минимальность, явные допущения/проверки | TEAM_RULES, engineering section |
| SPRINT_18 + reusable SPRINT_PLAN | adopt; цель/capacity/Sprint Backlog/готовность/DoD/роли/риски | `SPRINT_1.md` |
| SPRINT_REVIEW_TEMPLATE + SPRINT_17_REVIEW | adopt full section set; demo, gates, product research, evidence-based panel, advisory and product impact | `00_Admin/SPRINT_REVIEW_TEMPLATE.md` |
| Reusable RETROSPECTIVE + SPRINT_17_RETROSPECTIVE | adopt; recall, facts/patterns, process web research incl applicable Git + Habr, actions/effect check | `00_Admin/SPRINT_RETROSPECTIVE_TEMPLATE.md` |
| SPRINT_EVENT_SEQUENCE_GATE | adopt with Python CLI; same exact forecast marker/latest Next Scrum event, plus chronological event receipts | `Tools/sprint_process.py`, `00_Admin/SPRINT_EVENT_SEQUENCE_GATE.md` |
| ESTIMATION_AND_FORECASTING | adopt relative Fibonacci estimates, rolling own velocity/capacity/working-day forecast; no imported numeric velocity or retrospective task inflation | `00_Admin/ESTIMATION_AND_FORECASTING.md`, BACKLOG_ESTIMATES.json |
| PROCESS_IMPROVEMENT_BACKLOG | adopt first-class process cards with source/effect/owner; mirror canonical IDs | `00_Admin/PROCESS_IMPROVEMENT_BACKLOG.md` |
| Git tracking / sprint-close hygiene | adopt inventory/grouping/secrets/build exclusions; GitHub sync deferred as not_configured in Game | TEAM_RULES; process follow-up in backlog |
| AGENTS acceptance/versioned retest rules | already covered + strengthened; technical/AI/human/release/effect separate | TEAM_RULES and VIS-001 remains needs_review |
| Broad ROLES_SUMMARY / damaged historical role card | historical/context; current AGENTS/TEAM_RULES take precedence; no unrelated CEO/growth pool | source-review-roles.md |
| npm/React/APK/Supabase/veterinary thresholds and domain-specific policies | project-specific, not executable Game instructions | Matrix translated to Blender/Unity; no foreign runtime settings changed |
| AI_WORKPLACE_EXPORT PROCESS_INDEX/templates | reusable context, compared with newer actual rules; conflicts use current source | source-review-events.md |

Exact source file/line audits: [roles](../../Evidence/ProcessAdoptionDogapp/source-review-roles.md), [events](../../Evidence/ProcessAdoptionDogapp/source-review-events.md). Local rules and RC-01..12 remain intact; `.ai-workspace/rules` is not manually edited.

## Явные адаптации и границы

- Первый Game-спринт запускается bootstrap, без выдуманного предыдущего Review/Retro. Исторические технические работы не дают ему готовые SP.
- Daily/refinement — короткие рабочие проверки готовности/плана при активной работе; точного времени/длительности в Dogapp не найдено. Календарных встреч от имени пользователя нет.
- Review/Retro/Forecast будущего Sprint1 стоят queued/not_held. История их не выдумывается. Реальная пользовательская обратная связь pending; AI panel только аналитическая.
- Существующая Codex automation4 PAUSED: пауза сохраняется. Её старый YARD-001 prompt актуализируется на чтение текущего sprint/backlog; новых циклов/покупок/обхода лимитов нет.
- Эффект нового процесса проверять на следующем закрытом инкременте и Retro. Успешное внедрение gate не доказывает точности дома.

## Приёмка переноса

Нужны: hash preservation, исходные ID/статусы кроме явно записанной передачи PROCESS061→EXPORT060; команды gate/test, запрещённый Sprint2 пока нет Review/Retro; обновлённые Example Mapping и handoff. Итоговые результаты — `Evidence/ProcessAdoptionDogapp/validation.json`.
