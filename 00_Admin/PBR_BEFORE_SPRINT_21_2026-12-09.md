# Межспринтовый PBR перед Sprint 21 (4-агентный рой со скиллами) · 09.12.2026

## 1. Состав роя PBR-21 и загруженные скиллы
1. **`PBR21 Weather & Lighting Architect` (`2ad1fcee`, `VIS-005`):** `game-unity-export`, `dorogomilovo-reconstruction`.
2. **`PBR21 Noskov LookDev & 35MM Colorist` (`83747fe0`, `VIS-007`):** `game-unity-export`, `game-reference-cameras`.
3. **`PBR21 Micro-Motion & Spatial Audio Designer` (`f9488806`, `VIS-008`):** `game-environment-art`, `game-unity-export`.
4. **`PBR21 QA & Sprint 20 Polish Auditor` (`a7e90980`, `QA-006`):** `game-reference-cameras`, `dorogomilovo-reconstruction`.

## 2. Критические находки до начала кодирования
1. **Профиль GPU пользователя (`PROCESS-091`):** `Intel(R) UHD Graphics (0x4628)` (DX11.1, ~3.95 ГБ shared VRAM) не поддерживает `conservative rasterization` → GPU-вокселизация APV (`Hidden/ProbeVolume/VoxelizeScene`) запрещена. В `VIS-005` используем расширенную решётку `LightProbeGroup` (`~95` проб) + 4 `ReflectionProbes` с `m_ReflectionProbeBlending: 1` + однопроходный аналитический высотно-градиентный туман + `Dorogomilovo/AtmosphericOvercastSky.shader` (работает и днём, и вечером, убирая `skybox = null`) + `Dorogomilovo/DistrictWeatherLit.shader` (строго по whitelist горизонталей без нарушения `SEASON_WALL_GUARD`) + 2×2 атлас мягких снежинок и 14-м купол + `SpringDrizzle` + `DorogomilovoQualityGovernor.cs` (`renderScale 0.85..1.0`).
2. **Скрытый баг Post-Processing (`VIS-007`):** `Assets/Game/Art/Seasons/DistrictPostProcessProfile.asset` на диске содержал `components: [{fileID: 0}, {fileID: 0}]`, так как `UnifiedDistrictV41Build.cs` не вызывал `AssetDatabase.AddObjectToAsset(comp, volProfile)`! В результате при загрузке `Berezhki.exe` и `CapturePbr20WinterViewsOnly` весь Post-Processing терялся. Чиним сериализацию, включаем HDR LUT (`m_ColorGradingMode: 1`, `m_SupportsHDR: 1` R11G11B10 = 0 доп. памяти) и добавляем 5 валидных sub-assets *«35MM Look»* (`Tonemapping ACES`, `ColorAdjustments`, `Vignette`, `FilmGrain`, `Bloom`) + 6 нетеневых тёплых подъездных ламп (`2500K`) и `Fake Snow Bounce` light pools.
3. **Живая микродинамика и камерный звук (`VIS-008`):** `Dorogomilovo/WindFoliage.shader` (`SRP Batcher`, 0 CPU, ветви деревьев/кустов + катенарные провода у `4с2`/опор), низовая поземка `WinterGroundSpindrift` (`0.05..0.55 м`, `maxParticles=60`), мягкий пар из труб `4с2` (`Boiler4s2Steam`, `maxParticles=32`), 4 переиспользуемых 3D-аудиослоя в `DistrictAudioController.cs` (гул `4с2`, ветер в кронах, скрип металла/калитки, далёкий поезд Киевского вокзала — `0%` сырого белого шума, `peak <= 0.28`, уважают `M`).
4. **4 минорных полировки Sprint 20 Review (`QA-006`):** 1-кадровый прогрев RenderTexture перед `unity-pbr20-01` + 2 новых вечерних зимних GPU-кадра (`unity-pbr20-13`, `unity-pbr20-14` → 14 кадров), удаление сиротского `poly[270]` у лавки E4 + ремонт электрощитка и конька снега `4с2` в Blender, приглушение зимней хвои туи в `SeasonController.cs`, отступ HUD-тоста `82f → 96f` в `ReconstructionWalk.cs`, новые ассерты `VIS-005/007/008` в `run_berezhki_smoke_qa.py`.

## 3. Рекомендованный состав Sprint 21 (`8 SP`, консервативная медиана `8.00 SP/цикл`)
| Sprint ID | Backlog ID | SP | Фокус |
|---|---|---:|---|
| S21-01 | `QA-006` | 1 | 4 минорные полировки Sprint 20 + прогрев RT + 2 вечерние QA-камеры + ассерты `VIS-005/007/008` |
| S21-02 | `VIS-005` | 3 | Реалистичная погода и освещение Unity 6 URP под `Intel UHD Graphics 0x4628` + `FPS Quality Governor` |
| S21-03 | `VIS-007` | 2 | Приёмы Носкова: 3-плановая воздушная перспектива, 6500K vs 2500K, фикс Volume и *«35MM Look»* |
| S21-04 | `VIS-008` | 2 | Приёмы Носкова: вершинное покачивание ветвей/проводов, поземка, пар `4с2` и 4-слойный 3D-звук |
