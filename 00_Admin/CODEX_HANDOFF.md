# CODEX HANDOFF — `DorogomilovoUnity` (после закрытия Sprint 21 · 09.12.2026)

> **Назначение файла:** бесшовная передача контекста, правил, проверенного состояния репозитория и точного плана следующего шага в **Codex** (создано по директиве пользователя от `09.12.2026`).

---

## 1. Короткий статус проекта
- **Репозиторий:** `C:\Users\U_M16X2\Documents\Game\DorogomilovoUnity` (публичный GitHub: `merkulovid-ux/dorogomilovo`, Project #5 — единый источник истины по задачам).
- **Стек:** `Blender 5.2.3 LTS` → `FBX + PBR manifest v2` → `Unity 6000.0.73f1 URP` → `Builds/DistrictUnifiedV41/Berezhki.exe` (`363.4 MB`).
- **Точный путь к Unity 6 Editor:** `C:\Users\U_M16X2\AppData\Local\Packages\OpenAI.Codex_2p2nqsd0c76g0\LocalCache\Local\UnityEditors\6000.0.73f1\Editor\Unity.exe`.
- **Аппаратный профиль пользователя (`PROCESS-091`):** `Intel(R) UHD Graphics (0x4628)`, DX11.1, ~3.95 ГБ shared VRAM, ~7.71 ГБ RAM.
  - **КРИТИЧНО:** `Intel UHD 0x4628` **не поддерживает `conservative rasterization`** (`Hidden/ProbeVolume/VoxelizeScene` не работает) → **никогда не использовать GPU-вокселизацию APV!** Использовать `LightProbeGroup` (`88` проб) + `ReflectionProbes` (`4`) + лёгкие URP-шейдеры + `DorogomilovoQualityGovernor`.
  - **КРИТИЧНО:** запускать строго **ОДИН** тяжёлый процесс (Blender ИЛИ Unity ИЛИ `Berezhki.exe`) за раз; в PowerShell запускать `Unity.exe` строго через `Start-Process -FilePath $unity -ArgumentList ... -Wait -PassThru` (никогда `& $unity`, иначе PowerShell не ждёт GUI-бинарник!); захват скриншотов всегда запускать **БЕЗ `-nographics`**!
- **Текущий спринтовый статус:**
  - **Sprint 20 (`8 / 8 SP`, коммит `186a5a4`):** закрыт, `carryover = 0`. Полностью устранены все 12 визуальных/сезонных/звуковых дефектов отклонённой пользователем сборки (`BUG-001..BUG-004`).
  - **Sprint 21 (`8 / 8 SP`, закрыт `09.12.2026`):** `QA-006` (`1`), `VIS-005` (`3`), `VIS-007` (`2`), `VIS-008` (`2`) реализованы и верифицированы (`17-й` спринт подряд `0` carryover, rolling velocity `8.00 SP/цикл`).
  - **Статусы приёмки Sprint 20–21:** `technical_verification: PASS`, `ai_review: PASS_WITH_REMARKS`, **`human_acceptance: pending`**, `release_decision: hold_for_human_acceptance`.
  - **Активная задача:** `none` (`WIP = 0`), `Next Scrum event: Sprint 22 Planning` (предварительно провести 4-агентный межспринтовый PBR-22 со скиллами!).

---

## 2. Что уже сделано и работает в `Berezhki.exe` (Sprint 20 + Sprint 21)
1. **Сезоны, снег и аудио (`BUG-001`, `VIS-005`, `VIS-008`):**
   - `SeasonController.cs`: убран жадный `"Sand"`, `SEASON_WALL_GUARD_PASS unsafe_count=0`, приглушена зимняя хвоя туи, синхронизированы глобалы `_DorogomilovoWinterWeight`, `_DorogomilovoWetness`, `_DorogomilovoWindStrength`, `_DorogomilovoFogHorizonColor`, `_DorogomilovoFogRiverColor`, `_DorogomilovoFogParams`.
   - `DistrictAudioController.cs`: 6 органических 2-слойных вариаций шагов по снегу (`44100 Hz`, `0%` сырого белого шума, `maxSnowPeak=0.33`, `footstepGainScale=0.22`) + 4 постоянных 3D-аудиослоя (`maxSpatialAudioPeak=0.25`: гул `4с2`, ветер в кронах, скрип металла/калитки, далёкий поезд Киевского вокзала).
   - 5 кастомных URP-шейдеров (`VIS005_SHADER_COMPILE_PASS shaders=5`): `Dorogomilovo/AtmosphericOvercastSky`, `Dorogomilovo/DistrictWeatherLit`, `Dorogomilovo/WindFoliage`, `Dorogomilovo/MoscowRiverWater`, `Dorogomilovo/WindowNightEmission` + `DorogomilovoAtmosphericFog.hlsl`.
   - `DorogomilovoQualityGovernor.cs` (`renderScale 0.85..1.0` — на живом DX11 реально перевёл в `0.92` для плавного FPS).
   - 2×2 атлас мягких снежинок (`Winter_Snowflake_Atlas2x2.png`), 14-м купол, низовая поземка `WinterGroundSpindrift`, весенняя морось `SpringDrizzle`, пар `Boiler4s2Steam`, 4 катенарных провода `CourtyardCatenaryWires`.
2. **Приёмы Сергея Носкова и Post-Processing (`VIS-007`):**
   - Починена сериализация `Assets/Game/Art/Seasons/DistrictPostProcessProfile.asset` (`AddObjectToAsset`, `VIS007_POSTPROCESS_PASS components=5`: `Tonemapping ACES`, `ColorAdjustments`, `Vignette`, `FilmGrain Thin1`, `Bloom` + `m_ColorGradingMode: 1` HDR LUT).
   - Сшивка `fogColor ↔ скайбокс` днём и вечером (убран `RenderSettings.skybox = null` вечером!), 6 нетеневых подъездных ламп `2500K` + `Fake Snow Bounce` light pools.
3. **Автоматический QA (`QA-006`, `PROCESS-089`):**
   - 14 зимних GPU-кадров в `CapturePbr20WinterViewsOnly()` (`12` дневных + `2` вечерних `unity-pbr20-13/14`, с 1-кадровым прогревом RenderTexture перед `01`).
   - Живой DX11 `Tools/run_berezhki_smoke_qa.py --timeout 120` → **`SMOKE_QA_PASS`** (`dur=36.22s`, `shots=6/6`, `gates=3/3`, `winter_vs_summer=19.725`, `winter_vs_evening=44.324`, `0` ошибок `player.log`, проверены все поля `atmosphere`). Unit-тесты: `4/4 OK`.

---

## 3. Обязательные правила и директивы пользователя
1. **Язык:** строго русский в чате и документации.
2. **Всегда использовать скиллы проекта:** `C:\Users\U_M16X2\.gemini\config\plugins\dorogomilovo-project\skills\...\SKILL.md` (`grill-me`, `grilling`, `dorogomilovo-reconstruction`, `game-archviz`, `game-environment-art`, `game-reference-cameras`, `game-unity-export`, `persona-acceptance-review`).
3. **Обязательный рой агентов (со скиллами):** на каждом межспринтовом **PBR** И на каждом **Sprint Review** (4 роли команды, `PROCESS-090`).
4. **Обязательный визуальный осмотр:** проверять глазами свежие скриншоты из **Blender и зимнего GPU Unity** (`14` кадров, `PROCESS-089`) до закрытия любого визуального спринта.
5. **Прозрачность Scrum-событий прямо в чате:** итоги `PBR`, `Planning`, `Sprint Review` (4 ревьюера + 4 симулированные персоны с явной пометкой `СИМУЛЯЦИЯ`), `Retrospective` и `Forecast` всегда проговаривать в чате.
6. **Git Hygiene (`00_Admin/GIT_TRACKING_POLICY.md`):** один conventional squash-коммит на спринт; **никогда** не коммитить `.blend`, `.fbx`, `.png`, `.jpg`, `.exe`, `.dll`, `/References/`, `/Evidence/`, `/Builds/`. Синхронизировать бэклог через `node Tools/sync_github_project.mjs`.

---

## 4. Точный план следующего шага (Sprint 22, `8 SP`)
1. Провести **4-агентный межспринтовый PBR-22 со скиллами**, опираясь на:
   - **`VIS-006` (`3 SP`)** — Приёмы Сергея Носкова (ч. 1): фактура износа поверхностей, слякоть цоколей `0.25–0.45 м`, контраст Roughness и бытовые микродетали на уровне глаз `1.5–1.8 м`.
   - **Полировка 7 замечаний ревью-роя Sprint 21 (`2 SP`, завести `VIS-009` или `QA-007`):**
     1. Унифицировать `UnityPerMaterial` CBUFFER в `ShadowCaster`/`DepthOnly` у `DorogomilovoDistrictWeatherLit.shader` (убрать `LitInput.hlsl` для 100% SRP Batcher), добавить 2-ю октаву шума и поднять альбедо-пол асфальта.
     2. Убрать `crushed blacks` на вечернем асфальте (`LiftGammaGain` в `DistrictPostProcessProfile.asset` + вечерний небесный fill), включить 35MM Bloom `highQualityFiltering=1`, перевести фонари пл. Европы (`unity-pbr20-14`) в тёплый `2500K`.
     3. Добавить `ShadowCaster` pass в `DorogomilovoWindFoliage.shader` с общим `ApplyWindOffsetWS`.
     4. Добавить `colorOverLifetime` fade-in/out для пара `4с2` и поземки, привязать пар `4с2` точно к дефлектору крыши, очищать 4 пространственных `GameObject` в `DistrictAudioController.OnDestroy()`.
     5. Синхронизировать стартовый `currentTier` в `DorogomilovoQualityGovernor.cs` и вывести `SmoothedFps` в `smoke-result.json`.
     6. Удалить повторяющийся микро-осколок в меше скамеек E4/E5 и поправить серый клин над коньком снега `4с2` в `DorogomilovoUnified.blend`.
   - **Архитектурный блок (`3 SP`):** **`H4-010C` (`3 SP`, речной фасад дома №4)** ИЛИ **`ENV-003D` (`3 SP`, мост Богдана Хмельницкого + реальный Radisson)** — выбрать на PBR-22.
2. Запустить Sprint 22 по полному циклу: `Planning (PLAN_AND_RESULT_*.md) → Blender + Unity Build (Start-Process -Wait) → 14 GPU Winter QA + Live DX11 Smoke QA → 4-Role Review Swarm + 4 Personas in Chat → Retro → Forecast → GitHub Sync → Squash Commit → обновить CODEX_HANDOFF.md`.
