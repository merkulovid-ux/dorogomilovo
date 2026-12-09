# PLAN AND RESULT — `BUG-004` (`S20-04`, `2 SP`)

## 1. Goal (Цель)
Устранить пересечение водосточных труб с окнами и отливами дома №4 (`DEF-09a`), ликвидировать резкий вертикальный цветовой шов кирпича между секцией `V41` и корпусом `Бережковская набережная 4` (`DEF-09b`), оживить угольно-чёрные окна 1-го этажа (`DEF-09c`) и внедрить обязательные 12 синхронных зимних QA-камер `pbr20_01..12` в Blender и Unity (`DEF-12`).

## 2. Action Plan (План действий)
1. В `DorogomilovoUnified.blend` (`H4010D`): переставить все 7 водосточных труб строго на центры сплошных кирпичных простенков `(-10.48, 8.15, 27.10, 49.34, 77.81, 91.00, 115.70)` с прижимом/хомутами к стене и обходным коленом у панелей Trio, добавить автоматический геометрический `assert` на `0` пересечений с полигонами окон/рам/отливов (в т.ч. в `export_unified_v41_to_unity.py`).
2. Перевести все 7 полигонов `Бережковская набережная 4` со слота `0 (Ochre brick)` на слот `1 (Light brick)` + удалить 3 висящие на глухой стене без окон белые решётки `H4012`.
3. Обновить в `.blend` материалы `Glass dark / Glass / Glass pale` (`Roughness = 0.12–0.18`, `Metallic = 0.18–0.28`), добавить `.gamma` для `isNightWindowMat` в `UnifiedDistrictV41Build.cs:203` и небесный градиент отражения + солнечный блик в `DorogomilovoWindowNightEmission.shader`.
4. Добавить 12 пресетов `pbr20_01..12` (`--show-winter-snow`) в `Tools/render_eye_level_qa.py` и 12 зимних камер `unity-pbr20-01..12.png` в `UnifiedDistrictV41Build.cs` строго **после** `ApplySeason(SeasonKind.Winter)`, отрендерить и осмотреть глазами все 24 кадра.

## 3. Expected Result (DoD)
- Геометрический аудит `DOWNSPOUT_WINDOW_CLEARANCE_PASS` (`0` пересечений), единый `Light brick` без цветового шва на `pbr20_10_v41_full`, отражающие живые окна 1F на `pbr20_06_h4_downspouts`, 12 кадров Blender + 12 зимних кадров Unity просмотрены глазами, живой DX11 `SMOKE_QA_PASS`.

## 4. RACI & Роли
- **Responsible:** Lead Facade Architect & QA Automation Engineer
- **Accountable:** Scrum Master
- **Consulted:** PBR20 House4 Facade Auditor (`5823d00b`), Winter QA Gates Architect (`449dc9f1`), Senior Code Reviewer
- **Informed:** Product Owner / Пользователь


## 5. Actual Result (Фактический результат — 09.12.2026)
- Все 7 водостоков `H4010D` переставлены на сплошные кирпичные простенки (`downspout_window_hits=0`, `H4010D=11 996 <= 12 000` треуг., `V41=342/342` лучей); все 7 полигонов `Бережковская набережная 4` переведены на `Light brick`; удалены 3 висящие решётки 1F; улучшены окна (`Roughness 0.12–0.18`, `.gamma` в `UnifiedDistrictV41Build.cs:203`, небесный рефлекс и specular в `DorogomilovoWindowNightEmission.shader`).
- Внедрены и осмотрены глазами 12 зимних кадров Blender (`pbr20_01..12`) + 12 зимних GPU-кадров Unity (`unity-pbr20-01..12.png`, без `-nographics`) + живой DX11 `SMOKE_QA_PASS`. Статус: `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
