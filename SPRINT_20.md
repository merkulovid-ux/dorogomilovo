# Sprint 20 — P0 Тотальное исправление всех 12 ракурсов живой сборки `Berezhki.exe`, переработка звука шагов и 12-камерный зимний QA-гейт (`8 SP`)

Статус: Закрыт (`09.12.2026`, `8 / 8 SP` реализовано, `carryover = 0 SP`, `WIP = 0`; `technical_verification: PASS`, `ai_review: PASS_WITH_REMARKS`, `human_acceptance: pending`).

## Зачем — Sprint Goal
**Полностью устранить все визуальные, геометрические, сезонные и звуковые дефекты живой сборки `Berezhki.exe`, выявленные пользователем на 12 скриншотах (`human_acceptance: rejected`, `09.12.2026`): исправить ложное заснеживание кирпича `2А`/цоколя дома №4 и квадратные снежинки, заменить противный шумный звук шагов по снегу на мягкий 6-вариационный тактильный шаг без белого шума, вычистить из `DorogomilovoUnified.blend` все парящие снежные плиты, кривой снег северного спуска, висящие в небе конструкции Radisson и примитивные деревья-«V-рогатки», архитектурно выровнять котельную `4с2`, южную калитку, арочный велонавес `A06`, водостоки и бесшовный кирпич дома №4 с живыми окнами 1-го этажа, и подтвердить результат визуальной проверкой всех 12 парных зимних скриншотов из Blender и Unity + живым DX11 Smoke QA.**

## Таймбокс, capacity и управление рисками
- **Период:** `09.12.2026 – 23.12.2026` (`Europe/Moscow`).
- **Capacity:** **`8 SP`** (устойчивая медиана `8.00 SP/цикл`, 4 атомарные P0 багфикс-карточки по `2 SP`, stretch `0`).
- **Дисциплина:** строго Blender-first (`PROCESS-077`), `WIP ≤ 1`, единый экспорт FBX + единая сборка Unity 6 URP (`Intel UHD Graphics / ~8 ГБ RAM`), обязательный личный визуальный осмотр **всех 12 ракурсов из Blender (`pbr20_01..12` с `Season_Winter_Snow`) и всех 12 зимних ракурсов из Unity (`unity-pbr20-01..12.png` после `ApplySeason(Winter)`)**, `SEASON_WALL_GUARD`, авто-ассерт `0` пересечений водостоков с окнами, живой DX11 `SMOKE_QA_PASS` и **роевой Sprint 20 Review по ролям команды**.

## Что — Sprint Backlog (`4` карточки, `8 SP`)

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S20-01 | BUG-001 | 2 | Фикс 9 ложных снегопокрытий в `SeasonController.cs` (`2A Sand Brick`, цоколь дома №4, фонари, дефлекторы `4с2`) + `SEASON_WALL_GUARD`, мягкая круглая alpha-текстура `WinterSnowfall` (`Transparent`) и полный редизайн звука шагов в `DistrictAudioController.cs` (6 вариаций без белого шума, в 4× тише, чистый 9-с эмбиент) (`PLAN_AND_RESULT_BUG001.md`) | needs_review |
| S20-02 | BUG-002 | 2 | Зачистка гигантской снежной плиты гаражей, белого куба Cat House и шапки будки в `Season_Winter_Snow`, удаление сиротского полигона `poly[0]` в `House4 facade — Roof` (северный спуск), посадка барабана/купола/карниза Radisson на реальные OSM-корпуса (`0` объектов в небе) и ремонт двухопорного портала/изгороди пл. Европы (`PLAN_AND_RESULT_BUG002.md`) | needs_review |
| S20-03 | BUG-003 | 2 | Замена всех примитивных V-рогаток/палок (`YARD037`, `YARD033` с переносом с плитки на газон, `YARD030`, `YARD036`) на ветвистые Sapling-деревья `House4 Maple` + удаление конуса `ENV003G`, выравнивание `4с2` (1 козырёк, раскосы в стену, единый цоколь по повёрнутой стене без щели), перенос таблички (без `XX/XXX`) и замка южной калитки на неподвижный столб и открытый арочный велонавес `A06` (`PLAN_AND_RESULT_BUG003.md`) | needs_review |
| S20-04 | BUG-004 | 2 | Перестановка всех 7 водостоков `H4010D` на сплошные кирпичные простенки дома №4 с авто-ассертом `0` пересечений с окнами, бесшовный `Light brick` на `Бережковская набережная 4` + `V41`, фикс чёрных окон 1F (`.gamma` + `Roughness` + шейдерный рефлекс) и 12 синхронных зимних QA-камер `pbr20_01..12` в Blender и Unity (`PLAN_AND_RESULT_BUG004.md`) | needs_review |

## Definition of Done
- Бэкап `Evidence/Sprint20/before/DorogomilovoUnified_pre_sprint20.blend` до правок, `dimension_library.py PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS` (вкл. `0` пересечений водостоков с окнами и единый `Light brick`), `SEASON_WALL_GUARD PASS`, `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS checked=24 blocked=0`, личный визуальный осмотр **12 скриншотов из Blender** и **12 зимних скриншотов из Unity** + живой DX11 **`SMOKE_QA_PASS`**, Senior Code Review PASS, **роевой Sprint 20 Review с агентами по ролям команды** и 4 персонами.
