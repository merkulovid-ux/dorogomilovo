# PLAN_AND_RESULT — `PERF-002` (Sprint 18, `S18-03`, `3 SP`)

## Цель
Довести техническую чистоту и производительность `DorogomilovoUnified.blend` → Unity 6 URP (`Berezhki.exe`) до производственного стандарта: ликвидировать все `14` fallback-материалов (с жёстким гейтом экспортёра), развернуть инвертированные нормали земли и снять лишний `_Cull = 0` с видимых наземных материалов, безопасно запечь Umbra `StaticOcclusionCulling.Compute()` (`umbraDataSize > 0`), добавить distance-culling `LODGroup` на все `122` узла `Season_Summer_Foliage` и настроить `LightProbeGroup` + `2 ReflectionProbes`.

## RACI и роли
- **Responsible (R):** Technical Artist / Unity URP Performance Engineer
- **Accountable (A):** Scrum Master / QA Lead
- **Consulted (C):** PBR18 Performance Engineer (`PERF-002`), Senior Code Reviewer
- **Informed (I):** Пользователь (`human_acceptance: pending`)

## План действий (до начала реализации)
1. Создать и запустить `Tools/build_sprint18_perf002_cleanup_blender.py`:
   - перенести вспомогательный меш `Playground mapped extent for review` (2 полигона, 0 слотов, 0 UV — серая плоскость на площадке) в скрытую коллекцию `Archive`;
   - удалить пустой материал-слот 1 (`None`) у `V41 :: Rear06 wall with actual openings` и у всех `12` дверных мешей подъездов 1–6 (проверив `0` полигонов на удаляемом слоте);
   - перевернуть все грани с `normal.z < 0` вверх (`bmesh.ops.reverse_faces`) в 4 наземных мешах (`District Grass`, `District Asphalt`, `District Paving`, `District Ground`), подтвердив `down == 0 && up > 0`.
2. Обновить `Tools/export_unified_v41_to_unity.py`:
   - заменить тихий fallback на `Concrete` на жёсткий `RuntimeError` при `missing_mat_meshes`;
   - логировать `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0` и Check #15 (`YARD-022`).
3. Обновить `Assets/Game/Editor/UnifiedDistrictV41Build.cs`, `Assets/Game/Runtime/SeasonController.cs`, `Assets/Game/Runtime/SeasonNightGlowController.cs`:
   - убрать `mat.SetFloat("_Cull", 0)` из `isGroundSurface` (сохраняя 2-сторонность исключительно на `*_Collision.asset`);
   - разделить `OccluderStatic` (непрозрачные здания/гаражи/стены/4с2, `renderQueue < 2450`) и `OccludeeStatic`-only (стёкла, заборы, сетки, `District Frame`, `CC0 :: *`, земля/вода, `Season_*` — строго без `BatchingStatic` и без `MeshCollider`!);
   - добавить `OcclusionArea` (`isViewVolume = true`, центр `Map(0, 20, 16)`, размер `(240, 36, 260)`) вокруг `F1–F8`;
   - добавить 1-уровневый distance-culling `LODGroup` (`CrossFade`) на каждый из `122` узлов `Season_Summer_Foliage` (без `UnityMeshSimplifier` на листве);
   - добавить `District LightProbeGroup` (~40 зондов вдоль `F1–F8`, без `Lightmapping.Bake()`);
   - настроить 2 существующих `ReflectionProbes` (`farClipPlane = 160f`, `shadowDistance = 0f`, `IndividualFaces` в сохранённой сцене и при `F9`/`F10` в Play Mode);
   - выполнить `StaticOcclusionCulling.Compute()` (`smallestOccluder=2.0f, smallestHole=0.25f, backfaceThreshold=100f`) **после первого `SaveScene`** и повторно сохранить сцену; утвердить `umbraDataSize > 0` и `camera.useOcclusionCulling = true`; записать `umbraDataSize`, `lod_groups`, `ground_cull_back = PASS` в `import-result.txt`.
4. Прогнать экспорт FBX + сборку Unity 6 URP + визуальную проверку земли и детской площадки + Senior Code Review.

## Критерии готовности (DoD)
- `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`.
- `umbraDataSize > 0`, `lod_groups >= 163`, `ground_cull_back = PASS`, `reflection_probes = 2`, `light_probes >= 30`.
- `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS checked=23 blocked=0`, `UNITY_EXIT_CODE=0`.
- На свежих PNG земля без дыр/просветов, серая плоскость с детской площадки исчезла, ночной и дневной `ReflectionProbe` корректны.

## Фактический результат
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Скрипты и C#:** `Tools/build_sprint18_perf002_cleanup_blender.py`, `Tools/export_unified_v41_to_unity.py`, `Assets/Game/Editor/UnifiedDistrictV41Build.cs`, `Assets/Game/Runtime/SeasonNightGlowController.cs`.
- **Метрики:** `archived_playground_sheet=True`, `cleaned_none_slots=20`, развёрнуто вверх `8 984` граней земли (`District Grass` 102, `Asphalt` 2658, `Paving` 6179, `Ground` 45; `down=0`), **`EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`** (hard gate), **`ground_cull_back=PASS`**, **`PERF002_UMBRA_BAKE ok=True occAssetBytes=1124184`** (`1.12 MB`, `470` рендереров), `occluders=23`, `occludees=451`, **`lod_groups=163`** (рост с 41 за счёт 122 узлов `Season_Summer_Foliage`), `light_probes=40`, `reflection_probes=2` (`farClip=160, shadowDistance=0, IndividualFaces`), `SEASON_GUARD_AUDIT_PASS seasonal_nodes=126 batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS checked=23 blocked=0`, `Berezhki.exe 312 539 843` байт (`UNITY_EXIT_CODE=0`).
