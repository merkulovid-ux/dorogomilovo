# Межспринтовый 4-агентный PBR-рой перед Sprint 18 (`2026-12-08`)

Перед планированием **Sprint 18** проведён независимый 4-агентный read-only аудит живой сцены `ArtSource/Blender/District/DorogomilovoUnified.blend` (SHA-256 `A4D389406D3733C06D26C5277A5A6ADBAFD0704FA9D599BFA700F69D94853C2C`), `Tools/export_unified_v41_to_unity.py`, `Assets/Game/Editor/UnifiedDistrictV41Build.cs`, `SeasonController.cs`, `SeasonNightGlowController.cs`, свежих Unity-рендеров Sprint 17 и 4K-кадров `References/UserVideo20261204/`.

## Состав роя (4 специализированных субагента `research`)
1. **PBR18 Courtyard & North Cleaner (`YARD-022`, `2 SP`)** — аудит северного периметра, паразитных 1.80-м стен, правого 2F балкона северного торца, перекалибровки `2А`/ротонды, оверлапа газона `YARD017` (`0.73 м`) и конуса-дубля туи у Балерин.
2. **PBR18 Facade Architect (`H4-010D`, `3 SP`)** — аудит верхних этажей дворового фасада (2–8 эт., 2-ярусные пожарные галереи 7–8 эт., тёмные пристенные лестницы `Z>=4.45 м`, балконные стеки, техчердак + лифтовые надстройки, водостоки) и защитных инвариантов `V41` (342 луча), `WindowNightEmission` и `Season_Winter_Snow`.
3. **PBR18 Performance Engineer (`PERF-002`, `3 SP`)** — точная опись 14 fallback-материалов, аудит инвертированных нормалей земли перед снятием `_Cull = 0`, безопасная архитектура Umbra `StaticOcclusionCulling.Compute()` (7.71 GB RAM), distance-culling `LODGroup` на `122` лиственных нодах и калибровка `ReflectionProbes` + `LightProbeGroup`.
4. **PBR18 QA & Roadmap Strategist** — верификация зависимостей, порядка исполнения, защита от дублирования `YARD-035`/`H4-010F`/`ENV-003G` и подготовка входа в Sprint 19 (`REF-068` + `ENV-003C` + `ENV-003E` + `QA-005` = `8 SP`).

---

## Ключевые инженерные находки, предотвратившие регрессии

### 1. `YARD-022` (`2 SP`) — 5 критических ловушек
- **Два объекта с паразитными 1.80-м стенами:** `House4 courtyard — Concrete` уже скрыт на уровне коллекции (`47` граней `S>50, Z>0.5`), а реальный видимый в Unity серый барьер — активный клон **`YARD010B :: OSM boundary walls`** (`32+` грани `S>50`, включая донные крышки `Z=0`). Чистим **оба** объекта при `S_centroid > 50`, не трогая дальнюю границу за гаражами (`S <= 50`).
- **Лишний правый 2F балкон северного торца** разбит ровно по 4 legacy-мешам (`131` грань: `Brown frame` 72, `Concrete` 23, `Glass dark` 24, `Frame` 12 строго `Z < 7.2`, не задевая 3F отлив!), а за ним **0 граней** в `House4 facade — Glass` → добавляем стекло + отлив 2F в `H4010B :: North Gable Balcony & ACs`, выравниваем `2+1` белых кондиционера (`182941/F0002–F0003`) и подрезаем СВ-возврат витрины до `D=[-12.68, -9.20]` без Z-fighting с `H4010E`.
- **Конус-дубль туи у Балерин** (`YARD017 :: Footpath, Thuja, Birch Curb & South Backboard`, 30 полигонов материала `YARD017 :: Conical Thuja Foliage`, `S=[34.99, 35.81], D=[16.09, 16.91]`) делит имя материала с реальной туей `YARD036` (`S~51.8, D~12.4`) → удаляем 30 граней **только в `YARD017`**.
- **Оверлап `0.73 м` ротонды и газона `YARD017`:** секция `S=[74.72, 92.00]` в `YARD017 :: Courtyard Central Lawn` поджимается с `D=38.50` на `D=36.85` (по линии синего забора `2А`).
- **`ENV003B` (`2А`, ротонда, западный синий забор):** `2А` → светло-песочный кирпич + бордово-коричневый цоколь + удаление дублирующей подпорной стенки `D=38.2` + 5 арок × 10 **замкнутых 6-гранных** клиньев руста + тёмно-бордовые радиальные переплёты + белый ряд дентикул + 3 белых рустованных наличника + ЮВ-водосток; ротонда → тёмно-серый некрашеный бетон + цоколь `Z=0..1.25` + тёмные жалюзи + конический карниз `Z=4.15..4.95`; западный забор `D=36.89` перекрашивается в тёмно-синий со ступенчатой рамкой и продлевается от `S=108.0` до стыка `S=124.80` с `YARD035`. `YARD-035` (ворота, вентшахта, `3.1`/`3.27`) и `ENV-003G` не дублируются!

### 2. `H4-010D` (`3 SP`) — 4 защитных инварианта
- **Запретная зона `V41` (342 луча):** `S ∈ [8.65, 26.50], D ∈ [-0.55, +0.10], Z ∈ [3.70, 30.42]`. Все галереи, лестницы, водостоки и продухи строятся строго вне этой зоны; кирпичный пояс техчердака начинается от **`Z = 30.43 м`** (над `V41` `Z=30.42`, без перекрытия `H4010E :: Roofline LED` на `D=-12.70`).
- **Удаление старых лестниц и коробов:** хирургически удалить 2 старых ярких лестницы (`S=37.36, 95.82`, `Z=[1.98, 29.92]`) и 2 старых 1-ярусных мостика из `House4 facade — Metal` + 4 серых балконных короба (`D>0.15`) вне `V41` (не трогая фасадные окна `D<=0.15` и `Бережковская набережная 4`).
- **Защита `WindowNightEmission` и `Season_Winter_Snow`:**
  - Для продухов техчердака и холодного балконного остекления **не использовать** имена `Glass` / `Glass dark` / `Glass pale` (иначе загорятся ночью) → `H4010D :: Attic Vent Dark`, `H4010D :: Balcony Cold Glass`.
  - Для козырьков 8-го этажа и вертикальных отливов **не использовать** слова `Roof` / `Canopy` (иначе `SeasonController` побелит их зимой) → `H4010D :: Balcony Visor Metal`, `H4010D :: Dark Steel Coping`. Токен `Roof` — только на плоские крыши 6 лифтовых надстроек (`H4010D :: Penthouse Flat Roof`).
- **Защита от `MeshCollider`:** в именах мешей `H4010D` **не использовать** подстроку `"screen"` → `H4010D :: Courtyard Upper Galleries, Ladders & Roof` и `H4010D :: Courtyard Balconies & Downspouts` (`≤ 12 000` треуг., `100% UV0`).

### 3. `PERF-002` (`3 SP`) — 3 инженерных открытия
- **Точные 14 fallback-мешей:** `Playground mapped extent for review` (2 полигона, серая плоскость на площадке → архивировать!), `V41 :: Rear06 wall with actual openings` (пустой слот 1 `None` → pop), и `12` дверных мешей подъездов 1–6 (пустой слот 1 `None` → pop). В `export_unified_v41_to_unity.py` перевести `fallback_assigned > 0` в hard `RuntimeError` + `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`.
- **Критическая ловушка нормалей земли перед снятием `_Cull = 0`:** 4 наземных OSM-меша (`District Grass` 102, `District Asphalt` 2658, `District Paving` 6179, `District Ground` 45) имеют грани с `normal.z < 0`! Сначала переворачиваем все `normal.z < 0` вверх (`down == 0 && up > 0`) в `.blend`, и только затем удаляем `mat.SetFloat("_Cull", 0)` на видимых материалах земли в `UnifiedDistrictV41Build.cs` (оставляя 2-сторонность только на `*_Collision.asset`).
- **Безопасный Umbra + LOD листвы + Probes на 7.71 GB RAM:**
  - Разделить `OccluderStatic` (непрозрачные здания/гаражи/стены/4с2) и `OccludeeStatic`-only (стёкла, заборы, сетки, `District Frame`, `CC0 :: *`, `Season_*`, земля/вода). Для `Season_*` — **строго `OccludeeStatic`** (без `BatchingStatic` и без `MeshCollider` → `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`).
  - Добавить `OcclusionArea` (`isViewVolume = true`, центр `Map(0, 20, 16)`, размер `(240, 36, 260)`) вокруг `F1–F8`.
  - Вызвать `StaticOcclusionCulling.Compute()` (`smallestOccluder=2.0, smallestHole=0.25, backfaceThreshold=100`) **ПОСЛЕ первого `SaveScene`** и повторно сохранить сцену; проверить `umbraDataSize > 0` и `camera.useOcclusionCulling = true`.
  - Прикрепить distance-culling `LODGroup` (без `UnityMeshSimplifier`) на каждый из `122` узлов `Season_Summer_Foliage` (`lod_groups` `41 → 163+`).
  - Настроить 2 существующих `ReflectionProbes` (`farClip=160, shadowDistance=0`, `IndividualFaces` в сохранённой сцене и при runtime `F9`/`F10`) и добавить `District LightProbeGroup` (~40 зондов по `F1–F8`, без `Lightmapping.Bake()`).

---

## Согласованный порядок исполнения Sprint 18 (`8 SP`, 1 экспорт + 1 сборка Unity)
1. `S18-01 YARD-022` (`2 SP`, Blender)
2. `S18-02 H4-010D` (`3 SP`, Blender)
3. `S18-03 PERF-002` (`3 SP`, Blender cleanup + `export_unified_v41_to_unity.py` + `UnifiedDistrictV41Build.cs` / `SeasonController.cs` / `SeasonNightGlowController.cs`)
4. Единый экспорт FBX + единая сборка Unity 6 URP (`Berezhki.exe` + Umbra bake) + визуальная проверка свежих PNG глазами.
