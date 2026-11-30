# Улучшения процесса

Финальное дополнение14.11: PROCESS-069 done — чистый URP compileprobe exit0 и реальный guardedpluginpreflight прошли; наблюдаемый UPM500 устранён через стандартное ALLUSERSPROFILE только дочернему процессу. PROCESS-069A guard теперь16тестов/environmentcontract/preflight. EXPORT-060 done как сравнительный аудит; TriSyncmanual кандидат протестирован и отклонён по GUID/sharedmesh/PBRmaps, принятFBXv2. Польза baselinegate подтверждена действительным отделением отказа кандидата от среды. Более ранние статусы ниже — история, не актуальная очередь.

## Актуализация после Sprint2,14.11.2026

PROCESS-069A done implementation: автоматический допуск `Tools/plugin_benchmark_guard.py`;14/14 проб и реальный отрицательный лог, human/effect pending. PROCESS-069 queued: чистая компиляция baseline ещё не доказана; критерий — свежий Unity log/terminal exit/probe, успешный допуск и блокировка изменённых входов. Ведущая роль tools engineer→QA, до следующего live-sync. EXPORT-060 остаётся queued carryover5SP, не закрывается этим guard. Историческая таблица ниже сохраняется как состояние при запуске Sprint1.

Зеркало BACKLOG.md, не второй источник статусов. Tag `process`. Польза проверяется эффектом после применения.

| ID | Статус на запуске Sprint1 | Улучшение / источник | Роль | Критерий / проверка эффекта |
|---|---|---|---|---|
| PROCESS-061 | done | Перенос Dogapp по запросу пользователя | Scrum Master → QA | Источники/правила/события/первый plan сохранены; gate блокирует преждевременный Sprint2. Эффект процесса проверить на Review/Retro1 |
| EXPORT-060 | in_progress | Выбор Blender ↔ Unity bridge по запросу пользователя | tools-инженер → QA | Одинаковый модуль/карты, сравнение подходов и повторного обновления; доказанный профиль и rollback. Эффект — нет потери геометрии/карт/ссылок при повторном экспорте |
| PROCESS-062 | queued | Граница Git/версий выявлена при переносе Dogapp | tools-инженер → Scrum Master | Инвентаризация исходников/binary/reference, план версий и локальная политика; восстановление одной версии доказано. Публикация/remote отдельно; не трогать Dogapp Project |

Следующее Planning проверяет открытые process items, включает небольшое применимое улучшение и оставляет продуктовый результат основой спринта.

| PROCESS-068 | done | Представления не переоткрывают Done | tools→QA |29d52b3+currentgatePASS|
| PROCESS-069 | queued | Чистый URPbaseline передplugin | tools→QA | Отдельный smoke до TriSync |


## Sprint3 Retro —16.11.2026

|ID|Tag|Статус|Роль|Критерий/эффект|
|---|---|---|---|---|
|PROCESS-073|process|queued,1SP|QA/tools|Малый тест причины до полной правки;3/3следующихдефекта; эффектnot_measured|
|PROCESS-074|process|queued,1SP|tools/QA|Связь sourceSHA↔кадр; positive/negative stalecheck; эффектnot_measured|


16.11 Sprint4checkpoint PROCESS074doneimplementation: Tools/render_provenance.py;5positive/negativechecks and3realRearCandidateV2pairs current. Effectonstalehandofffrequency not_measured. PROCESS073notimplemented/ascribedSP.

## Sprint 4 Retro — 30.11.2026

`PROCESS-074` (`1 SP`) подтверждён в Sprint 4 на 4 итоговых кадрах врезки `V41` в `DorogomilovoUnified.blend` (`cam1..cam4` → `status: current`). Добавлены два новых процессных улучшения (по `1 SP`, `queued`, эффект `not_measured`):

| ID | Tag | Статус | Роль | Критерий / эффект |
|---|---|---|---|---|
| `PROCESS-075` | `process` | `queued`, 1 SP | `tools` → `QA` | Обязательный контракт межсценовой врезки в `DorogomilovoUnified.blend`: `view_layer.update()`, 3D-кластерная очистка (`crossing_faces_unresolved = 0`), `scene.ray_cast` проёмов, детектор копланарности и проверка стыка кладки/труб на границах. |
| `PROCESS-076` | `process` | `queued`, 1 SP | `Scrum Master` + `PO` | Декомпозиция историй `≥ 5 SP` на срезы `2–3 SP` до Planning, чтобы неполнота фото в одном узле не переносила всю карточку целиком. |
