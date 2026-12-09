# PLAN AND RESULT — `VIS-005` (`S21-02`, `3 SP`)

## 1. Goal (Цель)
Внедрить реалистичную погоду и современное освещение Unity 6 URP строго под аппаратный профиль ПК пользователя (`Intel(R) UHD Graphics 0x4628`, DX11.1, ~3.95 ГБ shared VRAM, `PROCESS-091` без GPU-вокселизации APV): расширенная решётка `LightProbeGroup`, 4 `ReflectionProbes` с блендингом, однопроходный аналитический высотно-градиентный туман + процедурный скайбокс, `SRP Batcher`-совместимый погодный шейдер горизонталей (`_DorogomilovoWinterWeight`, `_DorogomilovoWetness`), 2×2 атлас мягких снежинок + 14-м купол + `SpringDrizzle` и `FPS Quality Governor`.

## 2. Action Plan (План действий)
1. Создать `Assets/Game/Art/Seasons/Shaders/DorogomilovoAtmosphericFog.hlsl`, `DorogomilovoAtmosphericOvercastSky.shader` и `DorogomilovoDistrictWeatherLit.shader` (`#pragma target 3.0`, 100% `SRP Batcher`, все глобалы вне `UnityPerMaterial`); подключить высотную дымку в `DorogomilovoMoscowRiverWater.shader` и `DorogomilovoWindowNightEmission.shader`.
2. Сгенерировать 2×2 атлас мягких снежинок `Assets/Game/Art/Seasons/Textures/Winter_Snowflake_Atlas2x2.png` (`256×256` RGBA).
3. В `Assets/Game/Editor/UnifiedDistrictV41Build.cs` и `Assets/Game/Settings/DistrictURP.asset` / `ReconstructionReviewURP.asset`: расширить `LightProbeGroup` до `>= 80` проб, добавить 4-ю `ReflectionProbe — Courtyard North / 2A`, включить `m_ReflectionProbeBlending: 1`, назначить `DistrictWeatherLit` строго по whitelist горизонталей (сохранив `SEASON_WALL_GUARD`), обновить `WinterSnowfall` (14-м купол с 2×2 атласом) и добавить `SpringDrizzle`, добавить билд-ассерт `VIS005_SHADER_COMPILE_PASS`.
4. Создать `Assets/Game/Runtime/DorogomilovoQualityGovernor.cs` (`renderScale 0.85..1.0`, гистерезис FPS, масштаб частиц, без мутации `.asset` на диске) и синхронизировать глобалы погоды/тумана/проб в `SeasonController.cs` и `SeasonNightGlowController.cs`.

## 3. Expected Result (DoD)
- `VIS005_SHADER_COMPILE_PASS` (`0` розовых материалов, `0` ошибок шейдеров), `SEASON_WALL_GUARD_PASS unsafe_count=0`, `light_probes >= 80`, `reflection_probes == 4`, живой DX11 `SMOKE_QA_PASS` с подтверждением `fpsGovernorPresent=true` и `renderScale in [0.85, 1.0]`.

## 4. RACI & Роли
- **Responsible:** Weather & Lighting Architect
- **Accountable:** Scrum Master
- **Consulted:** PBR21 Weather & Lighting Architect (`2ad1fcee`), Senior Code Reviewer
- **Informed:** Product Owner / Пользователь


## 5. Actual Result (Фактический результат — 09.12.2026)
- Реализовано строго под `Intel UHD Graphics 0x4628` (`PROCESS-091`): `LightProbeGroup` `88` проб, 4 `ReflectionProbes` с `m_ReflectionProbeBlending: 1`, `DorogomilovoAtmosphericFog.hlsl`, `Dorogomilovo/AtmosphericOvercastSky.shader`, `Dorogomilovo/DistrictWeatherLit.shader` (`18` горизонтальных материалов, `SEASON_WALL_GUARD_PASS unsafe_count=0`), 2×2 атлас снежинок + 14-м купол + `SpringDrizzle`, `DorogomilovoQualityGovernor.cs` (`renderScale=0.92` в живом DX11 Smoke QA), `VIS005_SHADER_COMPILE_PASS shaders=5`. Статус: `needs_review`.
