## Текущая контрольная точка · 11.12.2026, Sprint 23

- [Sprint 23](../SPRINT_23.md) запущен с capacity 8 SP после [четырёх независимых ревью](PBR_BEFORE_SPRINT_23_2026-12-11.md). WIP 1 — DEF-23-02 (свет у E5 и ближайший фонарь). DEF-23-04 ожидает привязки угловой стойки. DEF-23-07 ожидает ракурс лишней стены. DEF-23-03 ожидает подтверждённой привязки заполнений.
- Все 7 P0 зарегистрированы в GitHub Project #5. Разбор видео REF-066A–J внесён в BACKLOG, 50 наблюдений. Ниже сохранена история предыдущего состояния.
- Северный пролёт и единственная калитка подтверждены в Blender и FBX. DX11-захват сохранённой Unity-сцены показал ограду на трёх ракурсах. Снимки, исходные координаты камер и контрольные суммы — `Evidence/Sprint23/DEF-23-03/RESULT.md`. DEF-23-03 открыт: нужен ракурс Player с опорными точками A06/дом 6/беседка, затем решение о привязке. OmniRoute: локальный health check не прошёл, штатный запуск сервиса проверен, работоспособность порта пока не подтверждена.

- Проверка DEF-23-03 в отдельном Windows Player завершена: DX11, occlusion=True, ограда видна на трёх совпадающих с редактором ракурсах. Артефакты в `Evidence/Sprint23/DEF-23-03/RuntimeMatched`. Дальше — привязка видеоракурса по опорным точкам, без дублирования пролёта. OmniRoute восстановлен, бесплатный run `41ed97cc-05f8-45bd-bdc5-9d17d1ff68a6` получен.

- U-03 и U-06 проверены последовательностями с шагом 0,5 с. Отмечены открытый пролёт перед беседкой, бордовый участок и тёмное заполнение за машинами. Размеченное сравнение — `Evidence/Sprint23/DEF-23-03/fence-reference-comparison.png`. Проверять тип заполнения и видимые привязки по шкафу и велонавесу. Точные скрытые концы не определены.

- DEF-23-07: три ракурса Blender и 13 лучей по фасадам сохранены в `Evidence/Sprint23/DEF-23-07/RESULT.md`. Белая стена за велонавесом принадлежит третьему ряду; коричневая у A07 — отдельной котельной. Следующая проверка — FBX/Player для нахлёстов и коллайдеров, сохраняя физический стык рядов.

- DEF-23-07: совместный стык третьего ряда прослежен из Blender в FBX. Старая оболочка объединяется в пакет Gray painted frames; попадания на внешней стороне совпали до 1 мм. YARD016 и пакеты третьего ряда без MeshCollider, у основного соединённого массива коллайдеры есть. Следующая проверка — физический запрос вдоль проезда у основного массива.

- В Unity проверены 216 точек у гаражей. Между рядами свободны 147/147 точек. Шесть контактов у A07 соответствуют цоколю и стене котельной. DEF-23-07 переведён в waiting_source. Активна DEF-23-04.

- DEF-23-04: пробный сдвиг площадки −4,5 м к 4с2 показан на двух ракурсах в `Evidence/Sprint23/DEF-23-04`. У шкафа становится ближе к видео, но до цоколя остаётся 0,37 м по S и затронут подход. Мастер не менялся. Активна DEF-23-02.

- DEF-23-02: существующий вечерний источник E5 привязан к плафону на расстоянии 0,120 м вместо 4,006 м. Unity DX11 подтвердил переключение день → вечер → день. Открыты парные кадры, собственное свечение плафона и ближайший фонарь. Лог и результат в `Evidence/Sprint23/DEF-23-02`.

- DEF-23-02: найдена потеря material-index фонаря при очистке слотов после Blender Decimate. Исправление проверено на отдельном FBX: 6570 граней корпуса, 48 стекла, 115 лампы до и после обратного импорта. Runtime-регистрация E5 и лампы Courtyard 01 компилируется. Рабочий FBX и сборка ещё требуют интеграции и визуальной проверки.

# CODEX HANDOFF — `DorogomilovoUnity` (актуально на 10.12.2026 09:05 MSK, после Sprint 22)

## 0. СРОЧНО: текущее состояние на момент передачи
- **Последний коммит:** `c5629e0` (Sprint 22). Рабочее дерево: не закоммичен только `00_Admin/USER_FEEDBACK_LIVE_BUILD_2026-12-10.md` + untracked PNG-текстуры сезонов/CourtyardMaps (`Assets/Game/Art/Seasons/Textures/`, `Assets/Game/Art/Reconstruction/CourtyardMaps/`) — по `GIT_TRACKING_POLICY.md` PNG не коммитятся.
- **`human_acceptance: rejected_changes_requested`** (живой осмотр `Berezhki.exe` 10.12.2026). Релиз заблокирован (`blocked_for_p0_fixes`). Полный текст: `00_Admin/USER_FEEDBACK_LIVE_BUILD_2026-12-10.md`.
- **Лимит квоты:** запущенный 4-агентный форензик-рой (Facade&Glass, Night Lighting, Courtyard Layout, Garages) **упал с `RESOURCE_EXHAUSTED 429` (сброс ~124 ч)** — диагнозы НЕ получены. Нужно диагностировать самому (без субагентов) либо дождаться сброса. Видео-PBR («пересмотреть все видео, найти ещё 50 отличий») тоже **не выполнен**.
- **Активной задачи нет** (`WIP=0`), Sprint 23 **не запланирован** формально (`SPRINT_23.md` отсутствует). `sprint_process.py current` / `check --next 23` на момент последнего коммита — `passed`.

### 7 P0-замечаний пользователя (ПРИОРИТЕТ №1 для Sprint 23, выше `PERF-003`)
1. `DEF-23-01` Некорректные окна со стороны двора, особенно у пожарных лестниц (`H4010D`, `V41`, `House4 facade`).
2. `DEF-23-02` Ночью не горит свет: 5-й подъезд, подъезды, светильники у входов, за дверьми/фрамугами, уличные фонари двора. (Подсказка: `SeasonNightGlowController.EveningMaterialTargets` ловит материалы по подстроке имени — вероятно, реальные имена плафонов/стёкол дверей/лестничных окон/фонарей `CC0 :: StreetLamp*` не совпадают; плюс в Sprint 22 стёкла `Glass*` перешли на `WindowNightEmission`, а `Balcony Cold Glass` намеренно исключён из ночной эмиссии.)
3. `DEF-23-03` Нет забора между собачьей площадкой и гаражами.
4. `DEF-23-04` Неверное положение баскетбольной площадки (сверить со спутником `References/Yandex/27-house4-courtyard-satellite-full.png`).
5. `DEF-23-05` Мало зелени во дворе.
6. `DEF-23-06` Чёрные стёкла балконов и окон (проверить `WindowNightEmission.shader`: `_BaseColor`, `Smoothness`, fallback-отражение; `H4010C :: Balcony Cold Glass` имеет цвет `(0.11,0.15,0.19)` — днём почти чёрный).
7. `DEF-23-07` Артефакты и лишние стены в гаражах (искать дубли гаражных корпусов `YARD010B/013/016/029`).
- **Правило:** по всем 7 пунктам сначала смотреть реальные кадры (Blender + 17 GPU-кадров `Evidence/UnityUnifiedV41/unity-pbr*.png`), затем править; «Будь внимательнее!» — требование пользователя.

### Модель/режим
Пользователь переключал модель (Claude Opus/Sonnet); задачи продолжаются в том же репозитории, правила ниже действуют без изменений.

---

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

## 2. Точный план Sprint 23 (пересмотрен 10.12: сначала 7 P0 пользователя `DEF-23-01..07` ≈ 8 SP, затем пункты ниже в Sprint 24)
Ниже — исходный план по итогам ревью Sprint 22 (`PERF-003`, `H4-010C-FIX`, `VIS-010`); его содержимое остаётся валидным, но сдвигается за P0 пользователя (часть `VIS-010` — HDR плафоны/фонари — пересекается с `DEF-23-02`, `H4-010C-FIX` — с `DEF-23-01`).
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
