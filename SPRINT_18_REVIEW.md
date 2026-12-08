# Sprint 18 Review — Северный периметр, верхний дворовой фасад дома №4 и оптимизация URP (`2026-12-08`)

## 1. Итоги обязательств (Committed `8 SP`, Implemented `8 SP`, Carryover `0 SP`)
- **Период:** `2026-12-08` (автономный цикл по правилам `AGENTS.md` / `TEAM_RULES.md`)
- **Исходный бэкап `.blend`:** `Evidence/Sprint18/before/DorogomilovoUnified_pre_sprint18.blend` (`SHA-256: A4D389406D3733C06D26C5277A5A6ADBAFD0704FA9D599BFA700F69D94853C2C`)
- **Итоговый `.blend`:** `ArtSource/Blender/District/DorogomilovoUnified.blend` (`SHA-256: CC02E6B1C96ABC8DDE22F8747967180DE90E63D4EE2F620FF7254E318B71C16B`)
- **Итоговый билд:** `Builds/DistrictUnifiedV41/Berezhki.exe` (`312 539 843` байт, `0` ошибок, `UNITY_EXIT_CODE=0`)

| Sprint ID | Backlog ID | SP | Technical Verification | AI Review | Human Acceptance | Release Decision |
|---|---|---:|---|---|---|---|
| `S18-01` | `YARD-022` | 2 | **PASS** (`COURTYARD_PROPORTIONS_AUDIT 15/15`, `6 390` треуг. `ENV003B`, `99` граней северных стен удалено, `132` грани 2F балкона удалено, `30` граней конуса туи удалено при сохранении `YARD036`, оверлап `0.73 м` срезан) | PASS (рендеры осмотрены глазами) | `pending` (`needs_review`) | `dev_build_verified` |
| `S18-02` | `H4-010D` | 3 | **PASS** (`11 648` треуг. `≤ 12 000`, `342/342` луча `V41` без блокеров, `0` ложных ночных окон на чердаке/балконах, `0` зимнего побеления козырьков 8F, `0` `MeshCollider` на тонких прутьях) | PASS (день/зима/вечер осмотрены глазами) | `pending` (`needs_review`) | `dev_build_verified` |
| `S18-03` | `PERF-002` | 3 | **PASS** (`EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`, `8 984` граней земли развёрнуты вверх, `ground_cull_back=PASS`, Umbra `OcclusionCullingData.asset = 1 124 184` байт, `occluders=23`, `occludees=451`, `lod_groups=163`, `light_probes=40`, `reflection_probes=2`, `SEASON_GUARD 126/0/0`, `WALKABILITY 23/23`) | PASS (Senior Code Review + рендеры) | `pending` (`needs_review`) | `dev_build_verified` |

*Примечание:* `REF-067` (скос `1.28°` и `0.73 м` оверлап ротонды с газоном `YARD017`) полностью поглощена и закрыта без двойного подсчёта SP (`YARD-035` + `YARD-022`).

## 2. Инструментальные гейты и Senior Code Review
- `COURTYARD_PROPORTIONS_AUDIT_PASS checks=15 errors=[]` (включая новый Check #15 `YARD-022` & `H4-010D`)
- `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0` (жёсткий гейт вместо тихого `Concrete` fallback!)
- `VIS004_BARK_SAIL_PRUNED remaining=0` (`tree.001` и `tree`)
- `H4010D_V41_APERTURE_CHECK`: `aperture_count=38, total_rays=342, wall_blocked_apertures={}, scene_wall_blockers={}`
- `EXPORT_UV_AUDIT yard_missing_uv=[]`
- `SEASON_GUARD_AUDIT_PASS seasonal_nodes=126 batched=0 colliders=0`
- `THIN_COLLIDER_AUDIT`: `3/3`
- `WALKABILITY_AUDIT_PASS checked=23 blocked=0`
- `PERF002_UMBRA_BAKE`: `ok=True`, `occAssetBytes=1124184`, `occluders=23`, `occludees=451`, `lod_groups=163`, `light_probes=40`, `reflection_probes=2`, `ground_cull_back=PASS`
- **Senior Code Review (`roles/7_senior_code_reviewer.md`):** `py_compile` = `0` ошибок (4 Python-скрипта), C# компиляция и сборка Unity 6 = `0` ошибок, `node --test Tools/test_github_project_sync.mjs` = `1/1 PASS`, `Blocker = 0`, `Major = 0`. Вердикт: **APPROVED**.
- **OmniRoute:** `not_run` (ограничение локального TLS-прокси хоста `UNABLE_TO_VERIFY_LEAF_SIGNATURE` на внешнем AI Horde; обход SSL запрещён правилами).

## 3. Просмотренные свежие Unity 6 URP рендеры
- `Evidence/UnityUnifiedV41/unity-env003b-2a-rotunda.png` — серый 1.80-м барьер полностью исчез, `2А` в светло-песочном кирпиче с замкнутыми 10-клиновыми арками, дентикулами, бордовыми радиальными переплётами, 3 белыми наличниками и ЮВ-водостоком; тёмно-серая бетонная ротонда с цоколем и коническим карнизом; тёмно-синий ступенчатый забор встык к `YARD035`.
- `Evidence/UnityUnifiedV41/unity-h4010b-north-gable.png` — 1 тёмный балкон слева, чистое застеклённое окно 2F справа, `2+1` белых кондиционера, аккуратный СВ-стык витрины.
- `Evidence/UnityUnifiedV41/unity-s16-winter-day-courtyard.png`, `unity-s16-summer-day-courtyard.png`, `unity-s16-winter-evening-courtyard.png` — 2-ярусные пожарные галереи 7–8 эт., тёмные пристенные лестницы со 2-го этажа, графитовые балконы с боковыми решётками и козырьками 8F, вертикальные водостоки, отсутствие дыр в земле при `_Cull = Back` и отсутствие ложного свечения чердачных продухов/балконов вечером.
- `Evidence/UnityUnifiedV41/unity-s17-4s2-winter.png` — старый конус-дубль туи слева от `4с2` удалён, реальная туя `YARD036` на аллее `A-08` сохранена.
- `Evidence/UnityUnifiedV41/unity-yard010b-playgrounds.png` — серая плоскость `Playground mapped extent for review` исчезла, чистый газон.

## 4. Симулированный Sprint Review — обратная связь 4 персон *(явно промаркировано как СИМУЛИРОВАННАЯ)*
- **Екатерина (местная жительница, симулировано):** *«Наконец-то северный двор стал настоящим! Убрали жуткую серую стену перед `2А`, ротонда перестала быть белой бутафорией и стала ровно той тёмно-бетонной башней с конической крышей, которую я вижу каждый день. И на нашем доме появились те самые 2-ярусные пожарные переходы наверху и нормальные графитовые балконы. Жду теперь настоящую гранитную набережную и Москву-реку!»*
- **Алексей (архитектор-реставратор, симулировано):** *«Прямое попадание в `093639/F0002–F0003` и `094208/F0007–F0012`: замкнутые 6-гранные клинья руста 5 арок `2А` решили проблему отсечения левой половины, дентикулы под карнизом и бордовые радиальные переплёты читаются с первого взгляда. На доме №4 особенно радует сохранение `342/342` лучей `V41` и разделение `Balcony Cold Glass` / `Attic Vent Dark` от жилой ночной эмиссии. Замечание на будущее: в `H4-010C` нужно с такой же точностью проработать верхние этажи речного фасада.»*
- **Мария (Unity Tech Artist / Performance, симулировано):** *«Отличный инженерный спринт: жёсткий гейт `fallback_assigned=0`, разворот `8 984` граней земли перед снятием `_Cull = 0` (и ноль дыр на рендерах!), `lod_groups` вырос с `41` до `163`, и реальный Umbra `OcclusionCullingData.asset` (`1.12 MB`, `470` рендереров) запёкся без перерасхода RAM. Важно в Sprint 19 добавить живой smoke-тест `QA-005` для проверки `Berezhki.exe` в рантайме с включённым Umbra.»*
- **Иван (Product Owner / QA, симулировано):** *«14-й спринт подряд с `carryover = 0 SP`. 4-агентный PBR-рой перед спринтом буквально спас нас от 3 скрытых ловушек (активный клон `YARD010B`, отсутствие стекла за правым 2F балконом и перевёрнутые нормали земли). Рекомендую в Sprint 19 взять блок набережной и авто-QA (`REF-068` + `ENV-003C` + `ENV-003E` + `QA-005` = `8 SP`), предварительно запустив 4-агентный PBR-рой.»*
