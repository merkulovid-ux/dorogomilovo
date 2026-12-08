# PLAN_AND_RESULT_SEASON002 — Ядро `SeasonProfile`, сезонные карты и `SeasonController` (`F9`)

- **Task ID:** `S16-02` (`SEASON-002`, `3 SP`)
- **Дата:** `08.12.2026`
- **Статус:** `needs_review`
- **Источники истины:** `ADR-0002`, `BACKLOG.md` (`SEASON-002-R01..E01`), `SPRINT_15_RETROSPECTIVE.md` (нормализация `mat.name.Replace('_', ' ')`).

## Goal
Реализовать в Unity 6 URP ядро сезонного переключения `SeasonProfile` (`Winter` [default], `Spring`, `Summer`), `TimeOfDayProfile` (`Day` [default], `Evening`), 5 процедурных бесшовных текстур в `Assets/Game/Art/Seasons/Textures/` и контроллер `SeasonController.cs` с мгновенным переключением на лету по `F9` (и CLI `-season=winter|spring|summer`) без перезагрузки сцены и без порчи `.mat` на диске.

## Action Plan
1. Сгенерировать 5 бесшовных 1024×1024 текстур через `Tools/generate_sprint16_season_textures.py` в `Assets/Game/Art/Seasons/Textures/`:
   - `Winter_Snow_Cover.png`, `Winter_Asphalt_Slush.png`, `Winter_Paving_Dusted.png`, `Spring_Grass_Thaw.png`, `Spring_Asphalt_Wet.png`.
2. Создать `Assets/Game/Runtime/SeasonProfile.cs` (enum `SeasonKind`, `TimeOfDayKind`, структуры/ScriptableObject `SeasonProfile` и `TimeOfDayProfile`).
3. Создать `Assets/Game/Runtime/SeasonController.cs`:
   - стартует по умолчанию в **`Winter_Day`** (`ADR-0002`, лор «ЯНВАРЬ 2026»);
   - переключает сезоны по `F9` (`Winter → Spring → Summer`) и поддерживает CLI `-season=winter|spring|summer`, `-time=day|evening`;
   - находит и переключает все `Season_Summer_Foliage` (`121` узел: скрыты зимой, видны весной/летом) и `Season_Winter_Snow` (видны зимой, скрыты весной/летом);
   - выполняет runtime-swap расширенного реестра `28–32` сезонных материалов (газоны, земля, песок, асфальт, плитка, крыши, скамейки, туя) с нормализацией `mat.name.Replace('_', ' ')`, строго исключая `Dark Steel Trim`, `Gate Housing Frame`, `Cast Iron Manhole`;
   - использует `OvercastSky.mat` зимой и чистое дневное небо весной/летом;
   - работает строго через runtime-инстансы материалов в Play Mode и полностью восстанавливает исходные ассеты в `OnDestroy()` / после Editor QA-кадров (**0 грязных `.mat` в `git status`**);
   - рисует компактный неинвазивный HUD-индикатор в верхнем углу (`ЯНВАРЬ 2026 · ЗИМА · ДЕНЬ  [F9 Сезон | F10 Вечер]`).

## Expected Result (DoD)
- `Berezhki.exe` стартует в `Winter_Day`, `F9` мгновенно переключает `Winter → Spring → Summer`, `git status` чист по `*.mat`, парные QA-рендеры `Winter_Day` vs `Summer_Day` проверены глазами.
- Статус после QA: `needs_review`.

## RACI
- **Responsible:** URP LookDev TechArtist (`C#` + `PIL`)
- **Accountable:** Scrum Master (`Antigravity`)
- **Informed:** Product Owner (Пользователь)

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** `SeasonProfile.cs`, `SeasonController.cs`, 5 бесшовных `1024x1024` карт (`SEASON002_TEXTURES_OK`); `SEASON002_CONTROLLER_CONFIGURED summer_nodes=121 winter_nodes=3 seasonal_mats=44`, старт в `Winter_Day` (`OvercastSky.mat`), `F9` переключает `Winter->Spring->Summer` с HUD-бейджем и `RestoreOriginalMaterials()` (`diff <= 4e-8`).
