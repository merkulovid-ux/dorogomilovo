# PLAN_AND_RESULT_SEASON003 — 3D-слой зимнего снега `Season_Winter_Snow` в Blender

- **Task ID:** `S16-01` (`SEASON-003`, `3 SP`)
- **Дата:** `08.12.2026`
- **Статус:** `needs_review`
- **Источники истины:** `ADR-0002`, `UserVideo20261204/094208/F0004`, `093639/F0001, F0005–0006`, `184609/F0004`, `202434/F0006, F0011`, `210725/F0006`, `Tools/courtyard_frame.py`, `BACKLOG.md` (`SEASON-003-R01..E01`).

## Goal
Создать в едином `DorogomilovoUnified.blend` коллекцию `Season_Winter_Snow` (`≤ 15 000` треуг., `UV0` 100%, зазор `Z ≥ +0.02 м`, префикс мешей `Season_Winter_Snow :: `, без `MeshCollider` и `BatchingStatic`, без перекрытия траектории ворот `4.18 м` и 15 точек `WALKABILITY_AUDIT_PASS`) с узнаваемыми декабрьскими сугробами-брустверами и объёмными снежными шапками (`0.12–0.20 м`).

## Action Plan
1. Инспектировать точные `(S, D, Z)` координаты крыш гаражей, котельной `4с2`, зелёного гаража `A07`, кошачьего домика, велонавеса, беседки собачьей площадки, будки охраны, короба ворот, козырьков подъездов 1–6, скамеек и припаркованных машин в `DorogomilovoUnified.blend`.
2. Создать `Tools/build_sprint16_season003_snow_blender.py`:
   - сглаженные объёмные снежные шапки (`0.12–0.18 м`) на крышах `G-SW`, `G-N`, 3-го гаража, зелёного гаража `A07`, кошачьего домика, велонавеса `A06`, козырька 2-й секции `FACE 2`, односкатной крышки короба ворот, будки охраны, котельной `4с2`, 4-скатной пирамиды беседки собачьей площадки, козырьков подъездов 1–6, розового спуска южного торца, навеса Radisson и сидений открытых скамеек;
   - снежные шапки на крышах/капотах припаркованных во дворе авто (`CC0 :: ParkedCar Courtyard 01..03`);
   - сугробы-брустверы вдоль бордюров дворового проезда, у южного и северного въездов (вне траектории откатных ворот `4.18 м` и вне 15 точек walkability!), перед муралом `A07` и вдоль северного забора `2А`;
   - заодно (для `SEASON-004`) добавить компактные 3D-ленты вечерней архитектурной подсветки моста Б. Хмельницкого (зелёный свод + белый контур кровли), фиолетовой арки/золотого купола Radisson и циферблата Киевского вокзала в отдельной коллекции `SEASON004 :: Evening Architectural Accents` (`STATIC` меши с отдельными эмиссивными материалами, активируемыми только в `Evening`!).
3. Экспортировать через `Tools/export_unified_v41_to_unity.py`, проверив `COURTYARD_PROPORTIONS_AUDIT_PASS 14/14`, `SEASON001_SPLIT_PASS winter_snow_nodes >= 2`, `EXPORT_UV_AUDIT yard_missing_uv=[]`.

## Expected Result (DoD)
- `≤ 15 000` треуг., `UV0` 100%, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS 15/15`.
- В `Winter` читаются шапки и брустверы; в `Summer` коллекция полностью исчезает.
- Статус после QA: `needs_review`.

## RACI
- **Responsible:** 3D Environment Artist (`Blender 5.2`)
- **Accountable:** Scrum Master (`Antigravity`)
- **Informed:** Product Owner (Пользователь)

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** `SEASON003_COMPLETE tris=872` (`caps=336, drifts=536`), `SEASON004_ACCENTS_COMPLETE tris=344`, `winter_snow_nodes=3`, `SEASON_GUARD_AUDIT_PASS seasonal_nodes=124 batched=0 colliders=0`, `WALKABILITY 15/15`; проверено глазами на 4 зимних рендерах (`courtyard`, `a07`, `dogpark`, `river`) и на летнем (`summer-day-courtyard` — снег полностью скрыт).
