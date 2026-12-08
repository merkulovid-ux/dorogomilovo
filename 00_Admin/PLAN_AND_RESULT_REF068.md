# PLAN_AND_RESULT — `REF-068` (Sprint 19, `S19-01`, `1 SP`)

## Цель
Зафиксировать геодезически согласованный высотный профиль `Z` берегов Москвы-реки, Бережковской и Саввинской набережных в `References/Dimensions/library.json` (18 записей `embankment.*`, строго `value > 0` под `Tools/dimension_library.py`) и в аналитической сводке `00_Admin/EMBANKMENT_PROFILE_SURVEY.md` как единый источник истины для `ENV-003C` и `ENV-003D`.

## RACI и роли
- **Responsible (R):** Geodesist / Survey Engineer
- **Accountable (A):** Scrum Master / QA Lead
- **Consulted (C):** PBR19 Riverbank Geodesist (`REF-068`), PBR19 Embankment Architect (`ENV-003C`)
- **Informed (I):** Пользователь

## План действий
1. Добавить 18 записей `embankment.*` (`photo_prior` / `map_derived` / `cross_checked` / `reported_source`, `value > 0`) в `References/Dimensions/library.json`.
2. Выпустить `00_Admin/EMBANKMENT_PROFILE_SURVEY.md` с таблицей отметок `Z` (`Z_water = -3.80 м`, `Z_lower_savvinskaya = -2.85 м`, Бережковская парапет `0.95 м`, бастион у д. №4 `S=[4.03, 95.93]`, защита фонтана пл. Европы `Z = +0.02 м`) и списком ограничений.
3. Проверить `python -X utf8 Tools/dimension_library.py` → `PASS`.

## Критерии готовности (DoD)
- `python -X utf8 Tools/dimension_library.py` проходит `PASS` (`524` записи, `0` ошибок).
- Все записи `ENV-003C` читают опорные высоты (`Z_water = -3.80 м`, парапет `0.95 м`, `Z_lower = -2.85 м`) согласованно с `library.json`.

## Фактический результат
- **Статус:** `done` (документально-геодезическая задача, инструментальный PASS).
- **Сделано:** создан воспроизводимый скрипт `Tools/update_ref068_library.py`, добавлены `18` положительных SI-записей `embankment.*` в `References/Dimensions/library.json` (итого `524` записи), выпущена сводка `00_Admin/EMBANKMENT_PROFILE_SURVEY.md` (`Z_water = -3.80 м`, `Z_lower_savvinskaya = -2.85 м`, парапет `0.95 м`, защита фонтана пл. Европы).
- **Верификация:** `python -X utf8 Tools/dimension_library.py` → `records: 524, units_valid: true, warnings: []`.
