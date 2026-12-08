# PLAN_AND_RESULT_VIS004 — Фикс белых «парусов» крон берёз Sapling, дотегирование кустов Season_Summer_Foliage (без туи) и разведение 3 общих материалов Sprint 14

- **Backlog ID / Sprint ID:** `VIS-004` / `S15-01` (`2 SP`, High — Blocker Зимы)
- **Дата старта:** `08.12.2026`
- **Роли RACI:**
  - **Responsible:** Technical Artist / Unity Export Engineer (`game-unity-export`, `dorogomilovo-reconstruction`)
  - **Accountable:** Scrum Master
  - **Consulted:** Landscape Architect & QA Lead (Агент 5 PBR)
  - **Informed:** Пользователь (Product Owner)

## Цель (Goal)
1. Полностью устранить гигантские белые треугольные «паруса» в кронах берёз (`House4 Birch.009` и остальных 16 Sapling-деревьях), возникающие при `DECIMATE (COLLAPSE, ratio=0.10)` в `Tools/export_unified_v41_to_unity.py`.
2. Закрыть пробел `SEASON-001`: распространить префикс `Season_Summer_Foliage :: ` на все листопадные кусты (`CC0 :: Shrub*`, `YARD017 :: Courtyard Low Shrub`, `YARD016 :: Mural Flowerbed Shrub`, меши с материалом `Leaves`), строго **исключив** вечнозелёную тую (`YARD017 :: Conical Thuja Foliage`), сохранив при этом децимацию `CC0 :: Shrub` (`ratio=0.035`).
3. Развести 3 опасных общих материала Sprint 14 в `DorogomilovoUnified.blend` (`Face2 Canopy Roof` отдельно от `Dark Steel Trim`, `Gate Housing Cap Roof` отдельно от `Gate Housing Frame`, `Wicket Lock Box` отдельно от `Cast Iron Manhole`), чтобы зимний swap `SEASON-002` не белил вертикальные рамы и провода.

## План действий (Action Plan)
1. Создать бэкап `DorogomilovoUnified.blend` с SHA-256 в `Evidence/Sprint15_Wave1/before/`.
2. Провести диагностику крон Sapling и списка листопадных кустов/туи в `DorogomilovoUnified.blend` (read-only Blender).
3. Обновить `Tools/export_unified_v41_to_unity.py`:
   - поднять `bark_ratio` с `0.10` до `0.30` (и подобрать `bmesh`-фильтр парусных граней ветвей выше ствола);
   - добавить жёсткий инвариант `VIS004_BARK_SAIL_AUDIT_PASS` (`max_sail_faces=0`);
   - расширить `Season_Summer_Foliage :: ` на листопадные кусты/икосферы/листья, исключив `Thuja`, сохранив `CC0 :: Shrub` децимацию.
4. Развести 3 общих материала Sprint 14 в `DorogomilovoUnified.blend` (и обновить `Tools/build_sprint14_ref066_courtyard_blender.py` для воспроизводимости).
5. Прогнать экспорт FBX + PBR manifest v2, пересобрать Unity 6 URP (`Berezhki.exe`), сверить логи (`VIS004_BARK_SAIL_AUDIT_PASS`, `SEASON_GUARD_AUDIT_PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS`, `WALKABILITY_AUDIT_PASS`) и просмотреть свежий рендер `unity-yard029-a07-green-garage.png` глазами.

## Критерии приёмки (DoD)
- `VIS004_BARK_SAIL_AUDIT_PASS` (`sail_faces_remaining = 0`).
- `0` белых треугольных «парусов» в кроне `House4 Birch.009` и остальных берёз на свежем рендере Unity URP.
- Все листопадные кусты/цветники помечены `Season_Summer_Foliage :: `, вечнозелёная туя остаётся в `STATIC` (без `Season_Summer_Foliage`), `SEASON_GUARD_AUDIT_PASS` (`batched=0`, `colliders=0`).
- В `manifest.json` присутствуют раздельные материалы `YARD029 :: Face2 Canopy Roof`, `YARD031 :: Gate Housing Cap Roof`, `YARD031 :: Wicket Lock Box`.
- Code Review (`Senior Code Reviewer`) проведён, замечаний Blocker/Major нет.

## Фактический результат (Result)
- **Статус:** `done` (`08.12.2026`, `technical_verification: PASS`, Code Review: `0 Blocker/Major`).
- Найдены и устранены **обе** первопричины белых треугольных «парусов» крон берёз:
  1. В `Tools/export_unified_v41_to_unity.py` (`split_and_decimate_sapling`): `bark_ratio = 0.45` + scale-invariant `bmesh`-фильтр парусных граней → `VIS004_BARK_SAIL_PRUNED mesh=tree.001 pruned=133 remaining=0`, `mesh=tree pruned=12 remaining=0`.
  2. В `Assets/Game/Editor/UnifiedDistrictV41Build.cs`: отключён `EnableSmartLink = false` и включён `PreserveBorderEdges = true` в `UnityMeshSimplifier` + мягкие пороги LOD для коры деревьев.
- Закрыт пробел `SEASON-001`: `VIS004_SEASONAL_SHRUB_SPLITS count=2` (`YARD016` / `YARD017` кусты отделены от цоколя/дорожек/вечнозелёной туи), `CC0 :: Shrub*` и `Icosphere.* (Leaves)` переведены в `Season_Summer_Foliage` → `SEASON_GUARD_AUDIT_PASS seasonal_nodes=117 batched=0 colliders=0`.
- Разведены 3 общих материала Sprint 14 (`YARD029 :: Face2 Canopy Roof`, `YARD031 :: Gate Housing Cap Roof`, `YARD031 :: Wicket Lock Box` → `251` материал в `manifest.json`).
- Глазами на свежем `Evidence/UnityUnifiedV41/unity-yard029-a07-green-garage.png` подтверждено: `0` белых треугольников в кроне `House4 Birch.009` и остальных берёз; `UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked=15 blocked=0`.
