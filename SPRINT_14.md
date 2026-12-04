# Sprint 14 — Ликвидация 1.80-м северных стен и доводка севера/2А (`YARD-022`), CC0 HDRI + ACES + SSAO (`VIS-002`), телепорты приёмки `F1–F8` (`PLAY-073`), пакет приёмки v2 (`QA-003`) и профиль набережной (`REF-068`)

Статус: Черновик Planning от `04.12.2026` (после `sprint_process.py check --next 14` и 10-ролевого PBR; **ожидает подтверждения объёма на `grill-me` после закрытия `REF-066` и директивы `ADR-0002` по Зиме/Весне/Лету**).

## Зачем — Sprint Goal
**Черновой вариант (до `grill-me` по видео `REF-066` и `ADR-0002`):** убрать главный визуальный барьер севера (`YARD-022`), подключить CC0 HDRI-небо `KloofendalOvercast.exr` + URP HDR/ACES/SSAO (`VIS-002`), дать пользователю маршрутные телепорты `F1–F8` (`PLAY-073`), пакет приёмки v2 (`QA-003`) и профиль набережной (`REF-068`). **Альтернатива на `grill-me` (рекомендуемая после видео `04.12.2026`):** перенаправить Sprint 14 (`8 SP`) на немедленную реализацию находок из 4K-видео и перевод сцены в Зиму (`SEASON-001` `2`, `SEASON-002` `3`, `YARD-029` `2` + `VIS-002`/`QA-003` или `YARD-029` `2` + `YARD-030` `2` + `YARD-031` `3` + `REF-068`/`QA-003` `1`).

## Таймбокс и capacity
- **Период:** `04.12.2026 – 18.12.2026` (`Europe/Moscow`).
- **Capacity:** `8 SP` (`YARD-022` `2 SP` + `VIS-002` `2 SP` + `PLAY-073` `2 SP` + `QA-003` `1 SP` + `REF-068` `1 SP`, stretch `0`; все карточки ≤ `2 SP`, rolling velocity Sprint 11–13 = `8.00 SP/цикл`).
- **Дисциплина:** `WIP ≤ 1`, GitHub Issues + Project #5 — единый источник задач (`ADR-0001`), единый базис `Tools/courtyard_frame.py` (`PROCESS-085`), `COURTYARD_PROPORTIONS_AUDIT 13/13`, `WALKABILITY_AUDIT` по всем точкам включая `F1–F8`, живой бесплатный OmniRoute `gemma-4-E4B-it` (`PROCESS-086`).

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S14-01 | REF-068 | 1 | Геодезический высотный профиль берегов Москвы-реки (`Z` тротуаров/парапетов/нижнего яруса Саввинской/уреза воды) в `References/Dimensions/library.json` (`dimension_library.py PASS`) и `00_Admin/EMBANKMENT_PROFILE_SURVEY.md` | todo |
| S14-02 | QA-003 | 1 | Актуальный пакет живой пользовательской приёмки `00_Admin/HUMAN_ACCEPTANCE_PACKAGE_V2.md` (`14` точек S7–S13, привязка к клавишам `F1–F8`, без устаревшего `A07`, таблица пакетного вердикта на все `37 SP` `needs_review`) | todo |
| S14-03 | YARD-022 | 2 | В `DorogomilovoUnified.blend`: демонтаж паразитных 1.80-м северных стен `House4 courtyard — Concrete` (`S > 50, Z > 0.5`), удаление унаследованного правого дубля балкона на северном торце, замкнутый 10-сегментный 3D-руст 5 арок `2А`, перенос вентшахты `YARD-018` к СВ-углу (`D ≈ [-14.0, -11.4]`), выравнивание/продление синего забора по `courtyard_frame.py` и подрезка оверлапа ротонды с газоном `YARD-017` + проверка `#13` в `COURTYARD_PROPORTIONS_AUDIT` | todo |
| S14-04 | VIS-002 | 2 | Подключение CC0 HDRI `Assets/Game/Art/Lighting/OvercastSky.mat` (`KloofendalOvercast.exr`) как `RenderSettings.skybox` + `AmbientMode.Skybox` + `DefaultReflectionMode.Skybox`, включение `HDR`, `DepthTexture`, `4x MSAA` в URP-ассете, встроенный `ScreenSpaceAmbientOcclusion`, `Global Volume` (`ACES Tonemapping` + мягкий `Bloom`), `CameraClearFlags.Skybox` + `renderPostProcessing = true` и `rt.antiAliasing = 4` в `ReconstructionMaterialReview.Capture()` | todo |
| S14-05 | PLAY-073 | 2 | Сериализуемый массив `WalkWaypoint[8]` (`F1–F8` — Балерины/V41, Южный въезд/торец, Собачья площадка/мостик, Гаражи/4с2, Площадки, Северный выезд/2А, Речной фасад Трио, Набережная) в `ReconstructionWalk.cs` + `UnifiedDistrictV41Build.cs`, автопроверка всех 8 точек в `WALKABILITY_AUDIT_PASS`, удаление мёртвых клавиш `F3–F6` и устаревшей подписи про «предварительную модель» | todo |

## Definition of Done
- `REF-068`: `python -X utf8 Tools/dimension_library.py` → `PASS`, создан `00_Admin/EMBANKMENT_PROFILE_SURVEY.md`.
- `QA-003`: создан `00_Admin/HUMAN_ACCEPTANCE_PACKAGE_V2.md` с 14 точками S7–S13 без `A07`.
- `YARD-022`: бэкап `DorogomilovoUnified_pre_sprint14.blend`, импорт `Tools/courtyard_frame.py`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=13 errors=[]`, `EXPORT_UV_AUDIT yard_missing_uv=[]`.
- `VIS-002` & `PLAY-073`: `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `THIN_COLLIDER_AUDIT` PASS, `WALKABILITY_AUDIT_PASS` по всем точкам включая `F1–F8`), свежие рендеры Blender + Unity 6 URP просмотрены глазами (видны небо/отражения/SSAO, нет 1.80-м серой стены, 1 балкон на северном торце, замкнутые арки `2А`, чистый северный выезд).
- Живая бесплатная консультация OmniRoute (`aihorde/koboldcpp/gemma-4-E4B-it`) проверена через `check_consultant_receipts.mjs` (`0` флагов).
- `Tools/sprint_process.py current` → `passed`, `check --next 15` → `passed`, GitHub Issues + Project #5 синхронизированы (`0` дрейфа), `git push origin master`.
