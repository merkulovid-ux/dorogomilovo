# Исследование open-source решений на GitHub для снижения нагрузки в DorogomilovoUnity (30.11.2026)

## 1. Профилирование текущей сцены `DorogomilovoUnified.blend` (фактические замеры)

Всего в экспортируемой сцене: **`5 465 724` треугольников**, **`1 815` мешей**, **`1 526` `MeshCollider`ов**, **`107` материалов**.

| Источник | Треугольники | Доля | Объектов | Корневая причина тормозов |
|---|---:|---:|---:|---|
| `House4 vegetation — Sapling templates` | `2 897 032` | **53.0%** | 17 | Каждый `House4 Maple` = **`294 724` треуг.** (уровень кинорендера, нет LOD / Billboard) |
| `Assets — Poly Haven CC0` | `1 890 672` | **34.6%** | 36 | Каждый куст `CC0 :: Shrub` = **`156 012` треуг.** × 10 шт (`1.56 млн` на одни кусты) |
| `Collection` (район 800 м) | `507 164` | **9.3%** | 189 | `District Frame` = `248 362` треуг., нет Occlusion Culling / Static Batching |
| Весь дом №4 + все 6 подъездов + V41 | `~150 000` | **2.7%** | `~1 500` | Мало полигонов, но `~1 500` отдельных `MeshRenderer` и `MeshCollider` (удар по CPU / Draw Calls) |

> **Ключевой вывод:** **87.6% полигонов** дают всего 17 деревьев и 10 кустов, а **~83% Draw Calls и коллайдеров** — несклеенные мелкие детали фасада и подъездов без Static Batching / GPU Resident Drawer / LOD.

---

## 2. Лучшие бесплатные open-source решения с GitHub (MIT / встроенные в Unity 6)

| Инструмент / Репозиторий | Лицензия | Где работает | Что решает в нашем проекте |
|---|---|---|---|
| **[Whinarn/UnityMeshSimplifier](https://github.com/Whinarn/UnityMeshSimplifier)** | **MIT** | Unity 6 URP (C#) | Автоматическая генерация `LODGroup` (LOD0/LOD1/LOD2/Culled) на основе Fast Quadric Mesh Simplification — моментально режет нагрузку на деревья, кусты, машины и соседние здания по дистанции |
| **[RamType0/Meshia.MeshSimplification](https://github.com/RamType0/Meshia.MeshSimplification)** | **MIT** | Unity 6 (Burst + Jobs) | Многопоточная Burst-ускоренная децимация мешей в Unity — в разы быстрее обычного C# для пакетного создания LOD для сотен объектов |
| **[zeux/meshoptimizer](https://github.com/zeux/meshoptimizer)** (`gltfpack`) | **MIT** | CLI / Blender→Unity | Индустриальный стандарт децимации с сохранением UV-швов и оптимизацией вершинного кеша GPU; позволяет сжимать высокополигональные CC0-модели (`shrub_01`, `covered_car`, `street_lamp_01`) до игрового бюджета ещё до экспорта |
| **Unity 6 Native: GPU Resident Drawer + GPU Occlusion Culling** (встроено в URP 17) | Бесплатно (Unity 6) | Unity 6 URP | Переносит батчинг и отсечение невидимых объектов (за домом №4, двором и соседними зданиями) целиком на GPU; критично для `1 815` объектов |
| **[Unity-Technologies/com.unity.virtualmesh](https://github.com/Unity-Technologies/com.unity.virtualmesh)** | Unity Open Package | Unity 6 URP | Кластерный LOD и двухпроходный GPU Occlusion Culling на уровне треугольников (аналог Nanite для статической архитектуры) |
| **[mkrebser/GPUInstance](https://github.com/mkrebser/GPUInstance)** / **[Milk-Drinker01/Milk_Instancer01](https://github.com/Milk-Drinker01/Milk_Instancer01)** | Open Source | Unity URP (Compute) | `DrawMeshInstancedIndirect` с Hi-Z occlusion culling для растительности (деревья, кусты, трава) и повторяющихся пропсов |
| **[manaporkun/Automatic-LOD-Generator](https://github.com/manaporkun/Automatic-LOD-Generator)** | **MIT** | Unity Editor | Удобная обёртка над `UnityMeshSimplifier` с пресетами пакетной генерации `LODGroup` |

---

## 3. Рекомендуемый план ускорения `Berezhki.exe` в 5–10× (без потери качества дома №4)

1. **Этап 1 — Децимация растительности и Poly Haven CC0 в Blender (`-80%` треугольников, с `5.46 млн` до `< 800 тыс.`):**
   - В `Tools/export_unified_v41_to_unity.py` (или `apply_sprint6_blender_updates.py` с сохранением исходного `.blend`) прогнать `Decimate` / `meshoptimizer` на `CC0 :: Shrub` (`156k` → `~3–5k`), `House4 Maple` (`295k` → `~15–25k` + LOD-уровни) и прочие CC0-модели.
2. **Этап 2 — Объединение статики по материалу и очистка лишних коллайдеров (`-85%` Draw Calls и физики):**
   - В `export_unified_v41_to_unity.py` / `UnifiedDistrictV41Build.cs`:
     - Выставить `StaticEditorFlags.BatchingStatic | OccluderStatic | OccludeeStatic` на всю неподвижную архитектуру.
     - Включить **Unity 6 GPU Resident Drawer** + **GPU Occlusion Culling** + **SRP Batcher** в `ReconstructionReviewURP.asset` и `DistrictURP.asset`.
     - Объединять мелкие статические детали одного материала внутри каждого подъезда/секции (например, 188 ступенек лестницы → 1 меш, 36 болтов → 1 меш) — без потери визуальной точности!
     - Не навешивать `MeshCollider` на декоративные мелочи (рамы окон, кондиционеры, болты, урны, камеры, кусты, фонари выше 2.5 м) — оставить простые `BoxCollider` / коллайдеры только там, куда может дойти игрок (`1526` → `< 120` коллайдеров!).
3. **Этап 3 — Подключение `Whinarn/UnityMeshSimplifier` (MIT) через UPM Git URL:**
   - Автоматическая генерация 3 уровней `LODGroup` (LOD0 100%, LOD1 35%, LOD2 12%, Culled на дальней дистанции) для всех зданий квартала, деревьев и CC0-пропсов прямо в `UnifiedDistrictV41Build.cs`.
