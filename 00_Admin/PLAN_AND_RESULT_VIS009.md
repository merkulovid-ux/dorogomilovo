# PLAN AND RESULT — `VIS-009` (`S22-01`, `2 SP`)

## 1. Goal (Цель)
Закрыть все 7 конкретных инженерно-художественных замечаний 4-ролевого ревью-роя Sprint 21: вернуть 100% SRP Batcher в `DistrictWeatherLit`, убрать `crushed blacks` на вечернем асфальте (`LiftGammaGain` + `_AlbedoFloor`), включить 35MM Bloom и тёплые `2500K` фонари на пл. Европы, добавить `ShadowCaster` в `WindFoliage`, довести пар `4с2`/поземку (`colorOverLifetime` + точный дефлектор), очистить 3D-аудио в `OnDestroy()` и синхронизировать `QualityGovernor` + `smoothedFps` в `smoke-result.json`.

## 2. Action Plan (План действий)
1. `DorogomilovoDistrictWeatherLit.shader`: общий `HLSLINCLUDE` с `UnityPerMaterial` (удалить `LitInput.hlsl` из `ShadowCaster`/`DepthOnly`), 2-я октава шума снега/луж, `_AlbedoFloor = 0.055` для асфальта.
2. `DorogomilovoWindFoliage.shader`: общий `HLSLINCLUDE` + `ShadowCaster` pass с `ApplyWindOffsetWS` (убрать дубль в `VertDepth`).
3. `UnifiedDistrictV41Build.cs` + `SeasonController.cs` + `SeasonNightGlowController.cs`: 6-й sub-asset `LiftGammaGain`, 35MM Bloom (`highQualityFiltering=1`, `threshold=0.95`, `intensity=0.28`), удалить дублирующую запись `bloom` из `SeasonNightGlowController.cs`, добавить 3 тёплых `2500K` `PointLight` на фонари пл. Европы (`unity-pbr20-14`), `colorOverLifetime` fade-in/out для `Boiler4s2Steam`/`WinterGroundSpindrift`, привязка `Boiler4s2Steam` к северному дефлектору `Map(-36.21, 17.93, 4.85)`.
4. `DistrictAudioController.cs`: очистка 4 пространственных `GameObject` в `OnDestroy()` + летний коэффициент `0.35x` для `boilerHumSource`.
5. `DorogomilovoQualityGovernor.cs` + `ReconstructionWalk.cs` + `run_berezhki_smoke_qa.py` + `test_run_berezhki_smoke_qa.py`: синхронизация стартового `currentTier`, поля `smoothedFps`, `qualityTier`, `hasLiftGammaGain`, `wallWeatheringActive` и детектор `crushed_black_ratio`.

## 3. Expected Result (DoD)
- `VIS007_POSTPROCESS_PASS components=6`, 100% SRP Batcher в обоих шейдерах, чистый вечерний асфальт и тёплые фонари пл. Европы на `unity-pbr20-14` и `05-f1-winter-evening.png`, `SMOKE_QA_PASS` с `smoothedFps > 0` и `crushed_black_ratio < 0.25`.

## 4. RACI & Роли
- **Responsible:** Shader & LookDev Engineer
- **Accountable:** Scrum Master
- **Consulted:** PBR22 Shader & LookDev Engineer (`0b955240`), QA Strategist (`80d72ba8`)
- **Informed:** Product Owner / Пользователь


## 5. Actual Result (Фактический результат — 09.12.2026)
- Унифицирован `UnityPerMaterial` CBUFFER в `HLSLINCLUDE` у `DistrictWeatherLit` и `WindFoliage` (+ `ShadowCaster` pass), добавлен 6-й sub-asset `LiftGammaGain` (`VIS007_POSTPROCESS_PASS components=6`) + 35MM Bloom + 3 тёплых `2500K` фонаря пл. Европы, `colorOverLifetime` fade-in/out и привязка `Boiler4s2Steam` к северному дефлектору `4с2`, очистка 4 3D-аудиообъектов в `OnDestroy()`, стартовый `currentTier` и телеметрия `smoothedFps` в `smoke-result.json`. Исправлен сброс `mat.shader` внутри `ApplyConstant()`. Статус: `needs_review`.
