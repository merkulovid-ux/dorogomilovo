# PLAN AND RESULT — `VIS-006` (`S22-02`, `3 SP`)

## 1. Goal (Цель)
Внедрить приёмы Сергея Носкова №1 и №7 (*35MM*, *Hail to the Rainbow*): реалистичный износ поверхностей (`WallWeatheringLit` с зимней слякотью цоколей `0.0–0.45 м`, Macro Dirt и вертикальными потёками), физический контраст `Smoothness` (`0.15 / 0.62 / 0.88`), бытовые микродетали на уровне глаз (колеи шин, протоптанные тропинки, потёртость табличек), а также закрыть 2 остатка `QA-006` в Blender (вывернутые нормали конька снега `4с2` и осколки/копланарные стойки скамеек E4/E5).

## 2. Action Plan (План действий)
1. Создать `Tools/build_sprint22_qa006_vis006_blender.py`: через `courtyard_frame.world_to_sdz` удалить `YARD019 poly[270..273]`, опустить копланарные чугунные стойки спинок `YARD036`/`YARD019` с `Z=0.88` до `Z=0.855`, закрыть 2 задних торца `Season_Winter_Snow :: YARD030 :: 4s2 Gable Canopy Snow` и развернуть нормали вверх (`assert n.z > 0.5`).
2. Обновить процедурные карты в `Tools/generate_sprint16_season_textures.py` (колеи шин в `Winter_Asphalt_Slush.png`, протоптанная тропинка в `Winter_Snow_Cover.png`, вытоптанный центр в `Winter_Paving_Dusted.png`) и потёртость/заклёпки табличек в `Tools/generate_sprint14_textures.py` / `generate_sprint20_textures.py`.
3. Создать 100% SRP Batcher шейдер `Assets/Game/Art/Seasons/Shaders/DorogomilovoWallWeatheringLit.shader` и назначить на 20 стеновых/цокольных/гаражных/бордюрных материалов в `UnifiedDistrictV41Build.cs` (без регистрации в `SeasonController.materialRecords` → `SEASON_WALL_GUARD_PASS unsafe_count=0`), откалибровать `Smoothness` (`0.15` кирпич/бетон, `0.62` зимний асфальт, `0.88` стекло).

## 3. Expected Result (DoD)
- `VIS005_SHADER_COMPILE_PASS shaders=6`, `SEASON_WALL_GUARD_PASS unsafe_count=0`, чистый конёк `4с2` и чистые скамейки E4/E5 на GPU-кадрах, видимая слякоть цоколей и колеи/тропинки на `unity-pbr22-16-plinth-slush-closeup.png`, `SMOKE_QA_PASS`.

## 4. RACI & Роли
- **Responsible:** Environment Artist & LookDev Engineer
- **Accountable:** Scrum Master
- **Consulted:** PBR22 Noskov Weathering Artist (`6830c685`), QA Strategist (`80d72ba8`)
- **Informed:** Product Owner / Пользователь


## 5. Actual Result (Фактический результат — 09.12.2026)
- Создан 100% SRP Batcher шейдер `Dorogomilovo/WallWeatheringLit.shader` (`21` материал, `SEASON_WALL_GUARD_PASS unsafe_count=0`, `wallWeatheringActive=true`), откалиброван контраст `Smoothness` (`0.15 / 0.62`), обновлены `Winter_Asphalt_Slush.png` / `Winter_Snow_Cover.png` / `Winter_Paving_Dusted.png`, исправлены вывернутые нормали конька снега `4с2` (`VIS006_4S2_SNOW_NORMALS_PASS`), удалены `YARD019 poly[270..273]` и опущены стойки скамеек `YARD036`/`YARD019`. Замечания ревью (клиппинг скамейки E5, замена 3× `WNoise2D` на текстуру шума) перенесены в Sprint 23. Статус: `needs_review`.
