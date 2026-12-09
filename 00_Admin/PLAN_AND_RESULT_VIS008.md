# PLAN AND RESULT — `VIS-008` (`S21-04`, `2 SP`)

## 1. Goal (Цель)
Внедрить приёмы Сергея Носкова №4 и №6: живую микродинамику среды на GPU (`0` лишнего CPU — вершинное покачивание ветвей деревьев/кустов и провисших кабелей, низовая поземка `0.05..0.55 м`, мягкий пар из труб котельной `4с2`) и камерный пространственный 4-слойный 3D-звук «одинокой зимней прогулки» в `DistrictAudioController.cs` (`0%` сырого белого шума, `peak <= 0.30`).

## 2. Action Plan (План действий)
1. Создать `Assets/Game/Art/Seasons/Shaders/DorogomilovoWindFoliage.shader` (`SRP Batcher`, `UniversalForward` + `DepthOnly`, `_WindMode = 0` для деревьев/кустов, `_WindMode = 1` для катенарных проводов, глобал `_DorogomilovoWindStrength` вне `UnityPerMaterial`).
2. В `Assets/Game/Editor/UnifiedDistrictV41Build.cs`: безопасно назначить `WindFoliage` на материалы деревьев/кустов (с проверкой `isSupported`), построить `3–5` тонких провисших катенарных проводов у `4с2`/опор (`< 350` треуг., без коллайдеров), добавить `WinterGroundSpindrift` (`maxParticles=60`, `0.05..0.55 м`) и `Boiler4s2Steam` (`maxParticles=32` над кровлей `4с2`), связать с `SeasonController`.
3. В `Assets/Game/Runtime/DistrictAudioController.cs`: добавить 4 постоянных переиспользуемых 3D-источника (`0` GC в `Update`, уважают `M` mute, `peak <= 0.28`): гул котельной `4с2`, порывы ветра в кронах, редкий скрип металла/калитки, далёкий поезд Киевского вокзала; вывести телеметрию в `smoke-result.json`.

## 3. Expected Result (DoD)
- `SEASON_GUARD_AUDIT_PASS`, `SEASON_WALL_GUARD_PASS`, `WALKABILITY_AUDIT_PASS 24/24`, `0` розовых шейдеров, `SMOKE_QA_PASS` с подтверждением `windShaderActive=true`, `spindriftParticlePresent=true`, `steamParticleCount >= 1`, `spatialEmitterCount >= 4`, `maxSpatialAudioPeak <= 0.30`.

## 4. RACI & Роли
- **Responsible:** Environment Micro-Motion & Spatial Audio Engineer
- **Accountable:** Scrum Master
- **Consulted:** PBR21 Micro-Motion & Spatial Audio Designer (`f9488806`), Senior Code Reviewer
- **Informed:** Product Owner / Пользователь


## 5. Actual Result (Фактический результат — 09.12.2026)
- Создан `Dorogomilovo/WindFoliage.shader` (`15` материалов деревьев/кустов + `4` провисших катенарных провода `< 300` треуг. без коллайдеров), добавлены `WinterGroundSpindrift` (`maxParticles=60`) и `Boiler4s2Steam` (`maxParticles=32`), а также 4 постоянных 3D-аудиослоя в `DistrictAudioController.cs` (`0%` сырого белого шума, `spatialEmitterCount=4`, `maxSpatialAudioPeak=0.25`, `boilerHumEmitterPresent=true`). Подтверждено `SMOKE_QA_PASS`. Статус: `needs_review`.
