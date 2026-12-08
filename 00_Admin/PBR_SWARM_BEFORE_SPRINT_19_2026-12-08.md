# Межспринтовый 4-агентный PBR-рой перед Sprint 19 (`2026-12-08`)

Перед планированием **Sprint 19** проведён независимый 4-агентный read-only аудит `DorogomilovoUnified.blend` (`SHA-256: CC02E6B1...`), `References/Dimensions/library.json`, `References/OSM/district.osm` & `district-normalized.json`, 2025–2026 панорам и фото набережных (`02`, `03`, `10`, `13`, `14`, `18`, `GP-05`, `20170904_080036.jpg`, `202922/F0001–F0002`), Unity-рендеров и runtime C#-кода (`ReconstructionWalk.cs`, `SeasonController.cs`, `SeasonNightGlowController.cs`, `InteractiveGate.cs`, `UnifiedDistrictV41Build.cs`).

## Состав роя (4 субагента `research`)
1. **PBR19 Riverbank Geodesist (`REF-068`, `1 SP`)** — высотный профиль `Z` берегов Москвы-реки, Бережковской и Саввинской набережных, 18 SI-записей `embankment.*` (`value > 0` под `dimension_library.py`).
2. **PBR19 Embankment Architect (`ENV-003C`, `3 SP`)** — аудит `District Water`, legacy-набережных, Opaque URP-шейдера воды (`Dorogomilovo/MoscowRiverWater`), асимметричных берегов и сезонной/Umbra-совместимости.
3. **PBR19 Roadway Engineer (`ENV-003E`, `2 SP`)** — поперечный профиль 6-полосной Бережковской наб. (полоса «А», «зебра», буферный газон, светофоры, 2 реальных OSM-павильона остановок), жёсткий Z-стек и защита `WALKABILITY_AUDIT_PASS` (`F7_RiverBaxter`).
4. **PBR19 Smoke QA Lead (`QA-005`, `2 SP`)** — пост-билдовый runtime smoke-тест живого `Berezhki.exe` в DX11 (`-qa-smoke`, A/B-проверка Umbra, `F1/F6/F8/F9/F10`, 3 ворот `InteractiveGate`, `Player.log`, Pillow/NumPy анализ 6 PNG).

---

## Критические находки роя, предотвратившие регрессии
1. **`District Water` полностью перевёрнут наизнанку (`normal.z = -1.0`):** `45/45` треугольников Москвы-реки и `19/19` фонтана «Похищение Европы» имели CW-обход, из-за чего при `_Cull = Back` река была невидима! Кроме того, нельзя опускать весь `District Water` целиком (внутри него сидит фонтан пл. Европы на `Z = +0.02`, `S=[349.8,402.4], D=[6.6,59.1]`).
2. **`ReconstructionReviewURP.asset` не включает Depth/Opaque texture (`0`):** шейдер воды `Dorogomilovo/MoscowRiverWater` обязан быть Opaque URP HLSL без `_CameraDepthTexture` / `_CameraOpaqueTexture` и с `FallBack "Universal Render Pipeline/Lit"`.
3. **Узкие ловушки коллайдеров и Umbra (`UnifiedDistrictV41Build.cs`):**
   - слово `"Retaining"` делает меш `OccluderStatic` → запрещено в именах парапетов `ENV-003C` (иначе ложная окклюзия воды в Umbra);
   - слово `"curb"` вешает `MeshCollider` → запрещено в именах `ENV-003E`, потому что точка `F7_RiverBaxter (S=18.0, D=-21.5)` стоит внутри буферного газона!
4. **Реальные OSM-провалы и остановки (`ENV-003E`):** найдены 8.08-м провал `District Ground (-0.15)` между старым газоном и тротуаром, 2.6-м провал тротуара и 0.75-м разрыв посреди 6-полосной ПЧ. Реальные OSM-остановки находятся на `S=157.1, D=-67.22` (видна из `F8`) и `S=-71.4, D=-37.22` (у д. №8).
5. **Критическая особенность `ProjectSettings.asset` для `QA-005`:** `runInBackground = 0` и асинхронная запись `ScreenCapture.CaptureScreenshot` → в `-qa-smoke` обязательны `Application.runInBackground = true`, явный `-force-d3d11`, абсолютный `-qa-smoke-dir` и цикл ожидания flush всех 6 PNG перед `Application.Quit`.
6. **Ограничение `Tools/dimension_library.py`:** все `value > 0` → глубины ниже `Z=0.00` хранятся как положительные перепады (`drop_below_upper_sidewalk = 3.80`, `lower_tier_drop_below_upper = 2.85`, `lower_tier_freeboard_above_water = 0.95`).

## Согласованный порядок исполнения Sprint 19 (`8 SP`, 1 экспорт + 1 сборка Unity + живой Smoke QA)
1. `S19-01 REF-068` (`1 SP`): 18 записей в `References/Dimensions/library.json` + `00_Admin/EMBANKMENT_PROFILE_SURVEY.md` + `dimension_library.py PASS`.
2. `S19-02 ENV-003C` (`3 SP`): `Tools/build_sprint19_env003c_embankment_blender.py` + `DorogomilovoMoscowRiverWater.shader` + `SeasonController.cs` (`_DorogomilovoWinterWeight`) + `UnifiedDistrictV41Build.cs` (`ReflectionProbe — Moscow River` + коллайдер променада/парапета + `ENV003C_Promenade` walk check).
3. `S19-03 ENV-003E` (`2 SP`): `Tools/build_sprint19_env003e_roadway_blender.py` (6 полос, «А», «зебра», буферный газон, 2 Г-светофора, знаки, 10 делиниаторов, 2 OSM-остановки, `Season_Winter_Snow`).
4. `S19-04 QA-005` (`2 SP`): `-qa-smoke` в `ReconstructionWalk.cs` + `Tools/run_berezhki_smoke_qa.py` + `Tools/test_run_berezhki_smoke_qa.py`.
5. Единый экспорт FBX (`COURTYARD_PROPORTIONS_AUDIT 16/16`, `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`) → единая сборка Unity 6 URP (`Berezhki.exe` + Umbra) → **реальный пост-билдовый запуск `Tools/run_berezhki_smoke_qa.py` (`Berezhki.exe -qa-smoke`)** + осмотр всех свежих PNG глазами!
