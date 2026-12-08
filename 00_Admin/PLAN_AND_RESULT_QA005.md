# PLAN_AND_RESULT — `QA-005` (Sprint 19, `S19-04`, `2 SP`)

## Цель
Внедрить полноценный автоматический post-build runtime smoke-тест собранного `Builds/DistrictUnifiedV41/Berezhki.exe` в честном DX11-режиме (`-popupwindow 1280×720`, без `-nographics`), который автоматически проходит ключевые телепорты (`F1/F6/F8/F2`), переключает сезон (`F9`) и вечер (`F10`), открывает все 3 `InteractiveGate`, проверяет Umbra Occlusion Culling в рантайме, валидирует `0` ошибок `Player.log` и проверяет 6 живых PNG-кадров на отсутствие чёрного экрана и мадженты.

## RACI и роли
- **Responsible (R):** QA Automation / Unity Runtime Engineer
- **Accountable (A):** Scrum Master / QA Lead
- **Consulted (C):** PBR19 Smoke QA Lead (`QA-005`), Senior Code Reviewer
- **Informed (I):** Пользователь

## План действий
1. Расширить `Assets/Game/Runtime/ReconstructionWalk.cs`:
   - мгновенно применять поворот камеры/игрока внутри `Teleport(...)`;
   - поддержать `-qa-smoke` и `-qa-smoke-dir=<abs_path>` (сохраняя нетронутым `-reconstruction-smoke`!), включить `Application.runInBackground = true`, изолировать ручной ввод на время прогона и собирать счётчики `Application.logMessageReceived`;
   - реализовать `IEnumerator QaSmoke()`: проверка URP/шейдеров → `F1` (`Winter_Day` + движение + A/B-замер Umbra `culledByUmbraCount > 0` + кадр `01`) → `F6` (кадр `02`) → `F8` (кадр `03`) → `F9` (`Summer_Day`, кадр `04`) → `F10` (`Winter_Evening`, кадр `05`) → `F2` + `InteractiveGate.Toggle()` всех 3 ворот (замер дельт позиции/угла, кадр `06`) → ожидание flush всех 6 PNG → запись `smoke-result.json` → `Application.Quit`.
2. Создать `Tools/run_berezhki_smoke_qa.py` (запуск `Berezhki.exe -qa-smoke -force-d3d11 -popupwindow -screen-width 1280 -screen-height 720`, таймаут 60с, очистка старых артефактов, парсер `player.log`, Pillow/NumPy валидатор 6 PNG: `mean_luma >= 8.0`, `std_luma >= 2.0`, `magenta_ratio < 0.001`, отличия `Winter/Summer/Evening > 3.0`, проверка ворот и Umbra, квитанция `Evidence/SmokeQA/qa-smoke-receipt.json`).
3. Создать и прогнать юнит-тесты `Tools/test_run_berezhki_smoke_qa.py` (проверка парсера логов, синтетических чёрных/маджентовых/нормальных PNG и гейтов).
4. После сборки `Berezhki.exe` прогнать `python -X utf8 Tools/run_berezhki_smoke_qa.py` и визуально осмотреть живые DX11 PNG!

## Критерии готовности (DoD)
- `python -X utf8 -m unittest Tools/test_run_berezhki_smoke_qa.py` → `PASS`.
- Реальный прогон `python -X utf8 Tools/run_berezhki_smoke_qa.py` на свежем `Berezhki.exe` → `SMOKE_QA_PASS` (`exit 0`, `0` ошибок `player.log`, `6/6` валидных PNG, `3/3` ворот, `culledByUmbraCount > 0`).

## Фактический результат
- **Статус:** `done` (автоматический QA-инструмент, подтверждён юнит-тестами и живым прогоном `Berezhki.exe`).
- **Сделано:** расширен `Assets/Game/Runtime/ReconstructionWalk.cs` (`-qa-smoke`, `-qa-smoke-dir`, `Application.runInBackground`, мгновенный поворот в `Teleport()`, сдвиг HUD-тоста на `y=82`, 6 сцен/режимов + 3 ворот + логи + `smoke-result.json`), созданы `Tools/run_berezhki_smoke_qa.py` и `Tools/test_run_berezhki_smoke_qa.py`.
- **Верификация:** `test_run_berezhki_smoke_qa.py` = `3/3 PASS`; реальный DX11 запуск `Berezhki.exe` → **`SMOKE_QA_PASS exit=0 dur=19.95s shots=6/6 gates=3 diffs={'winter_vs_summer': 21.081, 'winter_vs_evening': 51.893}`**, `0` ошибок `player.log`, `0.0` мадженты, квитанция `Evidence/SmokeQA/qa-smoke-receipt.json`, все 6 живых PNG осмотрены глазами.
