# Межспринтовый PBR перед Sprint 22 (4-агентный рой со скиллами) · 09.12.2026

## 1. Состав роя PBR-22 и загруженные скиллы
1. **`PBR22 Shader & LookDev Engineer` (`0b955240`, `VIS-009`):** `game-unity-export`, `game-reference-cameras`.
2. **`PBR22 Noskov Weathering & Micro-Details Artist` (`6830c685`, `VIS-006`):** `game-environment-art`, `dorogomilovo-reconstruction`.
3. **`PBR22 River Facade Architect` (`f5d88f7c`, `H4-010C`):** `game-archviz`, `game-reference-cameras`.
4. **`PBR22 QA & Performance Strategist` (`80d72ba8`):** `dorogomilovo-reconstruction`, `persona-acceptance-review`.

## 2. Ключевые находки до начала реализации
1. **`VIS-009` (`2 SP` — закрытие 7 замечаний ревью-роя Sprint 21):**
   - `DorogomilovoDistrictWeatherLit.shader`: перенос `UnityPerMaterial` в общий `HLSLINCLUDE`, удаление `LitInput.hlsl` из `ShadowCaster`/`DepthOnly` (100% SRP Batcher), 2-я октава шума снега/луж, `_AlbedoFloor = 0.055` для асфальта.
   - `DistrictPostProcessProfile.asset`: 6-й sub-asset `LiftGammaGain` против `crushed blacks`, 35MM Bloom (`highQualityFiltering=1`, `threshold=0.95`, `intensity=0.28`), удаление дублирующей перезаписи `bloom` из `SeasonNightGlowController.cs`, 3 тёплых `2500K` `PointLight` на фонарях пл. Европы (`unity-pbr20-14`).
   - `DorogomilovoWindFoliage.shader`: общий `HLSLINCLUDE` + `ShadowCaster` pass с `ApplyWindOffsetWS`.
   - VFX & Audio: `colorOverLifetime` fade-in/out для `Boiler4s2Steam` и `WinterGroundSpindrift`, привязка `Boiler4s2Steam` точно к северному дефлектору `4с2` `Map(-36.21, 17.93, 4.85)`, очистка 4 пространственных `GameObject` в `DistrictAudioController.OnDestroy()`, приглушение гула `4с2` летом (`0.35x`).
   - `DorogomilovoQualityGovernor.cs`: синхронизация стартового `currentTier` с `initialRenderScale`, вывод `smoothedFps` и `qualityTier` в `smoke-result.json`.
2. **`VIS-006` (`3 SP` — Приёмы Сергея Носкова #1 и #7 + точная локализация остатков `QA-006`):**
   - Новый облегчённый 100% SRP Batcher шейдер **`Dorogomilovo/WallWeatheringLit.shader`** (`VIS005_SHADER_COMPILE_PASS shaders=6`, `~0.15 мс`, 0 новых текстур): зимняя слякоть в поясе `0.0–0.45 м` (только на вертикалях), Macro Dirt, вертикальные потёки, `SEASON_WALL_GUARD_PASS unsafe_count=0` гарантирован.
   - Физический контраст `Smoothness`: матовый кирпич/цоколь `0.15` vs мокрый зимний асфальт `0.62` vs стекло `0.88`.
   - Бытовые микродетали на уровне глаз (`0` лишних треугольников): колеи шин в `Winter_Asphalt_Slush.png`, протоптанная тропинка в `Winter_Snow_Cover.png`, вытоптанный центр в `Winter_Paving_Dusted.png`, потёртость и болты на табличках.
   - **Точные причины 2 остатков `QA-006` в `.blend`:** (а) `Season_Winter_Snow :: YARD030 :: 4s2 Gable Canopy Snow` имел вывернутые нормали (`n.z = -0.90`) из-за 2 открытых задних торцов — закрыть и перевернуть (`assert n.z > 0.5`); (б) удалить `YARD019 poly[270..273]` через канонический `courtyard_frame.world_to_sdz` и опустить копланарные стойки спинок скамеек `YARD036`/`YARD019` с `Z=0.88` до `Z=0.855`.
3. **`H4-010C` (`3 SP` — речной фасад дома №4, 2–8 этажи):**
   - `Tools/build_sprint22_h4010c_river_facade_blender.py` (`~8 850 <= 12 000` треуг.): сквозные кирпичные пилоны `1|2–3|4` в 3 группах `4/2/4/2/4` единым `Light brick`, контрастные парапеты/рамы с `Balcony Cold Glass` (без ночного свечения лоджий), замена `Corner blue parapet`, речной карниз строго над `Roofline LED` (`Z=30.28..30.44`) + продухи чердака, 7 водостоков на простенках (`0` попаданий в окна), 2F решётки/тарелка и 26 кондиционеров.
4. **QA-гейты Sprint 22:** `VIS005_SHADER_COMPILE_PASS shaders=6`, `VIS007_POSTPROCESS_PASS components=6`, 3 новых GPU-ракурса (`17` кадров в `CapturePbr20WinterViewsOnly`), детектор `crushed_black_ratio < 0.25` на `05-f1-winter-evening.png`, `smoothedFps >= 15.0` и `wallWeatheringActive=true` в `smoke-result.json`.

## 3. Рекомендованный состав Sprint 22 (`8 SP`)
| Sprint ID | Backlog ID | SP | Фокус |
|---|---|---:|---|
| S22-01 | `VIS-009` | 2 | Закрытие 7 замечаний ревью Sprint 21 (SRP Batcher CBUFFER, `LiftGammaGain`, 35MM Bloom, `2500K` пл. Европы, `WindFoliage ShadowCaster`, пар/поземка/аудио, `smoothedFps`) |
| S22-02 | `VIS-006` | 3 | Приёмы Носкова #1 и #7 (`WallWeatheringLit` слякоть цоколей/Macro Dirt, контраст Roughness, колеи/тропинки/таблички + фикс нормалей `4с2` и скамеек E4/E5) |
| S22-03 | `H4-010C` | 3 | Речной фасад дома №4 (2–8 этажи: пилоны `1\|2–3\|4`, контрастные балконы, карниз над `Roofline LED`, 7 водостоков на простенках, тарелка 2F, кондиционеры + 2 речных QA-ракурса) |
