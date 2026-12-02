# Sprint 10 — Сквозная метрическая выверка размеров, расположения и коллизий всех объектов внутреннего двора (`PROCESS-084`, `YARD-015`, `YARD-017`, `YARD-016`)

Статус: **ЗАКРЫТ `02.12.2026`** (`8 / 8 SP` выполнены технически, `carryover = 0 SP`; `PROCESS-084` `done`, `YARD-015`, `YARD-017`, `YARD-016` `needs_review` с `technical_verification: PASS`, `human_acceptance: pending`). Подробности: `SPRINT_10_REVIEW.md`, `SPRINT_10_RETROSPECTIVE.md`, `00_Admin/SWARM_COURTYARD_AUDIT_SPRINT10_2026-12-02.md`. `H4-010A`, `ENV-003A` и `H4-011` сохранены в GitHub Backlog на Sprint 11+.

## Зачем — Sprint Goal
**Устранить все выявленные роем агентов расхождения размеров, расположения, высот и коллизий объектов внутреннего двора дома №4 в `DorogomilovoUnified.blend` → `Berezhki.exe` (от южного въезда, собачьей площадки и палисадника `YARD-015` через центральные площадки, Балерин, деревья и зелёные газоны `YARD-017` до проезда, подъездных пропсов, гаражей `A07`/`A06` и котельной `4с2` `YARD-016`), вернуть летнюю зелёную листву деревьев в Unity и закрепить геометрические инварианты автоматическим `COURTYARD_PROPORTIONS_AUDIT` (`PROCESS-084`).**

## Таймбокс и capacity
- **Период:** `02.12.2026 – 16.12.2026` (`Europe/Moscow`, закрыт досрочно `02.12.2026` по фактическому выполнению всех `8 / 8 SP`).
- **Capacity:** `8 SP` (`PROCESS-084` `1 SP` + `YARD-015` `2 SP` + `YARD-017` `2 SP` + `YARD-016` `3 SP`, stretch `0`; все карточки ≤ `3 SP` по `PROCESS-076`, rolling velocity Sprint 8–10 = `8.00 SP/цикл`).
- **Дисциплина:** `WIP ≤ 1`, GitHub Issues + Project #5 — единый источник задач (`ADR-0001`), `IID`, `grill-me` + `VISUAL_REFERENCE_ATLAS.md`, `PROCESS-077..085`, `Tools/render_eye_level_qa.py`.

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S10-01 | PROCESS-084 | 1 | `COURTYARD_PROPORTIONS_AUDIT` (`7/7` инвариантов) в `Tools/export_unified_v41_to_unity.py` + `decimate_sapling_preserve_leaves` + `_Cull = 0` на листве (летние зелёные деревья в Unity!) + починка 2 устаревших QA-камер (`dogpark`, `palisadnik`) и санитизация `_Collision.asset` в `UnifiedDistrictV41Build.cs` | done |
| S10-02 | YARD-015 | 2 | **Юг двора:** подъём покрытий собачьей площадки и подложки палисадника до `Z = +0.04 м` (`Approach +0.055`, беседка `+0.12`), сдвиг ворот/калитки/рельса на `S = -11.07` (закрыта дыра `3.72 м`), короб отката внутрь площадки, сдвиг будки на `-0.25 м` по `D`, удаление `UtilityBox 01/02`, сетка `Extended fence wire mesh` + выравнивание забора `2.20 м`, удаление 3 синих панелей беседки и дубля урны (`36 / 15 000` треуг.) | needs_review |
| S10-03 | YARD-017 | 2 | **Центр и Север двора:** перенос воркаута `REF-022` севернее баскетбольной коробки (`S = 80.15, D = 30.95`, `0` коллизий), расширение детской площадки `REF-025` до коробки + песочница `2.7×2.0 м` + белый бордюр `Birch.005`, замена южного баскетбольного щита на `PH-008`, перенос `StreetLamp 02` от Балерин, чистый газон + туя `H = 1.45 м` у Балерин + сдвиг на `S = 33.5` + дорожка вдоль `4с2`, вынимание `Birch.009` из `4с2` и устранение коллизий 8 деревьев, `Courtyard Central Lawn` и `Garage Apron Asphalt` (`612 / 15 000` треуг.) | needs_review |
| S10-04 | YARD-016 | 3 | **Проезд, подъездные пропсы, 4с2 и гаражи:** удаление двойных бордюров и единый `YARD012` на `D = 2.75 м`, выравнивание `ParkedCar 01..03` параллельно проезду (`W_D = 1.78 м`), сжатие 10 кустов `CC0 :: Shrub` в `D ∈ [0.35, 2.45]`, удаление дублей урн/перил + компактные бордовые таблички `0.34×0.17 м` на дверях 1–6, выравнивание фонарей `D = 8.90 м`; нормали и 4-сторонний цоколь `4с2`, посадка козырька `PH-006` с кронштейнами, тёмная кровля `4с2`; сдвиг жёлтой панели `A-01` к углу + **бирюзовая роспись с мостиком `A07`**, швы южной стены `G-SW`; удлинение 3-го белого ряда гаражей (`+3` бокса до `D = 36.85`) с ровным 3D-слабом мурала `A06`, рокарием, цветником, синей табличкой и приземлёнными аистами (`Z = 0.00`). Всего `1 500 / 15 000` треуг. | needs_review |

## Definition of Done
- [x] `PROCESS-084`: `COURTYARD_PROPORTIONS_AUDIT_PASS checks=7 errors=[]`, летняя зелёная листва деревьев на всех свежих Unity URP рендерах, свежие `unity-yard010a-dogpark.png` и `unity-yard010a-palisadnik.png`.
- [x] `YARD-015`, `YARD-017`, `YARD-016`: Blender-first (`DorogomilovoUnified.blend`, все блоки `≤ 15 000` треуг., `EXPORT_UV_AUDIT yard_missing_uv=[]`, замкнутые 3D-слабы и `recalc_face_normals`), 9 eye-level QA-рендеров Blender (`Z = 1.64 м`) + 10 Unity URP рендеров проверены глазами, `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`).
- [x] `Tools/sprint_process.py current` → `passed`, `check --next 11` → `passed`, GitHub Issues + Project #5 синхронизированы (`0` дрейфа), `git push origin master`.
