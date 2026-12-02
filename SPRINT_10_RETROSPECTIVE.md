# Sprint 10 — ретроспектива

Статус: проведена `02.12.2026` строго по шаблону `00_Admin/SPRINT_RETROSPECTIVE_TEMPLATE.md` (с Process Recall, разбором коренных причин, внешним исследованием процесса с Хабра по Policy-as-Code / AI-агентам QA и конкретными Action Items).

## Process Recall — проверенные правила

Перед анализом восстановлены и сверены:
- `AGENTS.md` (проекта и плагина `dorogomilovo-project`), `00_Admin/TEAM_RULES.md` (включая `PROCESS-083..085`), `00_Admin/AI_DEVELOPMENT_WORKFLOW.md`, `00_Admin/ADR/ADR-0001-github-ssot-and-visual-atlas.md`
- `.ai-workspace/RECONSTRUCTION_WORKFLOW.md` (`RC-01..RC-12`), `00_Admin/VISUAL_REFERENCE_ATLAS.md`, `00_Admin/SWARM_COURTYARD_AUDIT_SPRINT10_2026-12-02.md`
- `SPRINT_10.md`, `SPRINT_10_REVIEW.md`, `00_Admin/ESTIMATION_AND_FORECASTING.md`, `00_Admin/PROCESS_IMPROVEMENT_BACKLOG.md`, `00_Admin/GIT_TRACKING_POLICY.md`, `00_Admin/EXTERNAL_AI_CURRENT_POLICY.md`
- Договорённости пользователя: запуск роя агентов со скиллами из `AI workplace` на планировании для ревизии всех фото и Атласа (`02.12.2026`), фокус Sprint 10 на размерах и расположении объектов внутреннего двора, GitHub Issues + Project #5 как единый источник задач (`ADR-0001`), обязательный `grill-me`, прозрачное озвучивание всех Scrum-событий в чате.

## Что сработало

- **Роевой 5-агентный аудит на планировании (`SWARM_COURTYARD_AUDIT_SPRINT10_2026-12-02.md`):** параллельная работа 5 специализированных ролей со скиллами `AI workplace` (`game-survey-control`, `game-reference-cameras`, `game-archviz`, `game-environment-art`, `role-14-quality-lead`, `role-08-product-owner`) над полным метрическим дампом (`40` коллекций, `1 858` мешей) + реальными фото вскрыла корневые причины сразу всех системных багов (яма `Z = -0.15 м` на юге, уничтожение листвы `Sapling Leaf*` децимацией `COLLAPSE`, пересечение воркаута и баскетбольной коробки `2.61×3.40 м`, перевёрнутые нормали цоколя `4с2`, устаревшие имена 2 камер Unity и расположение `V41` на `S = 84.7`).
- **Policy-as-Code инварианты `PROCESS-084` (`COURTYARD_PROPORTIONS_AUDIT`):** автопроверка окупилась мгновенно — на первом же экспорте поймала баг `rotation_mode = 'QUATERNION'` у всех трёх `CC0 :: ParkedCar` (`W_D = 3.37 м > 2.20 м`) ещё ДО запуска Unity!
- **Селективная децимация `decimate_sapling_preserve_leaves` + `_Cull = 0` в URP:** вернула летнюю зелёную листву всем деревьям двора без взрыва полигонажа (`1.65M` треуг., `51` `LODGroup`, `0` ошибок сборки).
- **Двойной визуальный QA (9 eye-level кадров Blender + 10 кадров Unity URP):** поймал 3 тонких визуальных дефекта (утопленный из-за 4°-наклона старый мурал `A06`, непокрытый кусок `District Ground` перед `A07`, камеру `playgrounds` на `Z = 6.5 м` внутри кроны клёна) и позволил устранить их за 2 минуты до закрытия спринта.

## Что не сработало

- **Игнорирование `rotation_mode = 'QUATERNION'` при программном вращении импортированных CC0-объектов:** запись `car.rotation_euler.z` не подействовала на импортированные машины, пока не перевели их явно в `rotation_mode = "XYZ"`.
- **Несанитизированное имя `_Collision.asset` в `UnifiedDistrictV41Build.cs`:** двоеточие `::` в имени `YARD010A :: Expanded dog park lawn candidate` уронило первую сборку Unity 6 на строке 321 (потеряно ~3 минуты на пересборку).
- **Крэш Intel OpenGL-драйвера (`igxelpicd64.dll`) на выходе Blender 5.2 после рендера EEVEE:** все 9 PNG сохранились чисто (`EYE_LEVEL_QA_PASS`), но ненулевой exit code на выходе оборвал цепочечный PowerShell-скрипт до старта Unity.
- **Устаревший allowlist бесплатных моделей OmniRoute AI Horde:** два спринта подряд `Qwen3-14B` и `gemma-4-E4B-it` имеют `advertised: false` при `439` доступных моделях в каталоге — советнический прогон снова `not_run`.

## Причины / повторяющиеся закономерности

- **Коренная причина №1 (разные режимы поворота у импортированных CC0 и процедурных мешей):** импортёры GLTF/FBX создают объекты в режиме `QUATERNION`, а скрипты правок ожидают `XYZ`. *Гипотеза:* любые скрипты поворота объектов в Blender должны принудительно выставлять `obj.rotation_mode = "XYZ"` перед изменением углов и проверяться автоаудитом AABB/OBB (`PROCESS-084`).
- **Коренная причина №2 (имена коллекций/мешей с `::` как часть файловых путей Unity):** конвенция именования `YARD010A :: ...` удобна в Blender Outliner, но содержит запрещённый в Windows/Unity символ `:`. *Гипотеза:* все генераторы путей в `Assets/Game/Editor/*.cs` должны всегда прогонять имена через `Regex.Replace(name, @"[^a-zA-Z0-9_\-\.]", "_")` (уже исправлено в `UnifiedDistrictV41Build.cs`).
- **Коренная причина №3 (неавтоматизированный refresh каталога бесплатных моделей AI Horde):** модели в AI Horde ротируются динамически, а allowlist в `Tools/consultant.mjs` зашит статически. *Гипотеза:* выполнить `PROCESS-086` (`1 SP`) — актуализировать allowlist по живому каталогу OmniRoute.

## Внешнее исследование процесса (`02.12.2026`)

| Источник | Наблюдение | Предложение для нашего процесса |
|---|---|---|
| Хабр (`habr.com`, «Policy-as-Code и автоматические гейты качества при работе ИИ-агентов с кодовой базой», проверено `02.12.2026`) | Когда ИИ-агенты вносят десятки изменений в сложный проект, ручного ревью недостаточно — без жёстких машиночитаемых инвариантов (Policy-as-Code) возникают «тихие» регрессии и архитектурный дрейф ("architecture slop") | Подтверждено на практике в Sprint 10: `COURTYARD_PROPORTIONS_AUDIT` (`PROCESS-084`) в `export_unified_v41_to_unity.py` в первый же прогон поймал `QUATERNION`-дефект машин до Unity; расширяем этот подход в `PROCESS-085` (автопроверка 3D-слабов/нормалей и pre-prop инвентаризации) |
| HashiCorp Policy-as-Code & CI Gates (`hashicorp.com`, проверено `02.12.2026`) | Наиболее эффективные политики проверяются на границе артефакта (перед сборкой/экспортом) и выдают конкретный диагностический дифф с координатами нарушителя | Наш `COURTYARD_PROPORTIONS_AUDIT` уже печатает точное имя объекта и фактическое отклонение (`W_D=3.37m (>2.20)`); в будущих проверках сохранять тот же формат точной диагностики |

## Улучшения / process backlog

| ID | Tag | Улучшение | Наблюдаемый критерий | Приоритет |
|---|---|---|---|---|
| `PROCESS-085` | process | Автоконтроль замкнутых 3D-слабов/нормалей (`signed_volume > 0`), UV-базиса текста табличек и pre-prop инвентаризации коллекций в экспортёре (`TEAM_RULES.md` + `export_unified_v41_to_unity.py`) | `0` отсечённых backface-граней и `0` дублей урн/лавок/бордюров | P1 |
| `PROCESS-086` | process | Актуализация allowlist бесплатных моделей AI Horde в `Tools/consultant.mjs` и `EXTERNAL_AI_CURRENT_POLICY.md` по живому каталогу OmniRoute | `Tools/consultant.ps1 models` показывает ≥ 2 модели с `advertised: true` + валидная квитанция | P2 |

## Действия следующего спринта

| Действие | Ответственная роль | Срок / триггер | Критерий и проверка эффекта |
|---|---|---|---|
| Подготовить и провести живую пользовательскую приёмку двора (`QA-002`: `00_Admin/COURTYARD_HUMAN_ACCEPTANCE_SPRINT10.md`) по `Berezhki.exe` | QA / Product Owner | Начало Sprint 11 | Сформирован маршрут по 8 точкам Атласа; накопленные карточки двора переведены из `needs_review` только по реальному решению пользователя |
| В обёртках Blender EEVEE проверять `EYE_LEVEL_QA_PASS` по числу сохранившихся PNG, чтобы крэш `igxelpicd64.dll` на выходе драйвера не срывал ночные/цепочечные прогоны | Tools / QA | Sprint 11 | Цепочка Blender QA → Unity build завершается без ложного сбоя на выходе драйвера |
| При работе над `H4-011` (перенос `V41` на реальный Подъезд №5) или `H4-010A` строго проверять `rotation_mode = "XYZ"`, замкнутые 3D-слабы и `342/342` лучей `scene.ray_cast` | 3D-художник / QA | Sprint 11 | `COURTYARD_PROPORTIONS_AUDIT_PASS` + `342/342` лучей + `WALKABILITY_AUDIT_PASS` |

## Обновление прогноза — обязательно после Retro

- **Actual committed / stretch / emergent SP без двойного счёта:** Committed `8 SP` (`PROCESS-084` `1` + `YARD-015` `2` + `YARD-017` `2` + `YARD-016` `3`), stretch `0`, emergent (5-агентный роевой аудит 40 коллекций / 1 858 мешей, заведение 10 новых карточек в бэклог, поглощение `YARD-014`) без ретро-SP.
- **Rolling implementation velocity и отдельно accepted/release throughput:** Rolling implementation velocity (Sprint 8/9/10) = `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 10 циклам `5.70 SP/цикл`; **шесть спринтов подряд `carryover = 0 SP`**). В Sprint 10 `1 SP` (`PROCESS-084`) закрыт (`done`), `7 SP` продуктовых карточек двора (`YARD-015`, `YARD-017`, `YARD-016`) в `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Предлагаемая capacity и риски:** консервативно **`8 SP`** на Sprint 11 (все карточки ≤ `3 SP` по `PROCESS-076`; главный продуктовый риск — накопление `19 SP` карточек в `needs_review` без живого обхода `Berezhki.exe` пользователем, поэтому в Sprint 11 рекомендуется включить `QA-002` `1 SP`).
- **Оставшиеся SP / неоценённые элементы:** подготовленный срез Sprint 11 = `8 SP`; полный остаток квартала остаётся неоценённым.
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.
- **Из-за чего прогноз изменился:** Шестой подряд спринт без carryover (`6`, `9`, `8`, `8`, `8`, `8 SP`) подтвердил стабильную rolling implementation velocity `8.00 SP/цикл`; при этом приоритет живой приёмки `QA-002` вырос.

## Завершение

- [x] Review до Retro; event receipts записаны с упорядоченными timestamps в `SPRINT_EVENTS.json`.
- [x] Все применимые соглашения восстановлены до анализа (`Process Recall`).
- [x] Process IDs (`PROCESS-085`, `PROCESS-086`) и критерии эффекта зафиксированы.
- [x] `ESTIMATION_AND_FORECASTING.md` обновлён с точным маркером `FORECAST_UPDATED_AFTER_SPRINT_10`.
- [x] Последняя строка `activeContext.md` — `Next Scrum event: Sprint 11 Planning`.
- [x] Sequence gate (`Tools/sprint_process.py check --next 11`) фактически прошёл (`passed`).
