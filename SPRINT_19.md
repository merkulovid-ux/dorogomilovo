# Sprint 19 — Геодезия набережной, берега Москвы-реки, 6-полосная Бережковская и живой Smoke QA (`8 SP`)

Статус: Закрыт (`08.12.2026`, `8 / 8 SP` реализованы, `carryover = 0 SP`, `WIP = 0`; `REF-068` и `QA-005` → `done`, `ENV-003C` и `ENV-003E` → `needs_review`; проведены `SPRINT_19_REVIEW.md`, `SPRINT_19_RETROSPECTIVE.md`, `FORECAST_UPDATED_AFTER_SPRINT_19`).

## Зачем — Sprint Goal
**Закрыть речной и дорожный фасад Бережковской набережной на уровне архитектурной реконструкции (`REF-068` высотный профиль SI → `ENV-003C` асимметричные гранитные берега Бережковской/Саввинской и Opaque URP-вода Москвы-реки на `Z=-3.80 м` без перевёрнутых нормалей → `ENV-003E` 6-полосная Бережковская наб., полоса «А», «зебра», буферный газон, светофоры и 2 реальных OSM-павильона остановок) и запустить автоматический пост-билдовый runtime smoke-тест живого `Berezhki.exe` в DX11 с проверкой `0` ошибок `Player.log`, 6 рендер-кадров, ворот и работы Umbra Occlusion Culling (`QA-005`).**

## Таймбокс, capacity и управление рисками
- **Период:** `08.12.2026 – 22.12.2026` (`Europe/Moscow`).
- **Capacity:** **`8 SP`** (устойчивая медиана `8.00 SP/цикл`, 14 спринтов подряд `carryover = 0 SP`, все карточки `≤ 3 SP`, stretch `0`).
- **Дисциплина:** `WIP ≤ 1`, единый экспорт FBX + единая сборка Unity 6 URP (`7.71 GB RAM`), `dimension_library.py PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS 16/16`, `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS checked=24 blocked=0`, `PERF002_UMBRA_BAKE`, `SMOKE_QA_PASS` на реальном `Berezhki.exe`.

## Что — Sprint Backlog (`4` карточки, `8 SP`)

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S19-01 | REF-068 | 1 | 18 SI-записей `embankment.*` (`value > 0`) в `References/Dimensions/library.json` + сводка `00_Admin/EMBANKMENT_PROFILE_SURVEY.md` (`Z_water=-3.80 м`, Бережковская парапет `0.95 м`, Саввинская 2 яруса `Z_lower=-2.85 м`), `dimension_library.py PASS` (`PLAN_AND_RESULT_REF068.md`) | done |
| S19-02 | ENV-003C | 3 | Асимметричные берега (`≤ 12 000` треуг., `100% UV0`): сплошной гранитный парапет и чистый 2025 променад Бережковской + ступени моста, 2-уровневая Саввинская наб. с чугунными решётками/сходами/цепями, чистка legacy-частокола, разворот фонтана пл. Европы, Opaque URP-шейдер `Dorogomilovo/MoscowRiverWater` (`Z=-3.80 м`, `_DorogomilovoWinterWeight`, 0 Depth/Opaque deps), 3-й `ReflectionProbe — Moscow River` и `Season_Winter_Snow` (`PLAN_AND_RESULT_ENV003C.md`) | needs_review |
| S19-03 | ENV-003E | 2 | 6-полосная Бережковская наб. (`≤ 6 000` треуг., `100% UV0`, 0 слова `curb`, защита `F7_RiverBaxter`): закрытие провалов грунта/тротуара/ПЧ, разметка полос + полоса «А» + 2 «зебры», буферный газон + вентшахта + 4 люка, 2 Г-светофора + 2 пеш. стойки + знаки + 10 делиниаторов, 2 реальных OSM-павильона остановок с прозрачным стеклом и `Season_Winter_Snow` (`PLAN_AND_RESULT_ENV003E.md`) | needs_review |
| S19-04 | QA-005 | 2 | Автоматический post-build runtime smoke-тест `Berezhki.exe`: `-qa-smoke` в `ReconstructionWalk.cs` (A/B Umbra, `F1/F6/F8/F9/F10`, 3 ворот `InteractiveGate`, 6 PNG + `smoke-result.json`), `Tools/run_berezhki_smoke_qa.py` + `Tools/test_run_berezhki_smoke_qa.py` (`0` ошибок `player.log`, Pillow/NumPy анти-чёрный/анти-маджента анализ, `qa-smoke-receipt.json`, `PLAN_AND_RESULT_QA005.md`) | done |

## Definition of Done
- Бэкап `Evidence/Sprint19/before/DorogomilovoUnified_pre_sprint19.blend`, `dimension_library.py PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS 16/16`, `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS checked=24 blocked=0`, `Berezhki.exe` (`UNITY_EXIT_CODE=0`), `test_run_berezhki_smoke_qa.py PASS`, реальный прогон `Tools/run_berezhki_smoke_qa.py` → **`SMOKE_QA_PASS`**, визуальный осмотр свежих Unity QA- и живых DX11 Smoke-кадров глазами, Senior Code Review PASS, закрытие Sprint 19 и запуск 4-агентного PBR-роя перед Sprint 20.
