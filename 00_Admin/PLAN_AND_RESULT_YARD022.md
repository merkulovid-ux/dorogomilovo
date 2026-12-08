# PLAN_AND_RESULT — `YARD-022` (Sprint 18, `S18-01`, `2 SP`)

## Цель
Полностью очистить северный периметр и северный торец дома №4 от legacy-артефактов (1.80-м серых барьеров в `YARD010B` и `House4 courtyard`, дубля правого 2F балкона, конуса-дубля туи у Балерин, `0.73 м` оверлапа газона `YARD017` с ротондой), а также перекалибровать корпус `2А`, 8-гранную ротонду и западный синий забор по 4K-кадрам `UserVideo20261204/093639/F0001–F0004` и `182941/F0001–F0003` без дублирования уже реализованных `YARD-035` и `ENV-003G`.

## RACI и роли
- **Responsible (R):** 3D Environment Artist / Courtyard Builder (Blender 5.2.3 LTS)
- **Accountable (A):** Scrum Master / QA Lead
- **Consulted (C):** PBR18 Courtyard & North Cleaner, Geodesist (`courtyard_frame.py`), Senior Code Reviewer
- **Informed (I):** Пользователь (визуальная приёмка `human_acceptance: pending`)

## План действий (до начала реализации, после `grill-me` по 4K-кадрам)
1. Сохранить бэкап `Evidence/Sprint18/before/DorogomilovoUnified_pre_sprint18.blend` + SHA-256.
2. Создать и запустить идемпотентный скрипт `Tools/build_sprint18_yard022_north_cleanup_blender.py`:
   - удалить грани `S_centroid > 50` (включая `Z=0` донные крышки) в `YARD010B :: OSM boundary walls` и `House4 courtyard — Concrete`;
   - удалить `131` грань правого 2F балкона (`Z < 7.2`) на северном торце дома №4 (`Brown frame`, `Concrete`, `Glass dark`, `Frame`), добавить стекло+отлив правого окна 2F, `2+1` белых кондиционера и подрезать СВ-возврат витрины до `D=[-12.68, -9.20]` в `H4010B :: North Gable Balcony & ACs`;
   - удалить строго `30` граней материала `YARD017 :: Conical Thuja Foliage` внутри `YARD017 :: Footpath, Thuja, Birch Curb & South Backboard` (не трогая тую `YARD036`);
   - поджать северную секцию `YARD017 :: Courtyard Central Lawn` (`S > 70, D > 37.0`) с `D=38.50` на `D=36.85`;
   - сгенерировать текстуры светло-песочного кирпича `ENV003B_2A_SandBrick_BaseColor.png` + `_Normal.png`, пересобрать `ENV003B :: Building 2A Shell` (песочный кирпич, бордово-коричневый цоколь, без дубля подпорной стенки `D=38.2`), `ENV003B :: Building 2A Arches & Trim` (5×10 замкнутых 6-гранных клиньев руста, тёмно-бордовые радиальные переплёты, белый ряд дентикул, 3 белых рустованных наличника, ЮВ-водосток) и `ENV003B :: Rotunda Shell` (тёмно-серый бетон, цоколь `Z=0..1.25`, тёмные жалюзи, конический карниз `Z=4.15..4.95`, тёмно-синий ступенчатый забор `D=36.89, S=[90.50, 124.80]` встык с `YARD035`).
3. Добавить Check #15 (`YARD-022`) в `Tools/export_unified_v41_to_unity.py`.
4. Провести единый экспорт, сборку Unity 6 URP и визуальную проверку свежих PNG.

## Критерии готовности (DoD)
- `COURTYARD_PROPORTIONS_AUDIT_PASS` (включая Check #15 `YARD-022`), `EXPORT_UV_AUDIT yard_missing_uv=[]`, `WALKABILITY_AUDIT_PASS checked=23 blocked=0`, `UNITY_EXIT_CODE=0`.
- Бюджет новых/обновлённых мешей `ENV003B` `≤ 15 000` треуг. (цель `≤ 7 000`).
- На свежих рендерах `unity-env003b-2a-rotunda.png`, `unity-h4010b-north-gable.png`, `unity-s17-4s2-winter.png` нет серых 1.80-м барьеров, нет 2-го балкона справа, нет конуса-дубля слева от 4с2, `2А` светло-песочный с замкнутыми арками и дентикулами, ротонда из тёмно-серого бетона.

## Фактический результат
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Скрипт:** `Tools/build_sprint18_yard022_north_cleanup_blender.py` (`py_compile` PASS).
- **Метрики:** удалено `38` граней северных 1.80-м стен в `YARD010B :: OSM boundary walls` + `61` грань в `House4 courtyard — Concrete`; удалено `132` грани лишнего правого 2F балкона на северном торце дома №4 (сохранён 3F отлив, добавлены стекло+отлив 2F, `2+1` AC и подрезан СВ-возврат в `H4010B`, `240` треуг.); удалено `30` граней конуса-дубля туи в `YARD017` при сохранении `12` граней реальной туи `YARD036`; северный край газона `YARD017` поджат до `D=36.85` (закрыт оверлап `0.73 м` `REF-067`); перекалиброваны `ENV003B` (`2А`, ротонда, синий ступенчатый забор до `YARD035`) в `6 390` треуг. (`≤ 15 000`).
- **Верификация:** `COURTYARD_PROPORTIONS_AUDIT_PASS checks=15 errors=[]`, `WALKABILITY_AUDIT_PASS checked=23 blocked=0`, свежие PNG (`unity-env003b-2a-rotunda.png`, `unity-h4010b-north-gable.png`, `unity-s17-4s2-winter.png`) осмотрены глазами.
