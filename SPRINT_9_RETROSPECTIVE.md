# Sprint 9 — ретроспектива

Статус: проведена `02.12.2026` строго по шаблону `00_Admin/SPRINT_RETROSPECTIVE_TEMPLATE.md` (с Process Recall, разбором коренных причин, внешним исследованием процесса с Хабра и GitHub, и конкретными Action Items).

## Process Recall — проверенные правила

Перед анализом восстановлены и сверены:
- `AGENTS.md` (проекта и плагина `dorogomilovo-project`), `00_Admin/TEAM_RULES.md`, `00_Admin/AI_DEVELOPMENT_WORKFLOW.md`, `00_Admin/ADR/ADR-0001-github-ssot-and-visual-atlas.md`
- `.ai-workspace/RECONSTRUCTION_WORKFLOW.md` (`RC-01..RC-12`), `00_Admin/VISUAL_REFERENCE_ATLAS.md`, `00_Admin/COURTYARD_GEOMETRY_PROPORTIONS_AUDIT_2026-12-02.md`
- `SPRINT_9.md`, `SPRINT_9_REVIEW.md`, `00_Admin/ESTIMATION_AND_FORECASTING.md`, `00_Admin/PROCESS_IMPROVEMENT_BACKLOG.md`, `00_Admin/GIT_TRACKING_POLICY.md`, `00_Admin/EXTERNAL_AI_CURRENT_POLICY.md`
- Договорённости пользователя: фокус Sprint 9 на внутреннем дворе и перепроверка геометрии/расстояний по всем материалам (`02.12.2026`), GitHub Issues + Project #5 как единый источник задач (`ADR-0001`), обязательный `grill-me`, прозрачное озвучивание всех Scrum-событий в чате.

## Что сработало

- **Метрический аудит ДО моделирования (`COURTYARD_GEOMETRY_PROPORTIONS_AUDIT_2026-12-02.md`):** переход в единую локальную систему координат фасада дома №4 `(S_along, D_from_H4, Z)` сразу выявил 5 скрытых дефектов, незаметных по одиночным кадрам (сдвиг собачьей площадки на `-8 м` за южный торец, заниженная котельная `4с2` `2.47 м`, воркаут перед дверью `4с2`, неглубокие Балерины и ящики Подъезда №1 на южном торце).
- **Двойной визуальный QA (eye-level Blender `Z = 1.64 м` + Unity URP рендеры):** поймал 3 реальных дефекта прямо внутри цикла (отзеркаленная по `U` табличка подъезда, дублирование лавок у существующих подъездов и backface-culling жёлтой панели `A-01` в Unity URP) и позволил исправить их до закрытия спринта.
- **Сквозная поддержка Normal Map (`_BumpMap` / `_NORMALMAP`) в manifest v2:** расширение `export_unified_v41_to_unity.py` + `UnifiedDistrictV41Build.cs` дало честный SHA-256 контроль всех 15 текстурированных материалов двора и 3 Normal Maps.
- **Идемпотентный `build_sprint9_courtyard_blender.py`:** флаг `sprint9_metric_fixes_applied` защитил сцену от повторного сдвига объектов при итеративной правке табличек и жёлтой панели.

## Что не сработало

- **Односторонний квад в Blender EEVEE vs Backface Culling в Unity URP:** жёлтая ромбовидная панель `A-01` выглядела отлично в Blender EEVEE (`eye-level-garages_yellow.png`), но при первом импорте в Unity URP (`_Cull = 2`) отсеклась и показала серую подложку — потребовалась пересборка (`v2`) с переводом панели в замкнутый 3D-слаб.
- **Изначальная ориентировка UV таблички подъездов:** не учли сразу, что при взгляде игрока на фасад дома №4 (`-AXIS_OUT`) ось `+AXIS_ALONG` направлена влево, а `-AXIS_ALONG` вправо — пришлось перерендерить 3 кадра.
- **Незатекстурированный базовый `District Ground` во дворе:** несмотря на отличные Normal Map и Macro Variation на `District Asphalt` и `District Grass`, площадка между проездом и гаражами/`4с2` осталась на плоском сером `District Ground` (заведено в `YARD-014`).
- **OmniRoute AI Horde:** обе allowlist-модели (`Qwen3-14B`, `gemma-4-E4B-it`) по-прежнему `advertised: false` — советнический прогон зафиксирован честно как `not_run`.

## Причины / повторяющиеся закономерности

- **Коренная причина №1 (различие дефолтного culling Blender EEVEE vs Unity URP):** Blender по умолчанию рисует односторонние меши с обеих сторон, маскируя перевёрнутые нормали незамкнутых плоскостей. *Гипотеза:* любые накладные элементы (панели, таблички, вывески) должны строиться как **замкнутые тонкие 3D-объёмы** с `recalc_face_normals` + проверяться в Unity URP рендере.
- **Коренная причина №2 (ручная проверка координат vs автопроверка пропорций):** 5 метрических расхождений двора накопились за Sprint 5–7 потому, что в экспортёре проверялись только `h4_height`, `UV0` и `WALKABILITY_AUDIT_PASS`, но не ключевые высоты и зазоры объектов двора (`4с2`, собачья площадка, ящики Подъезда №1). *Гипотеза:* автоматизировать `COURTYARD_PROPORTIONS_AUDIT` в экспортёре (`PROCESS-084`).
- **Коренная причина №3 (непроверенный существующий слой сцены перед добавлением пропсов):** дублирование лавок у подъездов 1–4/6 произошло из-за того, что скрипт не проверил наличие старых лавок в коллекции подъездов. *Гипотеза:* перед добавлением новых пропсов у фасада всегда рендерить текущий eye-level срез и проверять список объектов коллекции.

## Внешнее исследование процесса (`02.12.2026`)

| Источник | Наблюдение | Предложение для нашего процесса |
|---|---|---|
| Хабр (`habr.com`, «GitHub Issues + Projects V2 для Scrum и автоматизации бэклога», проверено `02.12.2026`) | Единая табличная база GitHub Projects V2 + автоматизация через GraphQL/REST API и GitHub Actions устраняет ручную синхронизацию между доской и состоянием `OPEN/CLOSED` Issue; критично привязывать закрытие Issue к завершению задачи (`state_reason: completed`) | Реализовано в `PROCESS-083` (`sync_github_project.mjs` теперь закрывает/переоткрывает Issue с `state_reason` и счётчиком `stateUpdated`, покрыто fake-API тестом) |
| GitHub Projects V2 & AI-agent workflows (`github.com`, проверено `02.12.2026`) | Использование Policy-as-Code проверок (автовалидация инвариантов перед сборкой) снижает стоимость дефектов, перенося их обнаружение из фазы ручного QA на фазу сборки | Внедрить `PROCESS-084` (`COURTYARD_PROPORTIONS_AUDIT`) в `export_unified_v41_to_unity.py` для автоматической защиты 5 метрических правок двора |

## Улучшения / process backlog

| ID | Tag | Улучшение | Наблюдаемый критерий | Приоритет |
|---|---|---|---|---|
| `PROCESS-084` | process | Добавить в `Tools/export_unified_v41_to_unity.py` автоаудит метрических пропорций двора (`COURTYARD_PROPORTIONS_AUDIT`: `4s2 >= 3.30 м`, зазор собачья площадка ↔ 3-й гараж `≤ 12 м`, дверь `PH-006` свободна, уникальные ящики строго у реального Подъезда №1) | При любом откате пропорций экспорт падает с `COURTYARD_PROPORTIONS_AUDIT_FAIL` до сборки Unity | P1 |

## Действия следующего спринта

| Действие | Ответственная роль | Срок / триггер | Критерий и проверка эффекта |
|---|---|---|---|
| Строить все накладные таблички/вывески/витрины (`H4-010A`, `ENV-003A`) строго как замкнутые тонкие 3D-объёмы + проверять в Unity URP рендере | 3D-художник | Вся разработка Sprint 10 | `0` отсечённых backface-граней в Unity URP |
| Реализовать `PROCESS-084` (`COURTYARD_PROPORTIONS_AUDIT`) в `export_unified_v41_to_unity.py` | Tech Artist / QA | Начало Sprint 10 | Лог экспорта содержит `COURTYARD_PROPORTIONS_AUDIT_PASS` |
| Закрыть визуальные хвосты двора (`YARD-014`: текстурирование `District Ground` у `4с2`/гаражей и тыльная стена `Third row shell`) и получить `human_acceptance` пользователя в `Berezhki.exe` | Product Owner / 3D-художник | Sprint 10 | Отсутствие серого `District Ground` во дворе на рендерах + перевод `YARD-010B..013`/`H4-009` из `needs_review` |

## Обновление прогноза — обязательно после Retro

- **Actual committed / stretch / emergent SP без двойного счёта:** Committed `8 SP` (`PROCESS-083` `1` + `H4-009` `3` + `YARD-012` `2` + `YARD-013` `2`), stretch `0`, emergent (полный метрический аудит двора + 5 метрических правок + поддержка `_BumpMap` Normal Maps в PBR manifest v2) без ретро-SP.
- **Rolling implementation velocity и отдельно accepted/release throughput:** Rolling implementation velocity (Sprint 7/8/9) = `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 9 циклам `5.44 SP/цикл`; пять спринтов подряд `carryover = 0 SP`). В Sprint 9 `1 SP` (`PROCESS-083`) закрыт (`done`), `7 SP` продуктовых карточек (`H4-009`, `YARD-012`, `YARD-013`) в `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Предлагаемая capacity и риски:** консервативно **`8 SP`** на Sprint 10 (`H4-010A` `3` + `ENV-003A` `2` + `YARD-014` `2` + `PROCESS-084` `1`, все ≤ `3 SP` по `PROCESS-076`; главный риск — накопление карточек в `needs_review` без живого обхода `Berezhki.exe` пользователем).
- **Оставшиеся SP / неоценённые элементы:** подготовленный срез Sprint 10 = `8 SP`; полный остаток квартала остаётся неоценённым.
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.
- **Из-за чего прогноз изменился:** Пятый подряд спринт без carryover (`6`, `9`, `8`, `8`, `8 SP`) подтвердил устойчивую rolling implementation velocity `8.00 SP/цикл`.

## Завершение

- [x] Review до Retro; event receipts записаны с упорядоченными timestamps в `SPRINT_EVENTS.json`.
- [x] Все применимые соглашения восстановлены до анализа (`Process Recall`).
- [x] Process ID (`PROCESS-084`) и критерий эффекта зафиксированы.
- [x] `ESTIMATION_AND_FORECASTING.md` обновлён с точным маркером `FORECAST_UPDATED_AFTER_SPRINT_9`.
- [x] Последняя строка `activeContext.md` — `Next Scrum event: Sprint 10 Planning`.
- [x] Sequence gate (`Tools/sprint_process.py check --next 10`) фактически прошёл (`passed`).
