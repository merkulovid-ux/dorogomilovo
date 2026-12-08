# PLAN_AND_RESULT — `ENV-003C` (Sprint 19, `S19-02`, `3 SP`)

## Цель
Воссоздать асимметричные берега Москвы-реки по 2025–2026 панорамам и высотному профилю `REF-068` (`Z_water = -3.80 м`): сплошной гранитный парапет и чистый променад Бережковской наб. со ступенями у западного устоя моста, 2-уровневую Саввинскую наб. с чугунной овальной решёткой, гранитными сходами, кнехтами и цепями, а также живую Opaque URP-воду Москвы-реки без перевёрнутых нормалей и без мадженты.

## RACI и роли
- **Responsible (R):** Embankment 3D Architect & URP Shader Engineer
- **Accountable (A):** Scrum Master / QA Lead
- **Consulted (C):** PBR19 Embankment Architect (`ENV-003C`), PBR19 Riverbank Geodesist (`REF-068`), Senior Code Reviewer
- **Informed (I):** Пользователь (`human_acceptance: pending`)

## План действий
1. Создать `Tools/build_sprint19_env003c_embankment_blender.py` (`≤ 12 000` треуг., `100% UV0`, без слова `Retaining` в именах):
   - сгенерировать карты `ENV003C_Granite_Ashlar_*.png`, `ENV003C_RiverWater_Normal.png`, `ENV003C_Savvinskaya_Railing_Alpha.png`;
   - удалить старую перевёрнутую реку из `District Water` (`Z < -0.5`), развернуть вверх (`+Z`) 19 полигонов фонтана пл. Европы (`Z = +0.02`);
   - хирургически удалить ошибочный legacy-частокол/откос из `District Pale stone`, `District White stone`, `District Metal` строго по 2D-маске берега (`<= 2.6 м`, `Z ∈ [-2.1, +1.35]`);
   - построить `ENV003C :: Moscow River Water` (`Z = -3.80 м`, `assert all(n.z > 0.99)`), `ENV003C :: Berezhkovskaya Promenade Asphalt & Curb` (`Z = +0.06`), `ENV003C :: Berezhkovskaya Granite Wall & Parapet` (`Z = -4.60..+1.01`, тумбы шаг `12 м`), `ENV003C :: Berezhkovskaya Bridge Granite Stairs`, `ENV003C :: Savvinskaya Granite Levels & Stairs` (`Z_lower = -2.85`), `ENV003C :: Savvinskaya Cast Iron Railings & Chains` (без `MeshCollider`), `Season_Winter_Snow :: ENV003C :: Parapet Snow & Ice Rim`.
2. Создать `Assets/Game/Art/Seasons/Shaders/DorogomilovoMoscowRiverWater.shader` (Opaque URP, 2-слойный скролл normal-map, Schlick Fresnel, `GlossyEnvironmentReflection`, `_DorogomilovoWinterWeight`, `FallBack "Universal Render Pipeline/Lit"`, 0 Depth/Opaque deps).
3. Подключить в `SeasonController.cs` глобальный `_DorogomilovoWinterWeight`, а в `UnifiedDistrictV41Build.cs` — назначение шейдера воды на `ENV003C :: Moscow River Water`, 3-й `ReflectionProbe — Moscow River`, коллайдеры променада/ступеней/парапета и контрольную точку `ENV003C_Promenade` в `WALKABILITY_AUDIT` (`24/24`).
4. Добавить Check #16 (`ENV-003C` & `ENV-003E`) в `Tools/export_unified_v41_to_unity.py`.

## Критерии готовности (DoD)
- Бюджет `ENV003C ≤ 12 000` треуг., `100% UV0`, `assert normal.z > 0.99` на воде/променаде/фонтане.
- `COURTYARD_PROPORTIONS_AUDIT_PASS 16/16`, `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS checked=24 blocked=0`.
- На свежих рендерах `unity-env003h-europe-sq.png` и `unity-env003c-embankment.png` видна живая река при `_Cull = Back`, сплошной гранитный парапет Бережковской и 2-уровневая Саввинская наб.

## Фактический результат
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Сделано:** `Tools/build_sprint19_env003c_embankment_blender.py` (`4 672` треуг. `≤ 12 000`), `Assets/Game/Art/Seasons/Shaders/DorogomilovoMoscowRiverWater.shader`, обновления `SeasonController.cs` (`_DorogomilovoWinterWeight`) и `UnifiedDistrictV41Build.cs` (3-й `ReflectionProbe — Moscow River`, коллайдеры променада/парапета, точка `ENV003C_Promenade`). Удалены `45` перевёрнутых речных граней и развёрнуты вверх `19` граней фонтана пл. Европы; вычищены legacy-частокол и откосы (`9 095` граней); построены русло `Z=-3.80 м` (`normal.z > 0.99`), сплошной гранитный парапет и променад Бережковской, 2-уровневая Саввинская наб. (`Z_lower=-2.85 м`, овальные решётки, 3 схода, цепи) и зимний слой `Season_Winter_Snow`.
- **Верификация:** `COURTYARD_PROPORTIONS_AUDIT_PASS 16/16`, `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`, `SEASON_GUARD 128/0/0`, `WALKABILITY 24/24`, свежие `unity-s19-embankment-winter.png` и `unity-s19-embankment-summer.png` осмотрены глазами.
