# Sprint 21 Retrospective — Уроки GPU-сборки, 35MM LookDev и подготовки к Sprint 22

Дата: `09.12.2026` (`Europe/Moscow`)  
Участники: Scrum Master + 4-ролевой ревью-рой Sprint 21.

## 1. Что сработало отлично (Keep)
- **4-агентный PBR-21 со скиллами до написания кода:** поймал критический баг сериализации `DistrictPostProcessProfile.asset` (`{fileID: 0}` без `AddObjectToAsset`) и защитил проект от бесполезной APV-вокселизации на `Intel UHD Graphics 0x4628`.
- **Синхронный запуск Unity через `Start-Process -Wait -PassThru`:** исключил ложное мгновенное `EXIT=0` от PowerShell-оператора `& $unity`, гарантировав реальную сборку `Berezhki.exe` и снятие всех 14 зимних GPU-кадров.
- **4-ролевой ревью-рой Sprint 21:** провёл глубокий аудит шейдеров, ассетов и 14 скриншотов, выявив точные инженерные точки роста для Sprint 22 (`VIS-006` + LookDev/Shader polish).

## 2. Что пошло не так (Radical Candor)
- **Оператор `& $unity` в PowerShell:** при первом запуске GUI-бинарника `Unity.exe` без `Start-Process -Wait` PowerShell вернул управление мгновенно. Личный осмотр логов и PNG сразу поймал проблему и предотвратил фальшивый PASS.
- **Несовпадение локальной системы координат в `build_sprint21_qa006_polish_blender.py`:** `clean_yard019_orphan_poly` и `polish_4s2_electrical_box` вернули `faces=0` (хотя `seat_4s2_snow_cap` сработал); повторяющийся микро-осколок оказался внутри самого меша скамейки E4/E5.
- **CBUFFER mismatch в `DistrictWeatherLit.shader`:** `ShadowCaster`/`DepthOnly` подключали `LitInput.hlsl`, что выбивает материал из SRP Batcher; плюс `crushed blacks` на вечернем асфальте и отсутствие `ShadowCaster` в `WindFoliage`.

## 3. Улучшения процесса (в Sprint 22 и `TEAM_RULES.md`)
1. Всегда запускать `Unity.exe` в PowerShell строго через `Start-Process -FilePath $unity -ArgumentList ... -Wait -PassThru` и проверять наличие/таймстемп лога и ключевых маркеров (`VIS005_SHADER_COMPILE_PASS`, `UNIFIED_V41_BUILD_PASS`, `PBR20_WINTER_QA_CAPTURE_PASS`).
2. При создании кастомных URP-шейдеров проверять совпадение `CBUFFER_START(UnityPerMaterial)` во **всех** пассах (`ForwardLit`, `ShadowCaster`, `DepthOnly`), не смешивая кастомный CBUFFER с `LitInput.hlsl`.
3. Все 7 конкретных замечаний ревью-роя Sprint 21 включить в PBR-22 вместе с **`VIS-006` (`3 SP`)** (износ поверхностей, слякоть цоколей, контраст Roughness и микродетали Носкова на уровне глаз) и **`H4-010C` / `ENV-003D`**.
