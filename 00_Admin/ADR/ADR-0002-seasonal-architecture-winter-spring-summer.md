# ADR-0002: Сезонная архитектура — Зима по умолчанию с переключением на Весну и Лето

- **Статус:** Accepted (`04.12.2026`, утверждено пользователем на `grill-me`: `Q2 = A` — переключение на лету **`F9`** сезон / **`F10`** день-вечер + CLI; сначала Дневная Зима `SEASON-001..003`, затем Вечер `SEASON-004`)
- **Контекст:**
  - `04.12.2026` пользователь передал 7 зимних 4K-видео двора и дома №4 (`References/UserVideo20261204/`) и задал направление: **«сейчас уже зима и выпал снег, мы будем продолжать зиму, но с возможностью потом перейти на весну и лето»**.
  - Примечательно, что игровой лор в `Assets/Game/Runtime/SessionController.cs` и `GameHud.cs` уже фиксирует время действия **«ЯНВАРЬ 2026 · 16:40»** — перевод визуального дефолта в Зиму устраняет противоречие между сюжетом и летней сценой.
  - Необходимо реализовать Зиму (снег, голые кроны, пасмурное/вечернее освещение) **без дублирования мастер-сцены `DorogomilovoUnified.blend`**, без поломки контракта `fbx_urp_explicit_pbr_v2` (`227` материалов), без нарушения `Static Batching` базовой геометрии и без регрессий `WALKABILITY_AUDIT_PASS` (15 точек) и `THIN_COLLIDER_AUDIT`.

## Решение

### 1. Единый `.blend` с разделением слоёв геометрии (ноль дублирования)
В мастер-сцене `ArtSource/Blender/District/DorogomilovoUnified.blend` и на этапе экспорта `Tools/export_unified_v41_to_unity.py` вводятся 3 строго разделённых слоя:
1. **`STATIC` (все базовые коллекции зданий, заборов, ворот, бордюров, дорог, МАФ и стволов деревьев):** неизменная капитальная геометрия, сохраняет `StaticEditorFlags.BatchingStatic` и существующие коллайдеры.
2. **`Season_Winter_Snow` (новая коллекция в Blender, бюджет `≤ 15 000` треуг.):**
   - 3D-сугробы-брустверы вдоль проезда, у откатных ворот/короба и перед стеной с муралом `A07`;
   - объёмные снежные «шапки» (`0.12–0.20 м`) на крышах гаражей, котельной `4с2`, беседки собачьей площадки, козырьках подъездов, будке охраны и скамейках;
   - **жёсткое правило:** объекты `Season_Winter_Snow` **не получают `MeshCollider`** (игрок ходит по стабильным базовым коллайдерам — `WALKABILITY_AUDIT_PASS` не ломается) и **не получают `BatchingStatic`** (чтобы мгновенно включаться/выключаться в рантайме через `SetActive`).
3. **`Season_Summer_Foliage` (выделение листвы на этапе экспорта без мутации `.blend`):**
   - `decimate_sapling_preserve_leaves()` в `Tools/export_unified_v41_to_unity.py` вместо склейки коры и листвы в единый меш экспортирует в память два меша: `<TreeName> :: Bark` (`STATIC`, всегда виден) и `Season_Summer_Foliage :: <TreeName> :: Leaves` (отключается в `Winter`, включается в `Spring`/`Summer`).
   - Цветники палисадника (`Palisadnik Hosta Blossoms`, `planter foliage`) и зелёные кроны кустов также маркируются префиксом `Season_Summer_Foliage :: ` и не получают `BatchingStatic`.
   - Префикс `Season_` добавляется в `protected_prefixes` экспортёра, чтобы сезонные меши никогда не сливались со статическими батчами `STATIC`.

### 2. Сезонный swap материалов поверх стабильного `PBR manifest v2`
- `manifest.json` (`schema_version: 2`) и `ReconstructionPbrTransfer.RunContractChecks()` **не меняются**; базовые (нейтральные/летние) `.mat` генерируются как раньше.
- Кирпич дома №4, `2А`, дом №6, заборы, ворота, таблички и муралы остаются неизменными во всех сезонах.
- Переключается узкий реестр **16–18 сезонно-зависимых материалов**:
  - *Дороги/плитка (`Asphalt`, `Paving`, `Ground`, `Flagstone Paving`, `DogPark Pink Paver`, `Burgundy rubber`):* `Winter` → тёмный влажный асфальт со снежной кашей / припорошённая плитка с читаемыми швами; `Spring` → мокрый асфальт (`_Smoothness 0.68–0.78`); `Summer` → базовые карты `CourtyardMaps`.
  - *Газоны/земля/песок (`Grass`, `DogPark Lawn`, `Muted lawn proxy`, `planter dark soil`, `sand`):* `Winter` → плотный снежный покров (`Winter_Snow_Cover`, `_Smoothness ~0.25`); `Spring` → проталины/сырой грунт (`Spring_Grass_Thaw`); `Summer` → `Courtyard_Grass_Tile.png`.
  - *Крыши/козырьки (`Garage Corrugated Roof`, `4s2 Dark Bitumen Roof`, `Roof`, `Red roof`, `Dark roofing`, `Entry5 canopy`, `Standing Seam Roof`, `North Ramp Metal Roof`):* `Winter` → припорошённый тинт/маска + 3D-шапки `Season_Winter_Snow`.
- `SeasonController` кэширует исходные свойства и работает через runtime-экземпляры материалов, чтобы **не «грязнить» `.mat`-ассеты на диске в `git status`**.

### 3. Ортогональные профили в Unity 6 URP (`SeasonProfile` × `TimeOfDayProfile`)
Чтобы избежать комбинаторного взрыва (3 сезона × 2 времени суток), вводятся два независимых `ScriptableObject` в `Assets/Game/Art/Seasons/`:
1. **`SeasonProfile` (`Winter` [default], `Spring`, `Summer`):** переключает `Season_Winter_Snow`, `Season_Summer_Foliage`, таблицу 16–18 материалов, сезонный туман и дату в HUD (`ДЕКАБРЬ/ЯНВАРЬ 2026` / `АПРЕЛЬ 2026` / `ИЮЛЬ 2026`).
2. **`TimeOfDayProfile` (`Day` [default], `Evening`):**
   - `Day / Winter`: пасмурный CC0 HDRI `KloofendalOvercast.exr` (`OvercastSky.mat`, уже в проекте), мягкие тени (`shadowStrength 0.35–0.45`), лёгкая зимняя дымка (`fogDensity ~0.0022`).
   - `Evening / Winter`: тёпло-серое облачное городское зарево (не чёрное небо), морозная дымка (`~0.0045`), `_EMISSION` на `~25–30%` тёплых окон (`2800K`), колбах фонарей, зелёной подсветке моста Богдана Хмельницкого + `6–8` локальных URP `Point/Spot Light`.
3. **`SeasonController` (`Assets/Game/Runtime/SeasonController.cs`):** вешается сборщиком `UnifiedDistrictV41Build.cs`, поддерживает CLI-флаги (`-season=winter|spring|summer`, `-time=day|evening`) для автоматических QA-рендеров и runtime-хоткеи (выделяются без конфликта с `F1–F8` телепортов `PLAY-073`, например `F9` — цикл сезонов, `F10` — День/Вечер, либо пункт меню паузы — финализируется на `grill-me`).

## Последствия
- **Плюсы:** нулевое дублирование `.blend`, стабильная проходимость (`WALKABILITY_AUDIT_PASS`), полное соответствие зимним 4K-видео пользователя и лору «Январь 2026», мгновенный возврат к Весне и Лету без ручных правок сцены.
- **Риски и меры контроля:** риск склейки `Season_*` в `BatchingStatic` (закрывается проверкой в `UnifiedDistrictV41Build.cs`), риск «грязных» `.mat` в редакторе (закрывается runtime-копированием материалов), риск конфликта клавиш с `PLAY-073` (`F1–F8` закреплены за телепортами, сезон/время назначаются на `F9`/`F10` или меню).
- **Декомпозиция реализации (бэклог):** `SEASON-001` (`2 SP`), `SEASON-002` (`3 SP`), `SEASON-003` (`3 SP`), `SEASON-004` (`2 SP`).
