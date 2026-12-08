# PLAN_AND_RESULT_YARD030 — Архитектурная доводка котельной `4с2` + подкупольный барабан Radisson

- **Task ID:** `S17-01` (`YARD-030`, `2 SP`)
- **Дата:** `08.12.2026`
- **Статус:** `needs_review`
- **Источники истины:** `UserVideo20261204/094208/F0001–F0004`, `202434/F0007–F0009, F0014`, `00_Admin/PBR_SWARM_BEFORE_SPRINT_17_2026-12-08.md`, `Tools/courtyard_frame.py`.

## Goal
Перевести котельную `4с2` из состояния Sprint 7/12 в достоверный облик по дневным 4K-видео: светлая тёплая охра стен, цоколь `0.60 м` вровень с окном, матовые белые стеклоблоки с вентпросветом + белая решётка `9×5`, двускатный козырёк входа `PH-006` + табличка, крупный серый электрошкаф у СВ-угла + распредкоробка, замена старых икосфер на многоствольное деревце (`STATIC` ствол + `Season_Summer_Foliage` крона) + низкий бетонный приямок, кровельные венттрубы/дефлекторы выше снежной шапки `Z=3.61 м`, а также добавить опорный барабан-подкупольник под золотой купол Radisson (`S=137.0, D=28.0, Z=[7.0, 21.65]`, `≤ 5 000` треуг., `UV0` 100%).

## Action Plan
1. Создать бэкап `Evidence/Sprint17/before/DorogomilovoUnified_pre_sprint17.blend`.
2. Написать и запустить `Tools/build_sprint17_yard030_4s2_blender.py` (перекалибровка стен и цоколя `4с2`, стеклоблоки + решётка `9×5`, двускатный козырёк, электрошкаф, архивация старых икосфер у `4с2`, многоствольное деревце, приямок, дефлекторы кровли + снежная накладка на двускатный козырёк в `Season_Winter_Snow`, плюс барабан-подкупольник Radisson).
3. Проверить экспорт (`COURTYARD_PROPORTIONS_AUDIT_PASS 14/14`, `SEASON_GUARD_AUDIT_PASS`) и визуально сравнить `unity-yard010b-4s2.png` и `unity-s16-winter-day-a07.png`.

## Expected Result (DoD)
- `≤ 5 000` треуг., `UV0` 100%, ноль перекрытий с `Season_Winter_Snow`, `WALKABILITY 100%`, купол Radisson опирается на барабан.
- Статус после QA: `needs_review`.

## RACI
- **Responsible:** Structural Builder & 3D Artist (`Blender 5.2`)
- **Accountable:** Scrum Master (`Antigravity`)
- **Informed:** Product Owner (Пользователь)

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** `YARD030_COMPLETE total_tris=1108` (`main=936, leaves=160, snow=12`), `UV0` 100%; на `unity-s17-4s2-winter.png`, `unity-s17-4s2-summer.png` и `unity-s16-winter-day-a07.png` подтверждены светлая охра, цоколь `0.60 м`, матовые белые стеклоблоки + решётка `9x5`, двускатный козырёк со снегом, серый электрошкаф, многоствольное деревце, приямок, 3 дефлектора выше `Z=3.61 м` и остеклённый подкупольный барабан Radisson.
