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


## Актуализация после Sprint 7 Retro — 02.12.2026 (полное выравнивание с BACKLOG.md)

| ID | Tag | Статус | Роль | Критерий / фактический эффект |
|---|---|---|---|---|
| `PROCESS-066` | `process` | `done` | `tools` → `QA` | Бесплатный локальный OmniRoute (без платного fallback) подключён через `Tools/consultant.ps1`/`consultant.mjs` с проверкой квитанций. |
| `PROCESS-075` | `process` | `done` | `tools` → `QA` | Контракт межсценовой врезки (`view_layer.update()`, `scene.ray_cast`, `0` копланарных дублей) применён в Sprint 4–7. |
| `PROCESS-076` | `process` | `done` | `Scrum Master` + `PO` | Декомпозиция историй `≤ 3 SP` применена в Sprint 5–8; доказанный эффект: `carryover = 0 SP` три спринта подряд. |
| `PROCESS-077..079` | `process` | `done` | `3D` → `Unity` | Закреплены в `AGENTS.md`: Blender-first, экспорт по коллекциям, единый `UV0` и бюджет `≤ 15 000` треуг. на блок. |
| `PROCESS-073` | `process` | `done` (Sprint 8, `1 SP`) | `QA` / `tools` | Закрепление правила проверки гипотезы причины визуального дефекта до полной правки. |
| `PROCESS-080` | `process` | `done` (Sprint 8, `2 SP`) | `Scrum Master` / `tools` | Аудит и перенос релевантных практик из `C:\Users\U_M16X2\Documents\AI workplace`. |
| `PROCESS-081` | `process` | `done` (Sprint 8, `1 SP`) | `3D` / `QA` | Обязательный eye-level (`Z = 1.64 м`) Blender QA-рендер до экспорта в Unity (`Tools/render_eye_level_qa.py`). |
| `PROCESS-082` | `process` | `done` (Sprint 8, `1 SP`) | `Unity` / `QA` | Расширенный `THIN_COLLIDER_AUDIT` + `WALKABILITY_AUDIT_PASS` (`>= 10` точек) + `recalc_face_normals` на экспорте. |
| `PROCESS-083` | `process` | `done` (Sprint 9, `1 SP`) | `Scrum Master` / `tools` | Автозакрытие GitHub Issue (`state: "closed"`, `state_reason: "completed"`, `stateUpdated`) в `Tools/sync_github_project.mjs` + согласование меток в `Tools/pull_github_backlog.mjs` + тест `Tools/test_github_project_sync.mjs` (`PASS`) → `stateDrift: []`. |
| `PROCESS-084` | `process` | `done` (Sprint 10, `1 SP`) | `3D-художник` / `QA` | Автоаудит метрических пропорций двора (`COURTYARD_PROPORTIONS_AUDIT_PASS checks=7 errors=[]`), сохранение летней листвы `Sapling Leaf` при экспорте + `_Cull = 0` в URP, починка 2 устаревших камер (`dogpark`, `palisadnik`) и санитизация `_Collision.asset`. Сразу поймал баг `QUATERNION` у `ParkedCar 01..03` до сборки Unity! |
| `PROCESS-085` | `process` | `done` (Sprint 12, `1 SP`) | `3D-художник` / `QA` | Единый координатный/PNG helper `Tools/courtyard_frame.py` + `Tools/test_courtyard_frame.py` (`3/3 PASS`), перевод `export_unified_v41_to_unity.py` на `courtyard_frame.py`, расширение `COURTYARD_PROPORTIONS_AUDIT` до `10/10` (#9 `no_duplicate_dogpark_fences`, #10 `sliding_gate_box_aligned`), точное центрирование таблички «ПОДЪЕЗД 2» (`-0.690 м`). |
| `PROCESS-086` | `process` | `done` (Sprint 12, `1 SP`) | `Scrum Master` | Починена команда `Tools/consultant.ps1 models` (проверка `/api/health` + живого текстового каталога `https://oai.aihorde.net/v1/models`), обновлён allowlist бесплатных моделей AI Horde (`5/5 advertised: true`), усилен `guard()` (`no_paid_fallback`, `aihorde/`, `≤ 480` токенов), `9/9` unit-тестов PASS, живая квитанция `e8434c3b-831b-41a1-9270-d2ff29cf8c1e` прошла `check_consultant_receipts.mjs` (`0` флагов). |
| `PROCESS-089` | `qa_gate` | `active_rule` (Sprint 20 Retro) | `QA Lead` | Обязательный 12-камерный зимний GPU QA-гейт Blender ↔ Unity (без `-nographics`, после `ApplySeason(Winter)`, 1 кадр прогрева RenderTexture) до закрытия любого визуального спринта. |
| `PROCESS-090` | `scrum_review` | `active_rule` (Sprint 20 Retro) | `Scrum Master` | Обязательный 4-ролевой ревью-рой с явными `SKILL.md` на каждом Sprint Review. |
| `PROCESS-091` | `graphics_perf` | `active_rule` (Sprint 20 Retro) | `Tech Artist` | Профиль `Intel UHD Graphics 0x4628`: без GPU-вокселизации APV (`conservative rasterization` не поддерживается); использовать запечённые Light/Reflection Probes + лёгкие RenderGraph/URP шейдеры + `FPS Quality Governor`. |

| `DEF-23-02` | `qa_gate` | `in_progress` | Tech Artist → QA | Перед интеграцией света требовать ненулевые грани корпуса, стекла и лампы в FBX и на каждом Unity LOD; отдельно сопоставить внешний вид в Player. Sprint 23 Retro. |

| [PROCESS-092](https://github.com/merkulovid-ux/dorogomilovo/issues/178) | process | todo | 3D, Unity, QA | До детализации проверить оси C/F и зафиксировать проверку каждого ID отдельно. Перед выпуском повторить кадры в сохранённой сцене. Считать переделки и долю воспроизведённых видов. [Retro](../SPRINT_26_RETROSPECTIVE.md) |
| [PROCESS-093](https://github.com/merkulovid-ux/dorogomilovo/issues/181) | process | todo | QA, архитектор | Сверять детали по фрагментам и сохранять эталон отдельно от кандидата. Две отрицательные проверки, ревизия индекса. [Retro](../SPRINT_27_RETROSPECTIVE.md) |
| [PROCESS-094](https://github.com/merkulovid-ux/dorogomilovo/issues/182) | process | todo | QA, архитектор | Сохранять сбои маршрута и сравнивать повторные кадры при неподвижной камере. Контроль возврата и полноты критериев. [Retro](../SPRINT_28_RETROSPECTIVE.md) |
| [PROCESS-095](https://github.com/merkulovid-ux/dorogomilovo/issues/183) | process | todo | QA, архитектор | Перед визуальным сравнением проверять привязку деталей и прогрев кадра. Проверка пар по координатам и прогрева. [Retro](../SPRINT_29_RETROSPECTIVE.md) |
