# CODEX HANDOFF — `DorogomilovoUnity` (после закрытия Sprint 22 · 09.12.2026)

> **Назначение файла:** бесшовная передача полного контекста, проверенных результатов **Sprints 20, 21 и 22** и точного плана **Sprint 23** в **Codex** (создано и поддерживается по директиве пользователя от `09.12.2026`).

---

## 1. Короткий статус проекта
- **Репозиторий:** `C:\Users\U_M16X2\Documents\Game\DorogomilovoUnity` (публичный GitHub: `merkulovid-ux/dorogomilovo`, Project #5 — единый источник истины по задачам).
- **Стек:** `Blender 5.2.3 LTS` → `FBX + PBR manifest v2` → `Unity 6000.0.73f1 URP` → `Builds/DistrictUnifiedV41/Berezhki.exe` (`363.8 MB`).
- **Точный путь к Unity 6 Editor:** `C:\Users\U_M16X2\AppData\Local\Packages\OpenAI.Codex_2p2nqsd0c76g0\LocalCache\Local\UnityEditors\6000.0.73f1\Editor\Unity.exe`.
- **Аппаратный профиль пользователя (`PROCESS-091`):** `Intel(R) UHD Graphics (0x4628)`, DX11.1, ~3.95 ГБ shared VRAM, ~7.71 ГБ RAM.
  - **КРИТИЧНО:** GPU **не поддерживает `conservative rasterization`** → **никогда не использовать GPU-вокселизацию APV!**
  - **КРИТИЧНО:** запускать строго **ОДИН** тяжёлый процесс (Blender ИЛИ Unity ИЛИ `Berezhki.exe`) за раз; в PowerShell запускать `Unity.exe` строго через `Start-Process -FilePath $unity -ArgumentList ... -Wait -PassThru` (никогда `& $unity`!); захват скриншотов всегда запускать **БЕЗ `-nographics`**!
- **Завершённые спринты в этой сессии (18 спринтов подряд `0` carryover, rolling velocity `8.00 SP/цикл`):**
  - **Sprint 20 (`186a5a4`, `8 SP`):** P0-реабилитация всех 12 дефектов живой сборки (`BUG-001..BUG-004`), новый 6-вариационный звук шагов по снегу (`0%` белого шума, в ~4× тише), 12 синхронных зимних QA-камер.
  - **Sprint 21 (`05aabb8`, `8 SP`):** погода и освещение под `Intel UHD 0x4628` (`VIS-005`), фикс сериализации `DistrictPostProcessProfile.asset` и *«35MM Look»* (`VIS-007`), вершинное покачивание ветвей/проводов + поземка + пар `4с2` + 4-слойный 3D-звук (`VIS-008`), `QA-006`.
  - **Sprint 22 (закрыт `09.12.2026`, `8 SP`):**
    - `VIS-009` (`2 SP`): 100% SRP Batcher CBUFFER в `DistrictWeatherLit` и `WindFoliage` (+ `ShadowCaster`), `LiftGammaGain` (`VIS007_POSTPROCESS_PASS components=6`), 3 тёплых `2500K` фонаря пл. Европы, `colorOverLifetime` пара/поземки на северном дефлекторе `4с2`, очистка 3D-аудио в `OnDestroy()`, телеметрия `smoothedFps`/`qualityTier`. Пойман и исправлен баг сброса `mat.shader` внутри `ApplyConstant()` — все `54` кастомных материала (`21 WallWeatheringLit` + `18 DistrictWeatherLit` + `15 WindFoliage`) реально работают на GPU!
    - `VIS-006` (`3 SP`): `Dorogomilovo/WallWeatheringLit.shader` (`SEASON_WALL_GUARD_PASS unsafe_count=0`, `wallWeatheringActive=true`), контраст `Smoothness` (`0.15 / 0.62`), колеи шин/тропинки в сезонных картах, исправлены вывернутые нормали конька снега `4с2` (`VIS006_4S2_SNOW_NORMALS_PASS`), удалены `YARD019 poly[270..273]` и опущены стойки скамеек `YARD036`/`YARD019`.
    - `H4-010C` (`3 SP`): речной фасад дома №4 (`3 944 <= 12 000` треуг., `ds_window_hits=0`), сквозные пилоны `1-2-3-4`, контрастные балконы (`Balcony Cold Glass`), замена `Corner blue parapet`, речной карниз над `Roofline LED` + продухи, 22 AC-блока + 3 новых GPU-ракурса (`17` кадров в `CapturePbr20WinterViewsOnly`).
- **Статусы приёмки:** `technical_verification: PASS_WITH_WARNINGS` (`SMOKE_QA_PASS`, `0` ошибок `player.log`, `smoothedFps=11.9`), `ai_review: CONCERNS_FOR_SPRINT23`, **`human_acceptance: pending`**, `release_decision: hold_for_human_acceptance`.
- **Активная задача:** `none` (`WIP = 0`), `Next Scrum event: Sprint 23 Planning` (предварительно 4-агентный PBR-23 со скиллами).

---

## 2. Точный план Sprint 23 (`8 SP`) по итогам 4-ролевого ревью-роя Sprint 22
1. **`PERF-003` (`3 SP` — Оптимизация `11.9 → 30+ FPS` на `Intel UHD Graphics 0x4628`):**
   - В `ReconstructionReviewURP.asset` (и/или `DistrictURP.asset`): снизить `m_ShadowCascadeCount: 4 → 2`, `m_MainLightShadowmapResolution: 2048 → 1024`, `m_SoftShadowQuality: 2 → 1` (Low PCF), `m_ShadowDistance: 80 → 48`, `m_MSAA: 2 → 1` (Off), `Bloom.highQualityFiltering = false`.
   - В `DorogomilovoWallWeatheringLit.shader`: заменить `3× WNoise2D` (12 хэшей/пиксель) на **1 выборку тайловой RGB-карты шума** (`R=macro dirt, G=vertical streaks, B=splash mask`) + заменить `x + z` на проекцию по доминирующей нормали (`abs(normalWS.x) > abs(normalWS.z) ? posWS.z : posWS.x`), убрать «шторы» на `4с2` (`_DripStrength = 0.06..0.08`) и добавить `_PlinthBaseY`.
   - В `DorogomilovoQualityGovernor.cs`: на `Intel UHD/Iris` стартовать сразу с `Tier 1 (renderScale=0.85)`, добавить нижний тир `0.72` и замер `steadyFps` после 6–8 с.
   - Починить `OccluderStatic` / `OcclusionArea` для `culledByUmbraCount > 0`.
2. **`H4-010C-FIX` (`2 SP` — Доводка речного фасада дома №4):**
   - Вынести спутниковую тарелку 2F из окна на простенок через `find_safe_s` (и заменить вертикальный цилиндр на наклонный диск с кронштейном).
   - Привязать 2F мезонинные короба строго к координатам реальных окон 2F из `win_boxes`.
   - Добавить запрет пересечения с `balcony_bays` в `find_safe_s` (перенести водостоки `52.8` и `114.6` из балконов на глухие простенки).
   - Сомкнуть `bs0/bs1` вплотную к пилонам (`±0.28 м`), добавить боковые торцы парапетов до `D_WALL` и добавить контрольную камеру СВ-угла (`S ≈ 114–116`).
3. **`VIS-010` (`3 SP` — Полировка двора, LookDev и пл. Европы):**
   - В `DorogomilovoUnified.blend`: выдвинуть скамейку у подъезда 5 на `+0.22 м` от выступающего цоколя (убрать клиппинг левой половины спинки!).
   - В `DorogomilovoDistrictWeatherLit.shader` и `WallWeatheringLit.shader`: добавить Blinn-Phong/GGX direct specular от `AdditionalLights` и `MainLight` (оживит вечерние лужи и асфальт) + 3-ю высокочастотную октаву зерна (`xz * 5.0`) для крупного плана.
   - Поднять тёплый HDR-emissive (`2700K`) на плафонах 5-шаровых фонарей пл. Европы (`unity-pbr20-14`) и чуть смягчить `Lift` на вечернем асфальте (`05-f1-winter-evening.png`).

---

## 3. Обязательные правила для Codex
- Язык общения и документации: **строго русский**.
- Всегда читать релевантные скиллы: `C:\Users\U_M16X2\.gemini\config\plugins\dorogomilovo-project\skills\...\SKILL.md`.
- Обязательный 4-агентный рой со скиллами на каждом **PBR** и каждом **Sprint Review** (`PROCESS-090`), с подробным отчётом и 4 симулированными персонами (`СИМУЛЯЦИЯ`) **прямо в чате**.
- Личный осмотр свежих скриншотов **Blender + 17 зимних GPU-кадров Unity** (`PROCESS-089`) и живого DX11 `SMOKE_QA_PASS` перед закрытием спринта.
- Один conventional squash-коммит на спринт строго по `00_Admin/GIT_TRACKING_POLICY.md` (без `.blend`, `.fbx`, `.png`, `.exe`, `.dll`) + `node Tools/sync_github_project.mjs` + обновление `00_Admin/CODEX_HANDOFF.md`.
