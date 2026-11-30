# Codex Handoff — Итоги дня `30.11.2026` (`DorogomilovoUnity`, Sprint 7)

Этот документ передаёт полное, проверенное состояние проекта **Бережковская набережная, 4 (`DorogomilovoUnity`)** по итогам работы за **30.11.2026** для бесшовного продолжения в **Codex**.

---

## 1. Главная сводка состояния на конец дня (`30.11.2026 19:50 MSK`)

- **Активный спринт:** **Sprint 7** (`SPRINT_7.md`, `30.11.2026 – 14.12.2026`, `8 SP`, `WIP ≤ 1`):
  - `S7-01` / `PERF-001` (`3 SP`): **`done`** — оптимизация FPS и веса `Berezhki.exe`.
  - `S7-02` / **`YARD-010A`** (`3 SP`): **`needs_review` (в Blender v2, ждёт визуальной приёмки пользователя ДО переноса в Unity!)**.
  - `S7-03` / `YARD-010B` (`2 SP`): **`todo`** — детализация котельной `4с2`, связных гаражей, детской и спортивно-баскетбольной площадок.
- **Очередь процессов в `BACKLOG.md`:** `PROCESS-080` (`2 SP`, `todo`, синхронизирована с GitHub Project #5) — аудит и перенос дополнительных практик из `C:\Users\U_M16X2\Documents\AI workplace`.
- **Репозиторий GitHub (публичный):** `https://github.com/merkulovid-ux/dorogomilovo` (`master`, зелёный GitHub Actions CI `Dorogomilovo CI & Process Gate`), **GitHub Project #5** (`https://github.com/users/merkulovid-ux/projects/5`, 17 полей = 100% Dogapp parity).
- **Чистота диска и папки `Game`:**
  - В `C:\Users\U_M16X2\Documents\Game` осталась ровно **1 актуальная папка `DorogomilovoUnity`**.
  - Старые архивы (`DorogomilovoCourtyard`, `ExportBridgeTrials`, июльский веб-прототип) упакованы, **перенесены на Google Drive** (`Dorogomilovo_Archive_2026-11-30`, https://drive.google.com/drive/folders/1ci0iBvHC7iL5Ys-V20CPcqbJNEI_bLWy), проверены и удалены локально. Единственный уникальный `.blend` (`CourtyardFrame.blend`) спасён в `ArtSource/Blender/CourtyardStudy/CourtyardFrame.blend`.
  - Удалены 17 устаревших Windows-сборок из `DorogomilovoUnity\Builds\` (после проверки `0` исходников внутри); оставлена только актуальная `Builds\DistrictUnifiedV41\Berezhki.exe`. Свободное место на `C:\` выросло с `8.16 GB` до **`15.51 GB`**.

---

## 2. Что выполнено за `30.11.2026` (хронологически)

### 2.1. Закрытие Sprint 4, Sprint 5, Sprint 6 и межспринтовый PBR
- Закрыты **Sprint 4**, **Sprint 5** (`6/6 SP`) и **Sprint 6** (`9/9 SP`, `0` carryover): оформлены `SPRINT_4/5/6_REVIEW.md` (с симулированной панелью 4 персон), `SPRINT_4/5/6_RETROSPECTIVE.md`, прогнозы, а также межспринтовый PBR с Example Mapping (`00_Admin/PBR_BEFORE_SPRINT_7_2026-11-30.md`).
- В `00_Admin/TEAM_RULES.md` закреплены `PROCESS-075..079`:
  - `PROCESS-077`: **Blender-first** — все 3D-правки, CC0-модели и карты сначала вносятся и визуально принимаются в `DorogomilovoUnified.blend`, и только затем экспортируются в Unity 6 URP.
  - `PROCESS-078`: экспорт `01 District unified` фильтруется по выключенным коллекциям (`Archive`, `LOCATION UNCONFIRMED`), а не по `obj.hide_render`.
  - `PROCESS-079`: единый `UV0` на текстурированных мешах, полигональный бюджет новых дворовых блоков `≤ 15 000` треуг., децимация `Sapling`/`CC0` на лету, авто-`LODGroup`, `Static Batching`, `GPU Instancing`, фильтрация декоративных `MeshCollider`ов.
- Исправлены дефекты подъездов 1–6 и бортика `Q07` (коммит `daf933e`), добавлены 7 бесплатных CC0-моделей Poly Haven (`36` экземпляров, `ATTRIBUTIONS.md`), добавлены ориентиры Киевского вокзала и моста Богдана Хмельницкого, проведён полный переучёт 572 фото (`00_Admin/PHOTO_REAUDIT_2026-11-30.md`), настроена 100% синхронизация GitHub Project #5 + зелёный CI (`7cc0783`).

### 2.2. Оптимизация производительности `PERF-001` (`done`, коммит `6ba954c`)
- Установлен `com.whinarn.unitymeshsimplifier` (`Whinarn/UnityMeshSimplifier`, MIT) в `Packages/manifest.json` + ссылка в `Assets/Game/Editor/Dorogomilovo.Editor.asmdef`.
- В `Tools/export_unified_v41_to_unity.py` добавлена in-memory оптимизация `optimize_scene_for_unity_export` (без изменения `.blend`; для `"Leaves"` коэффициент поднят с `0.075` до **`0.30`**, чтобы сохранить пышность листвы берёз).
- В `Assets/Game/Editor/UnifiedDistrictV41Build.cs` включены `GPU Instancing`, `Static Batching`, авто-`LODGroup` (`53` шт.), фильтрация декоративных `MeshCollider`ов (`1 526 → 50`), нормализованный поиск FBX-материалов (`:` → `_`), убран OOM-баг лишнего `AssetDatabase.SaveAssets()` в `finally`.
- Результат в Unity `6000.0.73f1`: треугольники **`5.46M → 1.26M`**, меши **`1 815 → 309`**, коллайдеры **`1 526 → 50`**, `Berezhki.exe` **`446 MB → 214 MB`**, `UNITY_EXIT_CODE=0`, `errors=0`.

### 2.3. Переделка двора `YARD-010A` v2 (строго в Blender, ждёт визуальной приёмки)
- Первая версия v1 была отклонена пользователем (`human_acceptance: rejected`) за примитивную геометрию и неверные координаты, откачена из бэкапа и **переделана с нуля в v2** по реальным фото и координатам плана двора (`References/Courtyard/ballerinas-anchor.json`, `garage-roof-candidates.geojson`, `Evidence/CourtyardPlan/increment09/inventory.json`, `dog-fence-visible-segments.png`, `PH-001..009`, `image4/5/11.jpg`, `20220530_195712.jpg`, `20200808_202936.jpg`, `20230722_205014.jpg`, `20201010_103226.jpg`).
- **Мастер-файл:** `ArtSource/Blender/District/DorogomilovoUnified.blend` (`SHA-256: b218b5238e0a0a35dc552dc73d4a796493a155888fdf4e7c7802e5d69c75b975`; резервная копия до `YARD-010A`: `Evidence/Sprint7CourtyardYard010A/before/DorogomilovoUnified.before-yard010a.blend`).
- **Скрипт:** `Tools/build_sprint7_courtyard_yard010a.py` (`18` объектов, **`9 956` треуг.** ≤ `15 000`, единый `UV0` на всех мешах).
- **5 PBR-текстур в `Assets/Game/Art/Reconstruction/CourtyardMaps/`:**
  - `Palisadnik_Mural_BaseColor.png` — **прямая 1-в-1 ректифицированная фототекстура реальной стены с `image11.jpg`** (выровнена гомографией через `Tools/projective_controls.py`, точечно убраны только аисты переднего плана и трава внизу; все утки, кувшинки, швы и цветы сохранены 1-в-1).
  - `PinkGranite_BaseColor.png` (полированный розовый крапчатый гранит постамента балерин), `Flagstone_BaseColor.png` (природный серый плитняк мостика), `DogPark_WireMesh_RGBA.png` (прозрачная прямоугольная сетка), `DogPark_PinkPaver_BaseColor.png` (розовая брусчатка «кирпичиком»).
- **4 узла на точных координатах (зафиксированы в `BACKLOG.md` в формате Example Mapping `YARD-010A-R01..R06`, `E01`, `Q01`):**
  1. **Балерины (`-12.85, +12.69`):** широкий вогнутый постамент из розового гранита прямо в траве (без бетонной плиты, с 2×2 отверстиями и тёмным диском), две балерины в реальных позах с `PH-001/002` (левая стоит, руки на колене, левая на пуанте; правая глубоко наклонена к пуанту, пачка поднята за спиной).
  2. **Угловая расписная стена гаража + два белых аиста + каменная горка (`-41.0, +0.5`):** 1-в-1 фототекстура `image11.jpg`, два аиста с чёрными крыльями/хвостами и красными ногами/клювами, сдвинуты от угла `4с2` без пересечений.
  3. **Каменный арочный мостик из плитняка с ажурными зелёными дугами (`-49.0, -34.0`):** развёрнут **параллельно дому №4** (ось `along`), с **поперечной пешеходной дорожкой** между мостиком и розовым забором (`PH-007`, `image5.jpg`) и зелёным цепным ограждением клумб (`image4.jpg`).
  4. **Собачья площадка (`-58.0, -39.0`):** слева от въезда `P001`, напротив входа дома №6 (`P005`), розовая ограда, прозрачная сетка, узкая калитка с замком + широкие ворота, розовая брусчатка, кованая скамья, реечная урна.
- **Свежие Blender-рендеры (в Unity v2 ещё НЕ экспортировался!):**
  - `Evidence/Sprint7CourtyardYard010A/blender-v2-ballerinas.png`
  - `Evidence/Sprint7CourtyardYard010A/blender-v2-mural-storks.png`
  - `Evidence/Sprint7CourtyardYard010A/blender-v2-flagstone-bridge.png`
  - `Evidence/Sprint7CourtyardYard010A/blender-v2-dogpark.png`
  - `Evidence/Sprint7CourtyardYard010A/blender-v2-courtyard-layout.png`

---

## 3. Новые и обновлённые правила пользователя (`30.11.2026`, закреплены в `AGENTS.md` и плагине)

1. **Обязательный `grill-me` / `grilling` перед реализацией:** до любого нового инкремента или моделирования объекта в Blender обязательно открывать реальные фото и опорные планы, проверять допущения, координаты и развилки. Запрещено моделировать «по текстовому описанию».
2. **Строго Blender-first:** сначала моделировать и показывать рендеры **в Blender**, и **только после визуального одобрения пользователем** переносить в Unity (`Berezhki.exe`).
3. **Подтверждённый факт 2026 г.:** зелёный/каменный мостик и расписная стена с кувшинками и аистами (`DriveIntake20261112`) **сохранились в 2026 г.**; текстуру росписи делать **1-в-1 на основе ректифицированной фототекстуры** реальной стены.
4. **Поиск дополнительных фото в интернете разрешён** при возникновении вопросов по деталям дома и окрестностей (с проверкой адреса/года по самому изображению по `RC-01`, хранением только локально в `References/`, без пуша в публичный GitHub).
5. **Только легальные бесплатные ассеты:** пиратские сайты (`unityhub.pro` и др.) отклонены.
6. **Прозрачность Scrum-событий в чате:** итоги каждого Scrum-события (Review с 4 симулированными персонами, Retro, Forecast, PBR с Example Mapping, Planning) обязательно подробно проговаривать **прямо в чате**, а не только писать в `.md`.
7. **OmniRoute (`EXTERNAL_AI_CURRENT_POLICY.md`):**
   - Поднят локальный сервер `127.0.0.1:20128` (`C:\Users\U_M16X2\Documents\OmniRoute`, `node scripts/dev/run-next.mjs start`).
   - В `Tools/consultant.mjs` параметр `maxOutputTokens` снижен с `600` до **`480`** (фикс `403` на бесплатных воркерах AI Horde без kudos, где лимит `512` токенов).
   - Живая консультация для `YARD-010A` прошла штатно: `aihorde/koboldcpp/gemma-4-E4B-it`, `runId: 7d1b5d51-9271-4bbb-b736-81118ca07da8`, `finishReason: stop`, `costEstimateUsd: 0`.

---

## 4. Технические заметки и точные пути для Codex

- **Blender:** `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` (запускать с `--background --factory-startup --python-exit-code 1`).
- **Unity 6 (`6000.0.73f1`):** `C:\Users\U_M16X2\AppData\Local\Packages\OpenAI.Codex_2p2nqsd0c76g0\LocalCache\Local\UnityEditors\6000.0.73f1\Editor\Unity.exe`.
  - Перед batchmode устанавливать `$env:ALLUSERSPROFILE = [Environment]::GetFolderPath('CommonApplicationData')`.
  - Для снятия реальных GPU QA-рендеров в Unity запускать **`-batchmode -quit` БЕЗ `-nographics`** (с `-nographics` `Camera.Render()` выдаёт серые кадры!).
  - Ожидать завершения через `[System.Diagnostics.Process]::Start($psi)` + `$proc.WaitForExit()` (не `Start-Process -Wait`).
- **Незакоммиченные временные `.mat` файлы от старой v1 в `Assets/Game/Generated/UnifiedV41Materials/YARD010A____*.mat`:** их не нужно коммитить — они перезапишутся при первом экспорте одобренной v2 в Unity.
- **Проверенные гейты:** `python -X utf8 Tools/sprint_process.py current` (`passed`), `python -X utf8 Tools/dimension_library.py` (`506` записей, `units_valid: true`), `node --test Tools/consultant.test.mjs` (`7/7 PASS`), `node --test Tools/test_github_project_sync.mjs` (`1/1 PASS`).

---

## 5. Чёткие следующие шаги для Codex

1. **Получить визуальную приёмку пользователя по `YARD-010A` v2 в Blender** (`Evidence/Sprint7CourtyardYard010A/blender-v2-*.png`):
   - Если нужны правки (например, докрутить геометрию/позицию мостика, аистов или балерин) — поправить в `Tools/build_sprint7_courtyard_yard010a.py` и перерендерить в Blender.
   - Как только пользователь подтвердит Blender-вид — выполнить перенос в Unity 6 URP (`Tools/export_unified_v41_to_unity.py` → `Dorogomilovo.Editor.UnifiedDistrictV41Build.Run` **без `-nographics`**), убедиться, что все 5 PBR-текстур из `CourtyardMaps/` корректно перенесены в URP-материалы (проверить `export_unified_v41_to_unity.py` и `UnifiedDistrictV41Build.cs` для текстурированных материалов `YARD010A`, сейчас `extract_material_record` читает только `brick-materials.json` и константный BSDF — **важно добавить передачу `basecolor_texture` для `CourtyardMaps/*.png`!**), просмотреть Unity-рендеры глазами и закрыть `YARD-010A` → `done`.
2. **Перейти к `S7-03` / `YARD-010B` (`2 SP`):** провести `grill-me` по реальным фото (`20200808_202936.jpg`, `20230722_205014.jpg`, `20201010_103226.jpg`, `PH-003`, `PH-006`, `PH-008`, `REF-022`, `REF-025`), доработать в Blender котельную `4с2` (терракотовый цвет, белое окно с решёткой), соединённые гаражи (светло-серые ворота + жёлто-оранжевая ромбовидная панель на торце) и детскую/спортивно-баскетбольную площадки, показать Blender-рендеры, затем перенести в Unity.
3. **Закрыть Sprint 7:** провести `Sprint 7 Review` (4 симулированные персоны + OmniRoute), `Sprint 7 Retrospective`, `Forecast` и межспринтовый `PBR` с Example Mapping (включая `PROCESS-080`), **подробно проговаривая итоги каждого Scrum-события прямо в чате**, и синхронизировать GitHub Project #5.
