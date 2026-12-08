# Межспринтовый PBR с Example Mapping перед Sprint 19 (`2026-12-08`)

Основа: итоги 4-агентного роя [`00_Admin/PBR_SWARM_BEFORE_SPRINT_19_2026-12-08.md`](PBR_SWARM_BEFORE_SPRINT_19_2026-12-08.md), итоги Sprint 18 (`8/8 SP`, `carryover = 0 SP`, 14-й спринт подряд без переносов) и консервативный лимит **`8 SP`**.

---

## Отобранные карточки в Sprint 19 (`8 SP`)

### 1. `REF-068` (`1 SP`) — Высотный профиль берегов Москвы-реки и Бережковской наб. в библиотеке SI
- **Синий (Правила):** добавить 18 проверенных SI-записей `embankment.*` (`value > 0`, статусы `photo_prior`/`map_derived`/`cross_checked`/`reported_source`) в `References/Dimensions/library.json` и выпустить `00_Admin/EMBANKMENT_PROFILE_SURVEY.md` (`Z_water = -3.80 м ± 0.25 м`, Бережковская парапет `0.95 м`, Саввинская 2 яруса `Z_lower = -2.85 м` + `0.95 м` над водой).
- **Зелёный (DoD):** `python -X utf8 Tools/dimension_library.py` → `PASS` (`524` записи).
- **Красный (Закрытый `grill-me`):** `REF-068-Q01` закрыт: принят опорный летний уровень `Z_water = -3.80 м` (`photo_prior`), без опускания фонтана пл. Европы (`Z = +0.02 м`).

### 2. `ENV-003C` (`3 SP`) — Асимметричные берега Москвы-реки и водная поверхность URP
- **Синий (Правила):**
  - В `.blend` (`Tools/build_sprint19_env003c_embankment_blender.py`, `≤ 12 000` треуг., `100% UV0`, без слова `Retaining` в именах): развернуть вверх `19` полигонов фонтана в `District Water` и убрать старую реку; очистить ошибочный legacy-частокол/столбики на берегах по 2D-маске `<= 2.6 м`; построить чистый 2025 променад Бережковской (`Z=+0.06`, без полусфер), сплошной гранитный парапет (`H=0.95 м`, тумбы шаг `12 м`), гранитную стенку `Z=+0.06 → -4.60`, гранитные ступени у западного устоя моста; 2-уровневую Саввинскую наб. (`Z=0.00` с тумбами и чугунной овальной решёткой, батар `Z=0.00 → -2.85`, нижний променад `Z=-2.85`, 3 схода, кнехты и цепи); новую реку `ENV003C :: Moscow River Water` на `Z = -3.80 м` (`assert all(n.z > 0.99)`); зимний слой `Season_Winter_Snow :: ENV003C :: Parapet Snow & Ice Rim`.
  - В Unity: Opaque URP шейдер `Dorogomilovo/MoscowRiverWater` (без Depth/Opaque texture, `FallBack "Universal Render Pipeline/Lit"`, 2-слойный normal-скролл, Fresnel, `_DorogomilovoWinterWeight`), 3-й `ReflectionProbe — Moscow River`, коллайдеры променада/парапета + новая точка `ENV003C_Promenade` в `WALKABILITY_AUDIT` (`24/24`).
- **Зелёный (DoD):** река видна под мостом и вдоль Бережковской при `_Cull = Back`, Бережковская со сплошным гранитным парапетом без решёток, Саввинская 2-уровневая с решётками и цепями, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS checked=24 blocked=0`.

### 3. `ENV-003E` (`2 SP`) — Поперечный профиль 6-полосной Бережковской наб.
- **Синий (Правила):**
  - `Tools/build_sprint19_env003e_roadway_blender.py` (`≤ 6 000` треуг., `100% UV0`, **0 слова `curb`** в именах мешей, защита радиуса `≥ 2.5 м` вокруг `F7_RiverBaxter (18.0, -21.5)`): единая 6-полосная ПЧ (`Z=0.070`), разметка (`Z=0.088`: двойная сплошная, пунктир, полосы «А» с 4 3D-литерами, 2 бело-жёлтые «зебры`), плитка подхода к мосту и тротуар-инфилл (`Z=0.068`), буферный газон (`Z=0.072`, закрывает 8-м провал, с зелёной вентшахтой и 4 люками), 2 Г-светофора + 2 пеш. стойки + 3-знаковая опора моста + 2 знака + 10 делиниаторов, 2 реальных OSM-павильона «Московский транспорт» (`S=157.1` у моста и `S=-71.4` у д. №8) с прозрачным стеклом, лавочкой и `Season_Winter_Snow` шапкой.
- **Зелёный (DoD):** 0 Z-fighting, 0 провалов грунта, `WALKABILITY_AUDIT_PASS checked=24 blocked=0`, зимняя/летняя адаптация через `SeasonController` без правок C#.
- **Красный (Закрытый `grill-me`):** остановки размещаются строго по реальным OSM-координатам (`S=157.1` у моста видна с `F8`, `S=-71.4` у д. №8).

### 4. `QA-005` (`2 SP`) — Пост-билдовый runtime smoke-тест `Berezhki.exe`
- **Синий (Правила):**
  - В `ReconstructionWalk.cs`: добавить `-qa-smoke` и `-qa-smoke-dir=<abs>` (сохранив `-reconstruction-smoke`), `Application.runInBackground = true`, мгновенный поворот в `Teleport()`, A/B-проверку Umbra на F1 (`culledByUmbraCount > 0`), проход `F1` (`Winter_Day`), `F6`, `F8`, `F9` (`Summer_Day`), `F10` (`Winter_Evening`), `F2` + `InteractiveGate.Toggle()` (все 3 ворот), ожидание flush 6 PNG, запись `smoke-result.json` и `Application.Quit`.
  - В `Tools/run_berezhki_smoke_qa.py` + `Tools/test_run_berezhki_smoke_qa.py`: запуск `Berezhki.exe -qa-smoke -force-d3d11 -popupwindow -screen-width 1280 -screen-height 720`, валидация `exit 0`, `0` ошибок в `player.log`, Pillow/NumPy анализ 6 PNG (не чёрные, не однотонные, `magenta_ratio < 0.001`, отличия `Winter/Summer/Evening > 3.0`), валидация Umbra и дельт ворот, запись `Evidence/SmokeQA/qa-smoke-receipt.json`.
- **Зелёный (DoD):** юнит-тесты `test_run_berezhki_smoke_qa.py` PASS + живой запуск `Tools/run_berezhki_smoke_qa.py` на свежем `Berezhki.exe` → `SMOKE_QA_PASS` (`exit 0`, 6 живых PNG осмотрены глазами!).

---

## Очередь на Sprint 20 (`8 SP`, предварительная подготовка)
- `H4-010C` (`3 SP`, верх речного фасада дома №4) + `ENV-003D` (`3 SP`, 3-секционный мост Б. Хмельницкого + Киевский вокзал + Radisson) + `PLAY-074` (`2 SP`, HUD `H/Tab`, компас/зона, look-aware ворота, `F12` скриншот) = `8 SP`.
