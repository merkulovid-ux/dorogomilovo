# PLAN_AND_RESULT_PLAY073 — 8 маршрутных телепортов `F1–F8` и чистый бесконфликтный HUD

- **Task ID:** `S17-03` (`PLAY-073`, `2 SP`)
- **Дата:** `08.12.2026`
- **Статус:** `needs_review`
- **Источники истины:** `00_Admin/PBR_SWARM_BEFORE_SPRINT_17_2026-12-08.md`, `Assets/Game/Runtime/ReconstructionWalk.cs`, `SeasonController.cs`.

## Goal
Устранить наложение HUD (`SeasonController` поверх `ReconstructionWalk`), убрать мёртвые клавиши `F3–F6` и устаревшую нижнюю строку, и реализовать 8 проверенных маршрутных телепортов `F1–F8` (с автопроверкой в `WALKABILITY_AUDIT`) + сворачиваемую шпаргалку локаций по `Tab` (без конфликтов с `F9`/`F10`/`E`/`M`).

## Action Plan
1. В `Assets/Game/Runtime/ReconstructionWalk.cs` добавить `WalkWaypoint[] waypoints` (`F1–F8`) с названиями точек, направлением взгляда и короткой всплывающей подсказкой при телепорте; убрать мёртвые `F3–F6` и legacy-строку про гаражи; развести HUD по вертикали ниже плашки `SeasonController` (`y = 50`) и добавить сворачиваемую панель маршрутов по `Tab`.
2. В `UnifiedDistrictV41Build.cs` заполнить 8 точных точек (`F1` Центр двора/V41, `F2` Южный въезд/ворота, `F3` Собачья площадка/мостик, `F4` Мурал A07 и 4с2, `F5` Спортплощадка, `F6` Северный выезд/2А, `F7` Речной фасад/ТРИО-Baxter, `F8` Набережная/площадь Европы) через `Ground(Map(...))` и автоматически прогнать ВСЕ 8 точек в `WALKABILITY_AUDIT` (`checked=23 blocked=0`).

## Expected Result (DoD)
- `WALKABILITY_AUDIT_PASS checked=23 blocked=0`, ноль наложений HUD, все 8 клавиш `F1–F8` и `Tab` работают без конфликтов с `F9`/`F10`/`E`/`M`.
- Статус после QA: `needs_review`.

## RACI
- **Responsible:** Gameplay UX Engineer (`C#`)
- **Accountable:** Scrum Master (`Antigravity`)
- **Informed:** Product Owner (Пользователь)

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** `ReconstructionWalk.cs` переведён на `WalkWaypoint[8]` (`F1–F8`), все 8 точек прошли `WALKABILITY_AUDIT_PASS checked=23 blocked=0`; HUD разведён ниже `SeasonController` (`y=48`), добавлена сворачиваемая шпаргалка `Tab` и убраны мёртвые клавиши.
