# PLAN_AND_RESULT_ENV003H — Подход к площади Европы и Radisson

- **Task ID:** `S15-12` (`ENV-003H`, `2 SP`)
- **Дата:** `08.12.2026`
- **Статус:** `needs_review`
- **Источники истины:** `UserVideo20261204/202922/F0001–F0005`, `Tools/courtyard_frame.py`, `BACKLOG.md` (`ENV-003H-R01..Q01`).

## Goal
Смоделировать видимый с северного подхода к мосту Б. Хмельницкого ансамбль площади Европы и Radisson: цепочку низких наклонных линейных зелёных LED-светильников вдоль живой изгороди у моста, многорожковые 4/5-шаровые фонари эспланады, выступающий навес-козырёк главного входа Radisson (port-cochere), угловой каменный портал-колонну с синей табличкой и круглым шаром-бра, а также сезонную силуэтную новогоднюю ёлку со звездой на площади у Киевского вокзала (`Season_Winter_Snow :: ENV003H :: Kievsky Christmas Tree`, скрывается в Spring/Summer) (`≤ 8 000` треуг., `UV0` 100%).

## Action Plan
1. Сверка координат северного ансамбля Radisson / эспланады / Киевского вокзала в `DorogomilovoUnified.blend`.
2. Моделирование в `Tools/build_sprint15_wave4_facades_perimeter_blender.py`:
   - цепочка низких наклонных линейных зелёных LED-светильников на ножках вдоль живой изгороди на подходе к мосту (`202922/F0001`);
   - 8 многорожковых 4/5-шаровых парковых фонарей эспланады с тёплыми белыми шарами (`202922/F0001, F0004–F0005`);
   - навес-козырёк главного входа Radisson (port-cochere) с тёплой бахромой/подсветкой и угловой каменный портал-колонна с синей табличкой и круглым шаром-бра (`202922/F0005`);
   - сезонный объект `Season_Winter_Snow :: ENV003H :: Kievsky Christmas Tree` (многоярусная конусная ёлка `h ≈ 16 м` с золотистой 8-лучевой звездой и гирляндными кольцами на площади перед Киевским вокзалом, `202922/F0004`).
3. Экспорт (проверка `winter_snow_nodes >= 1` в `SEASON001_SPLIT_PASS` и `SEASON_GUARD_AUDIT_PASS`) и визуальный просмотр `unity-env003h-europe-sq.png`.

## Expected Result (DoD)
- `≤ 8 000` треуг., `UV0` 100%, без `MeshCollider` на мачтах/фонарях, ёлка корректно привязана к `Season_Winter_Snow`.
- Статус после QA: `needs_review`.

## RACI
- **Responsible:** Urban Context & Embankment (`Blender 5.2`)
- **Accountable:** Scrum Master (`Antigravity`)
- **Informed:** Product Owner (Пользователь)

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** `ENV003H_COMPLETE tris=2660` (`static=2148, winter_tree=512`), `UV0` 100%, `winter_snow_nodes=1`; на `unity-env003h-europe-sq.png` и `unity-env003h-christmas-tree.png` подтверждены 8 линейных зелёных LED у изгороди к мосту, 5-шаровые фонари, навес Radisson port-cochere, каменный портал с читаемой табличкой `ПЛОЩАДЬ ЕВРОПЫ` и шаром-бра, и новогодняя ёлка с золотой звездой на площади у Киевского вокзала (`Season_Winter_Snow`).
- **Финальная сборка:** `SEASON_GUARD_AUDIT_PASS 122/0/0`, `UNITY_EXIT_CODE=0`.
