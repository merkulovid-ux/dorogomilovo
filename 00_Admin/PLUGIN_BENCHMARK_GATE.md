# Допуск к тесту live-sync — PROCESS-069A

Запуск через `Tools/plugin_benchmark_guard.py run`. Сам guard проверен; чистая Unity/UPM-среда ещё не восстановлена (PROCESS-069), TriSync runtime не принят (EXPORT-060).

1. Создать отдельный plugin-free URP baseline с той же версией Unity и зависимостями, что trial. Основную сцену не использовать. Скопировать `Tools/UnityBaselineProbe.cs` в его `Assets/Editor`.
2. Выполнить Unity `-batchmode -quit -projectPath BASELINE -executeMethod ExportBaselineProbe.Run -logFile BASELINE_LOG`. Сохранить реальный terminal exit code. Probe пока не запускался в исправленном baseline: это инструкция для следующей задачи, не PASS среды.
3. `plugin_benchmark_guard.py record --project BASELINE --unity UNITY_EXE --log BASELINE_LOG --exit-code ACTUAL_CODE --receipt RECEIPT_JSON`. Успех требует кода0, маркера метода и отсутствия диагностик ошибок. TriSync в путях baseline запрещён. Хэши всех Assets/Packages/ProjectSettings, редактора и лога сохраняются.
4. `plugin_benchmark_guard.py run --project BASELINE --unity UNITY_EXE --receipt RECEIPT_JSON --trial ISOLATED_TRIAL --log NEW_PLUGIN_LOG`. Сначала проверяется receipt (возраст≤24ч, исходники/лог/редактор не изменены); затем соответствие версии/базовых зависимостей trial; только затем запускается `Export060TriSyncSmoke.Run`. Перед запуском проверить отсутствие уже работающего процесса и передать существующие EXPORT060_TRISYNC_OUT/PORT. Guard не управляет Blender/listener и не заменяет полный orchestration.

Нет/невалиден/устарел receipt, ошибка compile/UPM или изменились входы → `infrastructure_error`, plugin не стартует. Положительный допуск не означает совместимость или успешный live-sync. Новые дополнительные зависимости trial могут отдельно отказать: такой результат тоже требует разбора среды. Guard не криптографическая защита от намеренно поддельных файлов/логов; это воспроизводимый контроль рабочего процесса.

Проверки: `Tools/test_plugin_benchmark_guard.py`; успешный baseline/Unity executable в unit-пробах синтетические, процесс заменён наблюдаемым callback. Реальная неуспешная инфраструктура проверяется отдельно по сохранённому no-UPM логу без повторного запуска Unity. Основные файлы проекта/бинарные модели guard не меняет.
