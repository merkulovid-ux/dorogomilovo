# PLAN AND RESULT — `H4-010C` (`S22-03`, `3 SP`)

## 1. Goal (Цель)
Завершить архитектурную детализацию 2–8 этажей речного фасада дома №4 (`D = -12.70`) в `DorogomilovoUnified.blend` по фото `Yandex/22, 24, 25`: сквозные кирпичные пилоны `1|2–3|4` в 3 группах `4/2/4/2/4`, контрастные балконы с `Balcony Cold Glass`, замена устаревшего `Corner blue parapet`, речной карниз строго над `Roofline LED` + чердачные продухи, 7 водостоков на простенках, 2F решётки/тарелка и 26 кондиционеров (`<= 12 000` треуг.).

## 2. Action Plan (План действий)
1. Создать `Tools/build_sprint22_h4010c_river_facade_blender.py` в каноническом базисе `Tools/courtyard_frame.py` (`D <= -12.67`, `Z >= 3.98` — нулевой риск для `V41` и `WALKABILITY_AUDIT`).
2. Хирургически очистить `House4 facade — Corner blue parapet` (`S ∈ [113.31, 115.71]`) и собрать коллекцию `H4010C :: River Upper Facade` (2 объединённых меша: `H4010C :: River Piers, Balconies & Cornice` и `H4010C :: River 2F Mezzanine, Downspouts & HVAC`) с жёстким ассертом `total_tris <= 12000`, `UV0` 100%, `0` попаданий водостоков/кондиционеров в окна и `V41 342/342`.
3. Добавить 2 речных GPU QA-ракурса (`unity-pbr22-15-river-facade-wide.png` и `unity-pbr22-16-river-central-detail.png`) + крупный план цоколя/слякоти `unity-pbr22-17-plinth-slush-closeup.png` в `CapturePbr20WinterViewsOnly` (`17` кадров).

## 3. Expected Result (DoD)
- `H4010C_PASS tris <= 12000`, `downspout_window_hits=0`, `V41=342/342`, `SEASON_WALL_GUARD_PASS unsafe_count=0`, `WALKABILITY_AUDIT_PASS 24/24`, визуальный осмотр новых речных GPU-кадров глазами.

## 4. RACI & Роли
- **Responsible:** Lead Facade Architect
- **Accountable:** Scrum Master
- **Consulted:** PBR22 River Facade Architect (`f5d88f7c`), QA Strategist (`80d72ba8`)
- **Informed:** Product Owner / Пользователь


## 5. Actual Result (Фактический результат — 09.12.2026)
- Построена коллекция `H4010C :: River Upper Facade` (`3 944 <= 12 000` треуг., `100% UV0`, `ds_window_hits=0`, `22` AC-блока), заменена `Corner blue parapet` (`126` граней), добавлены 3 GPU QA-ракурса (`unity-pbr22-15..17`, всего `17` кадров). Замечания ревью (2F тарелка/короба, водостоки в балконах, щели пилонов) вынесены в `H4-010C-FIX` (Sprint 23). Статус: `needs_review`.
