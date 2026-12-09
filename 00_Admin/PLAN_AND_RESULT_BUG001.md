# PLAN AND RESULT — `BUG-001` (`S20-01`, `2 SP`)

## 1. Goal (Цель)
Устранить ложное заснеживание кирпича `2А`, цоколя дома №4, фонарей пл. Европы и дефлекторов `4с2` в зимнем профиле (`DEF-01`), заменить квадратные белые пиксели снегопада `WinterSnowfall` на мягкие круглые полупрозрачные снежинки (`DEF-10`) и полностью переработать звук шагов по снегу и эмбиент в `DistrictAudioController.cs` (`DEF-11`: `0%` сырого белого шума, 6 вариаций, в ~4× тише).

## 2. Action Plan (План действий)
1. В `Assets/Game/Runtime/SeasonController.cs`: убрать жадный токен `"Sand"` из `GrassOrSoil` (заменить на `"Natural Sand"`, `"REF025 :: sand"`, `"Sand Soil"`), добавить в `ExcludedTokens` строительные и вертикальные токены (`"Brick"`, `"Plinth"`, `"Wall"`, `"Facade"`, `"Plaster"`, `"Border"`, `"Curb"`, `"Lamp"`, `"Deflector"`, `"Flashing"`, `"Vents"`, `"North Ramp Metal"`).
2. В `Assets/Game/Editor/UnifiedDistrictV41Build.cs`: добавить билд-гейт `SEASON_WALL_GUARD`, генерировать текстуру `Assets/Game/Art/Seasons/Textures/Winter_Snowflake_Soft.png` (`64×64` RGBA с мягким радиальным затуханием) и всегда переводить `WinterSnowflake.mat` в `Transparent` (`_Surface=1`, `_ZWrite=0`, `SrcAlpha/OneMinusSrcAlpha`).
3. В `Assets/Game/Runtime/DistrictAudioController.cs`: реализовать 6 вариаций `BuildSnowStepClip` (`sr=44100`, 2 слоя: `Low thump 115–145 Гц` + `Hanning-гранулярный полосовой хруст 460–1950 Гц` `-12 дБ/окт`, `0%` сырого белого шума, пик `0.34`, анти-повтор, чередование ног, громкость `0.20..0.27`, исправленный `stride 1.95 / 2.35 м`) + 9-секундный 3-полюсный эмбиент + экспорт аудио-метрик в `smoke-result.json`.

## 3. Expected Result (DoD)
- `SEASON_WALL_GUARD PASS` (`0` стен/цоколей/фонарей в категории снега).
- В Зиме `2А` песочно-кирпичный, цоколь дома №4 песочно-охристый, снежинки круглые и мягкие.
- `smoke-result.json` и `run_berezhki_smoke_qa.py` подтверждают `snowClipCount >= 6`, `maxSnowPeak <= 0.45`, `0` ошибок `player.log`.

## 4. RACI & Роли
- **Responsible:** Unity Tech Artist / Audio Engineer (агент)
- **Accountable:** Scrum Master
- **Consulted:** PBR20 Season & Audio Forensic Auditors (`d3a46333`, `449dc9f1`), Senior Code Reviewer
- **Informed:** Product Owner / Пользователь


## 5. Actual Result (Фактический результат — 09.12.2026)
- `SeasonController.cs`: убран жадный `"Sand"`, добавлены исключения строительных/вертикальных материалов; `SEASON_WALL_GUARD_PASS unsafe_count=0`.
- `Winter_Snowflake_Soft.png` (`64×64` RGBA, `edge_alpha_max=0`) + `WinterSnowflake.mat` (`Transparent`, `_Surface=1, _ZWrite=0`).
- `DistrictAudioController.cs`: 6 органических 2-слойных вариаций шагов по снегу (`44100 Hz`, `0%` сырого белого шума, `maxSnowPeak=0.33`, `footstepGainScale=0.22`, шаг `1.95/2.35 м`, 9-с 3-полюсный эмбиент).
- Живой DX11 `SMOKE_QA_PASS` (`snowClipCount=6`, `maxSnowPeak=0.33`, `footstepGainScale=0.22`, `player.log=0`). Статус: `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
