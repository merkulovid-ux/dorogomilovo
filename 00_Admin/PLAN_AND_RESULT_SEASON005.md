# PLAN_AND_RESULT_SEASON005 — Вечерний URP-шейдер выборочной эмиссии окон и подсветки (`F10`)

- **Task ID:** `S15-13` (`SEASON-005`, `2 SP`)
- **Дата:** `08.12.2026`
- **Статус:** `needs_review`
- **Источники истины:** `UserVideo20261204/202434/F0011`, `182941/F0002, F0009, F0010, F0011`, `202922/F0001–F0005`, `ADR-0002`, `BACKLOG.md` (`SEASON-005-R01..Q01`).

## Goal
Реализовать компактный URP-шейдер выборочной вечерней эмиссии окон дома №4 (`~28%` тёплых `2800K` + `~7%` холодных `5000K` по детерминированному мировому cell-хэшу `floor(worldPos / cell)` без дробления мешей и без поломки `Static Batching`), подключить вечернюю эмиссию вывески `H4010E :: Frieze Interier Salon`, витрин `H4010E :: Storefront Glass`, вывески `Baxter`, синих лайтбоксов, контура кровли `H4010E :: Roofline LED`, кодового замка `YARD031 :: Wicket Backlit Keypad`, парковых фонарей/LED площади Европы (`ENV003H`), а также контроллер `SeasonNightGlowController` (`F10` `Day ↔ Evening` + CLI `-time=evening` + переключение `ReflectionProbe` cubemaps и `DynamicGI.UpdateEnvironment()`, полностью совместимый с будущим `SEASON-002`/`SEASON-004`).

## Action Plan
1. Создать URP-совместимый шейдер `Assets/Game/Art/Seasons/Shaders/DorogomilovoWindowNightEmission.shader` (HLSL, `UniversalPipeline`, `UniversalForward`, SRP Batcher compatible):
   - сохраняет дневной отражающий вид окна (albedo, specular/fresnel sky reflection);
   - добавляет детерминированный мировой cell-хэш `floor(positionWS / _WindowCellSize.xyz)`: `~28%` ячеек дают мягкий тёплый свет `2800K` `(1.0, 0.78, 0.48)`, `~7%` ячеек — холодный `5000K` `(0.82, 0.90, 1.0)`, управляемый глобальным/материальным параметром `_NightEmissionWeight` (`0..1`).
2. Создать `Assets/Game/Runtime/SeasonNightGlowController.cs`:
   - публичный API `SetEveningMode(bool evening)` и горячая клавиша `F10` (плюс поддержка CLI-флага `-time=evening`);
   - управляет `Shader.SetGlobalFloat("_DorogomilovoNightWeight", w)` (ноль порчи `.mat` на диске!) и runtime-эмиссией для витрин, фриза `ИНТЕРЬЕРНЫЙ САЛОН`, `Baxter`, лайтбоксов, контура кровли, кодового замка, шаровых фонарей, зелёных LED моста и новогодней ёлки;
   - переключает `Day` / `Evening` `ReflectionProbe` (2 парных зонда во дворе и на набережной) и вызывает `DynamicGI.UpdateEnvironment()`.
3. Подключить в `Assets/Game/Editor/UnifiedDistrictV41Build.cs`:
   - назначение шейдера `Dorogomilovo/WindowNightEmission` на оконные материалы (`Glass`, `Glass pale`, `Glass dark`, `Curtain`) без нарушения `Static Batching`;
   - создание `SeasonNightGlowController` и 2 `ReflectionProbe` (двор + набережная) в сцене;
   - съёмку контрольного вечернего рендера `unity-season005-evening-preview.png` (включив `SetEveningMode(true)` на время одного кадра, а затем вернув `false` перед сохранением дневной сцены и сборкой `Berezhki.exe`).

## Expected Result (DoD)
- `UNITY_EXIT_CODE=0`, ноль ошибок компиляции шейдера и C#, `Static Batching` и `SEASON_GUARD_AUDIT_PASS` сохранены.
- На свежем рендере `unity-season005-evening-preview.png` на доме №4 горят `~30%` разнотонных окон, светятся «ИНТЕРЬЕРНЫЙ САЛОН», витрины, лайтбокс, контур кровли и фонари; при `F10` в `Berezhki.exe` режим переключается мгновенно.
- Статус после QA: `needs_review`.

## RACI
- **Responsible:** URP LookDev TechArtist (`HLSL` + `C#`)
- **Accountable:** Scrum Master (`Antigravity`)
- **Informed:** Product Owner (Пользователь)

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** Реализованы `DorogomilovoWindowNightEmission.shader` (SRP Batcher + `Static Batching`, мировой cell-хэш `~28%` `2800K` + `~7%` `5000K`) и `SeasonNightGlowController.cs` (`F10` / `-time=evening`, нормализация имён `.mat`, `_EmissionMap` для вывесок, 2 `ReflectionProbes` + `DynamicGI.UpdateEnvironment()`, чистый `OnDestroy()`). На `unity-season005-evening-preview.png` подтверждено выборочное вечернее свечение окон и витрины/вывески; URP Bloom Volume вынесен как усиление в `SEASON-004`.
- **Финальная сборка:** `SEASON005_NIGHT_CONTROLLER_CONFIGURED shader=Dorogomilovo/WindowNightEmission`, `UNITY_EXIT_CODE=0`, Senior Code Review APPROVED.
