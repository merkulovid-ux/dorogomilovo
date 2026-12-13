# Оценка backlog, velocity и прогноз сроков

11.11.2026, запуск Sprint1. Формат перенесён из Dogapp, числа рассчитываются только для Game.

## Шкала и определения

SP — относительные объём/неопределённость/риск вместе с источниками, реализацией, проверкой, рендерами и handoff. Шкала 1/2/3/5/8/13. 1 — малая правка; 2 — локальная проверка/документ; 3 — среднее исследование или несколько связанных файлов; 5 — сквозная задача с импортом/QA; 8 — крупный slice; 13 обычно требует декомпозиции. Не часы.

Сфокусированный рабочий день — работа по проекту с исследованием, реализацией, проверкой и handoff; это не календарный день и не обещанные восемь часов. Паузы/лимиты/время в фоне не создают фактические рабочие дни.

## Начальный прогноз / bootstrap

| Показатель | Значение | Основание |
|---|---|---|
| Завершённые формальные Game-спринты | 0 | История до переноса сохранена без ретро-SP |
| Rolling implementation velocity | not_measured | Нет завершённых спринтов с предварительными оценками |
| Human-accepted / release throughput | not_measured | Не заменяется техническим PASS |
| Начальная capacity Sprint1 | 8 SP, гипотеза | Две ограниченные истории, экспорт по прямому приоритету пользователя; пересмотр после фактического результата |
| Committed | 8 SP | EXPORT-060 5 + H4-002 3 |
| Stretch | 0 SP | Остальные задачи остаются в product backlog |
| Плановый объём цикла | до 5 сфокусированных рабочих дней | Как форма Sprint18; календарная дата не обещается |
| Прогноз остатка в рабочих днях | not_estimated | Нет собственной скорости и оценён только ближайший slice; полный остаток не выдаётся за 8 SP |

Оценки ближайших историй — `BACKLOG_ESTIMATES.json`; отсутствие оценки означает unestimated, не ноль. PROCESS-061 выполнена как запуск процесса до Sprint1; готовые работы VIS-001 и прошлых инкрементов не засчитываются задним числом в commitment/velocity.

## После каждого Review/Retro

1. Подсчитать фактически выполненные committed/stretched/emergent SP без parent/child дубликатов.
2. Посчитать rolling velocity до трёх последних завершённых спринтов; явно указать число наблюдений.
3. Отдельно показать human acceptance и release/effect evidence.
4. Выбрать консервативную capacity с риском памяти, доступностью источников/редактора и QA. Process-card не должна вытеснять продукт.
5. Показать оценённый остаток и неоценённые элементы; прогноз рабочих дней давать только с наблюдаемой собственной калибровкой и диапазоном неопределённости.
6. Только после фактического пересчёта добавить точный marker `FORECAST_UPDATED_AFTER_SPRINT_N`, receipt и следующий Planning в activeContext.

Для bootstrap такого marker прошедшего спринта нет; Sprint2 сейчас должен блокироваться.


## Фактический прогноз после Sprint1 —14.11.2026

Committed8SP: H4002Done3SPimplementation; EXPORT060unfinished5SPcarryover. Stretch0; emergentunestimated, без ретроSP. Rollingimplementationvelocity3SPна1завершённыйцикл — слабаявыборка, не устойчиваяскорость. Humanaccepted0подтверждённыхSP, release/effectnot_evaluated. ПредложеннаяcapacitySprint2=3SP с продуктовымсрезом и максимум1SPпроцессным. Полныйостатокbacklogнеоценён; прогнозврабочихдняхnot_estimated: нет измеренныхfocused days,1цикл с большойemergentнагрузкой.

FORECAST_UPDATED_AFTER_SPRINT_1

## Фактический прогноз после Sprint2 —14.11.2026

Committed3SP: YARD-002A2SP и PROCESS-069A1SP implementation done; stretch0, emergent unestimated. Parent/child не дублируются. За два закрытых цикла implementation velocity=(3+3)/2=3SP/цикл; это слабая неоднородная выборка, а не стабильная скорость. Human accepted0 подтверждённыхSP, release/effect not_evaluated. Следующая capacity только гипотеза3SP; Sprint3 не спланирован. EXPORT-0605SP остаётся unfinished из Sprint1; PROCESS-069 реальная среда baseline ещё queued. Полный backlog и родители не оценены суммарно; focused-days not_estimated: фактические рабочие дни не измерены, ограничения среды не превращаются в производительность. По сравнению с Forecast1 появился второй технически выполненный срез, но нет новой человеческой приёмки или доказанного live-sync.



## Дополнение после закрытия переноса14.11
Срезы Sprint2 остаются3/3SP; исходный Review1 остаётся3/8 на момент закрытия. Теперь EXPORT0605SP технически завершён после переноса; это отдельный факт, не увеличение velocity Sprint2. PROCESS069doneпо чистому baseline, без повторного счёта guardchild. Rolling по исходнымзакрытиям3SP/цикл на2наблюдениях, humanaccepted0подтверждённыхSP, release/effectnot_evaluated. Полный остатокбэклога не оценён, focused-daysnot_estimated. Capacity3SPтолько будущаягипотеза; новыйспринт не планируется.

FORECAST_UPDATED_AFTER_SPRINT_2


## После Sprint3 Review/Retro —16.11.2026
Committed3SP/implementationDone3; stretch0; emergentunestimated. Rolling последних3исходныхзакрытий(3+3+3)/3=3SP/цикл,3неоднородныхнаблюдения. Positivevisualfeedback3SP scope=прототип; fullaccepted/releasedSP not_confirmed, effectnot_measured. Capacityproposal3SP, неcommitment. Очередь ближайшихоценённых H4-005B3SP+PROCESS0731SP+PROCESS0741SP=5SP; это не весь остаток. НаPlanning выбрать/разделить срез и максимум1небольшойprocessitem вcapacity; parent/children не дублировать. Рабочиедниnot_estimated: focused-daysнеизмерены, стоимостьPBRпереносанеизвестна. По сравнению сForecast2 появилась положительная визуальная оценка и третий технический срез; Unityreleaseнепоявился.

FORECAST_UPDATED_AFTER_SPRINT_3

## После Sprint 4 Review/Retro — 30.11.2026
Committed `9 SP` (`H4-003A` `8 SP` + `PROCESS-074` `1 SP`), stretch `0`. Фактически закрыто в спринте: `implementation_done = 1 SP` (`PROCESS-074`); `H4-003A` (`8 SP`) переходит в `needs_review` / carryover (техническая врезка `V41` в `DorogomilovoUnified.blend` прошла `342/342` лучей и `0` копланарных дублей, но пользовательская приёмка `pending` и открыты `Q02`, `Q07`/`E12`, `Q08`). Parent `H4-003` / `H4-005` не суммируются.
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 2/3/4):** `(3 + 3 + 1) / 3 = 2.33 SP/цикл` (по всем 4 циклам `(3 + 3 + 3 + 1) / 4 = 2.5 SP/цикл`, выборка неоднородная из-за крупной неделимой карточки `8 SP`).
- **Human-accepted / release throughput:** `0` новых принятых SP за Sprint 4 (`human_acceptance: pending`, `release_decision: not_requested`, `measured_effect: not_measured`).
- **Консервативная гипотеза capacity на Sprint 5:** `3 SP` (продуктовый срез `2 SP` после декомпозиции остатка `H4-003A` + максимум `1 SP` процессной задачи из `PROCESS-073`/`PROCESS-075`/`PROCESS-076`), без автоматического commitment до Sprint 5 Planning.
- **Оценённый ближайший остаток:** `H4-003A` carryover (`8 SP`, подлежит декомпозиции) + `H4-005B` (`3 SP`) + `H4-005B1` (`2 SP`) + `PROCESS-073` (`1 SP`) + `PROCESS-075`/`076` (`queued`, не оценены в `BACKLOG_ESTIMATES.json`); полный бэклог дома и двора остаётся неоценённым, прогноз в сфокусированных рабочих днях `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_4

## После Sprint 5 Review/Retro — 30.11.2026
Committed `6 SP` (`GITHUB-001` `2 SP` + `UNITY-011` `3 SP` + `RES-001` `1 SP`), stretch `0`. Фактически закрыто в спринте: `implementation_done = 6 SP`, `carryover = 0 SP`. Пользователь проверил `Builds/DistrictUnifiedV41/Berezhki.exe`, принял общий результат («В остальном ок, нужно продолжать работы») и зафиксировал 2 замечания для Sprint 6 (обновить оставшиеся подъезды 1–4/6 и исправить направление кирпичной кладки у лавки `Q07`/`E12`).
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 3/4/5):** `(3 + 1 + 6) / 3 = 3.33 SP/цикл` (по всем 5 циклам `(3 + 3 + 3 + 1 + 6) / 5 = 3.20 SP/цикл`; декомпозиция задач ≤ 3 SP по `PROCESS-076` устранила carryover).
- **Human-accepted / release throughput:** `6 SP` приняты пользователем с двумя локальными доработками в Sprint 6 (`release_decision: dev_build_verified`, `measured_effect: carryover_zero_in_sprint5`).
- **Консервативная гипотеза capacity на Sprint 6:** `6–8 SP` при нарезке всех карточек ≤ 3 SP и строгом WIP ≤ 1 (`H4-007` `3 SP` + `H4-008` `2 SP` + `GITHUB-002` `2 SP` + `ASSET-001` `2 SP` = `9 SP` по прямому поручению пользователя, stretch `0`).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated` (полный остаток квартала и двора уточняется в `H4-008`).

FORECAST_UPDATED_AFTER_SPRINT_5

## После Sprint 6 Review/Retro — 30.11.2026
Committed `9 SP` (`H4-007` `3 SP` + `ASSET-001` `2 SP` + `H4-008` `2 SP` + `GITHUB-002` `2 SP`), stretch `0`. Фактически закрыто: `implementation_done = 9 SP`, `carryover = 0 SP`.
- **Rolling implementation velocity (последние 3 цикла — Sprint 4/5/6):** `(1 + 6 + 9) / 3 = 5.33 SP/цикл` (по 6 циклам `4.17 SP/цикл`).
- **Консервативная гипотеза capacity на Sprint 7:** `8 SP` (`PERF-001` `3 SP` + `YARD-010A` `3 SP` + `YARD-010B` `2 SP`, все карточки ≤ 3 SP по `PROCESS-076`, фокус: оптимизация FPS и детализация двора дома №4).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_6

## После Sprint 7 Review/Retro — 02.12.2026
Committed `8 SP` (`PERF-001` `3 SP` + `YARD-010A` `3 SP` + `YARD-010B` `2 SP`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (`PERF-001` и `YARD-010A` `done` с подтверждённой пользовательской приёмкой; `YARD-010B` `needs_review` с `technical_verification: PASS`). Сверх плана создан полный Визуальный Атлас Референсов (`00_Admin/VISUAL_REFERENCE_ATLAS.md`, `300/326` уникальных фото, `418` связей `↔`, emergent, без ретро-SP).
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 5/6/7):** `(6 + 9 + 8) / 3 = 7.67 SP/цикл` (по 7 циклам `4.71 SP/цикл`).
- **Human-accepted / release throughput:** `6 SP` (`PERF-001` + `YARD-010A`) приняты пользователем в Sprint 7; `2 SP` (`YARD-010B`) ожидают живой проверки `Berezhki.exe` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 8:** `8 SP` (карточки ≤ `3 SP` по `PROCESS-076`, строгий `WIP ≤ 1`, фокус: PBR-текстуры двора/гаражей, речной/торцевые фасады дома №4 и окружение дома №6).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_7

## После Sprint 8 Review/Retro — 02.12.2026
Committed `8 SP` (`PROCESS-073` `1 SP` + `PROCESS-080` `2 SP` + `PROCESS-081` `1 SP` + `PROCESS-082` `1 SP` + `YARD-011` `3 SP`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (`5 SP` процессных задач `done` и закрыты в GitHub Issues; `3 SP` `YARD-011` `needs_review` с `technical_verification: PASS`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`). Сверх плана (emergent, без ретро-SP): GitHub Issues + Project #5 закреплён как единый источник задач (`ADR-0001` + `Tools/pull_github_backlog.mjs`, `75/75`, `0` расхождений).
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 6/7/8):** `(9 + 8 + 8) / 3 = 8.33 SP/цикл` (по 8 циклам `5.13 SP/цикл`; четыре спринта подряд с `carryover = 0 SP`).
- **Human-accepted / release throughput:** `5 SP` процессных задач закрыты и проверены инструментально; `3 SP` (`YARD-011`) и `2 SP` (`YARD-010B`) ожидают живой прогулки пользователя в `Berezhki.exe` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 9:** `8 SP` (100% продуктовый срез, все карточки ≤ `3 SP` по `PROCESS-076`: `H4-009` `3 SP` + `H4-010A` `3 SP` + `ENV-003A` `2 SP`).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_8

## После Sprint 9 Review/Retro — 02.12.2026
Committed `8 SP` (`PROCESS-083` `1 SP` + `H4-009` `3 SP` + `YARD-012` `2 SP` + `YARD-013` `2 SP`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (`PROCESS-083` `done` с автозакрытием Issue в GitHub; `H4-009`, `YARD-012`, `YARD-013` `needs_review` с `technical_verification: PASS`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`, `UNITY_EXIT_CODE=0`). Сверх плана (emergent, без ретро-SP): проведён метрический аудит двора (`COURTYARD_GEOMETRY_PROPORTIONS_AUDIT_2026-12-02.md`), выполнены все 5 метрических правок геометрии/расстояний двора и добавлена сквозная поддержка `_BumpMap` Normal Maps в PBR manifest v2 → Unity URP.
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 7/8/9):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 9 циклам `5.44 SP/цикл`; пять спринтов подряд `carryover = 0 SP`).
- **Human-accepted / release throughput:** `1 SP` (`PROCESS-083`) закрыт инструментально; `7 SP` (`H4-009`, `YARD-012`, `YARD-013`) + `5 SP` прошлых спринтов (`YARD-010B`, `YARD-011`) ожидают живой прогулки пользователя в `Berezhki.exe` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 10:** `8 SP` (`H4-010A` `3 SP` + `ENV-003A` `2 SP` + `YARD-014` `2 SP` + `PROCESS-084` `1 SP`, все ≤ `3 SP` по `PROCESS-076`).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_9

## После Sprint 10 Review/Retro — 02.12.2026
Committed `8 SP` (`PROCESS-084` `1 SP` + `YARD-015` `2 SP` + `YARD-017` `2 SP` + `YARD-016` `3 SP`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (`PROCESS-084` `done` с Policy-as-Code аудитом `COURTYARD_PROPORTIONS_AUDIT_PASS checks=7 errors=[]` и возвращением летней зелёной листвы деревьев в Unity URP; `YARD-015`, `YARD-017`, `YARD-016` `needs_review` с `technical_verification: PASS`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`, `UNITY_EXIT_CODE=0`, 9 eye-level Blender + 10 Unity URP кадров проверены глазами). Сверх плана (emergent, без ретро-SP): проведён 5-агентный роевой аудит со скиллами `AI workplace` (`00_Admin/SWARM_COURTYARD_AUDIT_SPRINT10_2026-12-02.md`), заведены 10 новых карточек в GitHub Backlog и поглощена `YARD-014` (без двойного счёта SP).
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 8/9/10):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 10 циклам `5.70 SP/цикл`; **шесть спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `1 SP` (`PROCESS-084`) закрыт инструментально; `7 SP` Sprint 10 (`YARD-015`, `YARD-017`, `YARD-016`) + `12 SP` прошлых спринтов (`YARD-010B`, `YARD-011`, `H4-009`, `YARD-012`, `YARD-013`) ожидают живой прогулки пользователя в `Berezhki.exe` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 11:** `8 SP` (все карточки ≤ `3 SP` по `PROCESS-076`; рекомендуется включить `QA-002` `1 SP` для снятия накопленной очереди `needs_review`, плюс на выбор пользователя: Вариант A — `H4-011` `3` + `YARD-018` `2` + `YARD-019` `2`, либо Вариант B — `H4-010A` `3` + `ENV-003A` `2` + `PROCESS-085` `1` + `YARD-020` `1`).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_10

## После Sprint 11 Review/Retro — 02.12.2026
Committed `8 SP` (`QA-002` `1 SP` + `H4-011` `3 SP` + `YARD-018` `2 SP` + `YARD-019` `2 SP`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (`QA-002` `done` — пошаговый чеклист приёмки двора `00_Admin/COURTYARD_HUMAN_ACCEPTANCE_SPRINT10.md`; `H4-011`, `YARD-018`, `YARD-019` `needs_review` с `technical_verification: PASS`, `H4011_VERIFY_APERTURES_PASS rays=342 neg=6 blockers=0`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=8 errors=[]`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`, `UNITY_EXIT_CODE=0`, 5 eye-level Blender + 5 Unity URP кадров проверены глазами). Сверх плана (emergent, без ретро-SP): добавлен 8-й Policy-as-Code инвариант позиции `V41` в экспортёр и pure-Python PNG writer без внешних зависимостей.
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 9/10/11):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 11 циклам `5.91 SP/цикл`; **семь спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `1 SP` (`QA-002`) закрыт инструментально; `7 SP` Sprint 11 (`H4-011`, `YARD-018`, `YARD-019`) + `19 SP` прошлых спринтов ожидают живой прогулки пользователя в `Berezhki.exe` по чеклисту `QA-002` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 12:** `8 SP` (`H4-010A` `3` + `ENV-003A` `2` + `PROCESS-085` `1` + `PROCESS-086` `1` + `YARD-020` `1`, все ≤ `3 SP` по `PROCESS-076`).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_11

## После Sprint 12 Review/Retro — 02.12.2026
Committed `8 SP` (`TOOLS-064` `2 SP` + `PROCESS-085` `1 SP` + `YARD-021` `2 SP` + `ENV-003A` `2 SP` + `PROCESS-086` `1 SP`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (`TOOLS-064`, `PROCESS-085`, `PROCESS-086` `done` с 14 unit-тестами PASS и живой бесплатной квитанцией OmniRoute `0` флагов; `YARD-021`, `ENV-003A` `needs_review` с `technical_verification: PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=10 errors=[]`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`, `UNITY_EXIT_CODE=0`, 7 eye-level Blender + 8 Unity URP кадров проверены глазами). Сверх плана (emergent, без ретро-SP): проведён 6-агентный роевой аудит (`Геодезист`, `Архитектор`, `Строитель`, `3D/Tech Artist`, `QA`, `PO` — `00_Admin/SWARM_AUDIT_SPRINT12_2026-12-02.md`), закрыты 2 скрытых строительных дефекта (`4с2` и 3-й гараж `2.97°`) и оформлена карточка `REF-066` (`waiting_source`) до видео пользователя.
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 10/11/12):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 12 циклам `6.08 SP/цикл`; **восемь спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `4 SP` (`TOOLS-064`, `PROCESS-085`, `PROCESS-086`) закрыты инструментально; `4 SP` Sprint 12 (`YARD-021`, `ENV-003A`) + `26 SP` прошлых спринтов ожидают живой прогулки пользователя в `Berezhki.exe` по чеклисту `QA-002` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 13:** `8 SP` (все карточки ≤ `3 SP` по `PROCESS-076`, после предварительного 6-агентного роевого аудита: `YARD-020` `1` + `H4-010A` `3` + `ENV-003B` `2` + `2 SP` слот по находкам Роя-13).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_12

## После Sprint 13 Review/Retro — 02.12.2026
Committed `8 SP` (`YARD-020` `1 SP` + `H4-010A` `3 SP` + `ENV-003B` `2 SP` + `H4-010B` `2 SP`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (`YARD-020` `done` с 5-источниковым решением `move_to_ENV-003`; `H4-010A`, `ENV-003B`, `H4-010B` `needs_review` с `technical_verification: PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=12 errors=[]`, `WALKABILITY_AUDIT_PASS checked=15 blocked=0`, `UNITY_EXIT_CODE=0`, 6 eye-level Blender + 6 Unity URP кадров проверены глазами). Сверх плана (emergent, без ретро-SP): проведён 6-агентный роевой аудит (`00_Admin/SWARM_AUDIT_SPRINT13_2026-12-02.md`), расширены `COURTYARD_PROPORTIONS_AUDIT` (`10→12`), `WALKABILITY_AUDIT` (`11→15`) и шрифт `FONT_5X7` (`courtyard_frame.py`), добавлен `ipv4first`+retry в `Tools/consultant.mjs`, подтверждён эффект `PROCESS-085` и `PROCESS-086` (живая бесплатная квитанция `gemma-4-E4B-it` `5ef155d4` с `0` флагов и `0` шума).
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 11/12/13):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 13 циклам `6.23 SP/цикл`; **девять спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `1 SP` (`YARD-020`) закрыт инструментально; `7 SP` Sprint 13 (`H4-010A`, `ENV-003B`, `H4-010B`) + `30 SP` прошлых спринтов (`37 SP` суммарно) ожидают живой прогулки пользователя в `Berezhki.exe` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 14:** `8 SP` (все карточки ≤ `3 SP` по `PROCESS-076`; приоритет — разблокировка `REF-066` `1 SP` по завтрашнему видео двора + `QA-003` `1 SP` живой приёмки + `YARD-022` `2 SP` монтаж `A07`/полировка + `ENV-003C` `3 SP` гранитная набережная + `1 SP` резерв).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_13

## После Sprint 14 Review/Retro — 08.12.2026
Committed `8 SP` (`QA-003` `1 SP` + `YARD-029` `2 SP` + `YARD-031` `3 SP` + `SEASON-001` `2 SP`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (`QA-003` `done` — актуальный 15-точечный пакет живой приёмки `00_Admin/HUMAN_ACCEPTANCE_PACKAGE_V2.md` с SHA-256 `Berezhki.exe`; `SEASON-001` `done` — разделение 17 Sapling-деревьев на `Bark` + `60` узлов `Season_Summer_Foliage` и `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0` без мутации `.blend`; `YARD-029` и `YARD-031` `needs_review` с `technical_verification: PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=14 errors=[]`, `WALKABILITY_AUDIT_PASS checked=15 blocked=0`, `UNITY_EXIT_CODE=0`, 5 eye-level Blender + 7 Unity URP кадров проверены глазами). Сверх плана (emergent, без ретро-SP): расширены `COURTYARD_PROPORTIONS_AUDIT` (`12→14`) и `render_eye_level_qa.py` (+6 камер), создан генератор 8 новых PBR-карт `Tools/generate_sprint14_textures.py`.
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 12/13/14):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 14 циклам `6.36 SP/цикл`; **десять спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `3 SP` (`QA-003`, `SEASON-001`) закрыты инструментально; `5 SP` Sprint 14 (`YARD-029`, `YARD-031`) + `37 SP` прошлых спринтов (`42 SP` суммарно) сведены в единую таблицу пакетного вердикта в `00_Admin/HUMAN_ACCEPTANCE_PACKAGE_V2.md` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 15:** `8 SP` (все карточки ≤ `3 SP` по `PROCESS-076`: `SEASON-002` `3 SP` + `SEASON-003` `3 SP` + `YARD-030` `2 SP`, Дневная Зима по умолчанию с переключением `F9` на Весну/Лето + доводка `4с2` и люка).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_14

## После Sprint 15 Review/Retro — 08.12.2026
Committed `34 SP` (`explicit user increase`: `VIS-004` `2` + `YARD-032` `3` + `H4-012` `3` + `YARD-035` `3` + `YARD-034` `3` + `YARD-033` `3` + `YARD-036` `3` + `YARD-037` `2` + `H4-010E` `3` + `H4-010F` `2` + `ENV-003G` `3` + `ENV-003H` `2` + `SEASON-005` `2`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 34 SP`, `carryover = 0 SP` (`VIS-004` `done` — ликвидированы белые треугольные «паруса» крон берёз `VIS004_BARK_SAIL_PRUNED remaining=0` и `EnableSmartLink=false`, дотегированы кусты до `122` сезонных узлов `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`; 12 продуктовых/визуальных карточек `YARD-032..037`, `H4-012`, `H4-010E/F`, `ENV-003G/H`, `SEASON-005` `needs_review` с `technical_verification: PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=14 errors=[]`, `THIN_COLLIDER_AUDIT 3/3`, `WALKABILITY_AUDIT_PASS checked=15 blocked=0`, `UNITY_EXIT_CODE=0`, `Berezhki.exe 302.65 MB`, все 18 свежих Unity 6 URP кадров осмотрены глазами, 4 дефекта пойманы и закрыты до финала, Senior Code Review PASS).
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 13/14/15):** `(8 + 8 + 34) / 3 = 16.67 SP/цикл` (искажено разовым `explicit user increase` `34 SP`; базовая устойчивая медиана S10–S14 = **`8.00 SP/цикл`**, по 15 циклам `8.20 SP/цикл`; **одиннадцать спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `2 SP` (`VIS-004`) закрыты инструментально; `32 SP` Sprint 15 (`YARD-032..037`, `H4-012`, `H4-010E/F`, `ENV-003G/H`, `SEASON-005`) + `42 SP` прошлых спринтов (`74 SP` суммарно) ожидают живой приёмки пользователя в `Builds/DistrictUnifiedV41/Berezhki.exe` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 16:** **`8 SP`** (возврат к устойчивой медиане после разового 34-SP рывка; все карточки ≤ `3 SP` по `PROCESS-076`: `SEASON-002` `3 SP` + `SEASON-003` `3 SP` + на выбор пользователя `SEASON-004` `2 SP` [Вечерняя Зима + URP Bloom к `F10`] или `YARD-030` `2 SP` [доводка `4с2`]).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_15

## После Sprint 16 Review/Retro — 08.12.2026
Committed `8 SP` (`SEASON-003` `3 SP` + `SEASON-002` `3 SP` + `SEASON-004` `2 SP`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (все 3 сезонно-суточные карточки `needs_review` с `technical_verification: PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=14 errors=[]`, `SEASON_GUARD_AUDIT_PASS seasonal_nodes=124 batched=0 colliders=0`, `SEASON002_CONTROLLER_CONFIGURED summer_nodes=121 winter_nodes=3 seasonal_mats=44`, `SEASON005_NIGHT_CONTROLLER_CONFIGURED emissive_mats=16`, `THIN_COLLIDER_AUDIT 3/3`, `WALKABILITY_AUDIT_PASS checked=15 blocked=0`, `Berezhki.exe 311.67 MB`, `UNITY_EXIT_CODE=0`, 8 парных Winter/Summer/Evening рендеров проверены глазами, Senior Code Review PASS).
- **Rolling implementation velocity (последние 3 завершённых цикла — Sprint 14/15/16):** `(8 + 34 + 8) / 3 = 16.67 SP/цикл` (искажено разовым `explicit user increase` Sprint 15 `34 SP`; устойчивая рабочая медиана = **`8.00 SP/цикл`**, по 16 циклам `8.19 SP/цикл`; **двенадцать спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `8 SP` Sprint 16 + `74 SP` прошлых спринтов (`82 SP` суммарно) ожидают живой приёмки пользователя в `Builds/DistrictUnifiedV41/Berezhki.exe` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 17:** **`8 SP`** (определяется по итогам обязательного 4-агентного межспринтового PBR-роя).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_16

## После Sprint 17 Review/Retro — 08.12.2026
Committed `8 SP` (`YARD-030` `2` + `VIS-002` `2` + `PLAY-073` `2` + `AUDIO-001` `2`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (все 4 карточки `needs_review` с `technical_verification: PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS 14/14`, `VIS002_SSAO_ADDED`, `SEASON_GUARD_AUDIT_PASS 126/0/0`, `THIN_COLLIDER_AUDIT 3/3`, **`WALKABILITY_AUDIT_PASS checked=23 blocked=0`**, `Berezhki.exe 312.46 MB`, `UNITY_EXIT_CODE=0`, свежие рендеры `4с2` Зима/Лето и подкупольник Radisson проверены глазами, Senior Code Review APPROVED).
- **Rolling implementation velocity (Sprint 15/16/17):** `(34 + 8 + 8) / 3 = 16.67 SP/цикл` (устойчивая рабочая медиана = **`8.00 SP/цикл`**, по 17 циклам `8.18 SP/цикл`; **тринадцать спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `8 SP` Sprint 17 + `82 SP` прошлых спринтов (`90 SP` суммарно) ожидают живой приёмки пользователя в `Berezhki.exe` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 18:** **`8 SP`** (уточняется 4-агентным межспринтовым PBR-роем; базовый ориентир — `PERF-002` `3` + `H4-010D` `3` + `YARD-022` `2`).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_17

## После Sprint 18 Review/Retro — 08.12.2026
Committed `8 SP` (`YARD-022` `2` + `H4-010D` `3` + `PERF-002` `3`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (все 3 карточки `needs_review` с `technical_verification: PASS`; поглощена `REF-067` без двойного счёта SP; `COURTYARD_PROPORTIONS_AUDIT_PASS 15/15`, **`EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`**, `H4010D_V41_APERTURE_CHECK 342/342`, `SEASON_GUARD_AUDIT_PASS 126/0/0`, `THIN_COLLIDER_AUDIT 3/3`, `WALKABILITY_AUDIT_PASS 23/23`, **`PERF002_UMBRA_BAKE occAssetBytes=1124184`**, `lod_groups=163`, `light_probes=40`, `reflection_probes=2`, `ground_cull_back=PASS`, `Berezhki.exe 312.54 MB`, `UNITY_EXIT_CODE=0`, свежие рендеры проверены глазами, Senior Code Review APPROVED).
- **Rolling implementation velocity (Sprint 16/17/18):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 18 циклам `8.17 SP/цикл`; **четырнадцать спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `8 SP` Sprint 18 + `90 SP` прошлых спринтов (`98 SP` суммарно) ожидают живой приёмки пользователя в `Berezhki.exe` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 19:** **`8 SP`** (уточняется 4-агентным межспринтовым PBR-роем; базовый ориентир — `REF-068` `1` + `ENV-003C` `3` + `ENV-003E` `2` + `QA-005` `2`).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_18

## После Sprint 19 Review/Retro — 08.12.2026
Committed `8 SP` (`REF-068` `1` + `ENV-003C` `3` + `ENV-003E` `2` + `QA-005` `2`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (`REF-068` и `QA-005` `done` с инструментальным PASS; `ENV-003C` и `ENV-003E` `needs_review` с `technical_verification: PASS`; `dimension_library.py` `524` записей PASS, `COURTYARD_PROPORTIONS_AUDIT_PASS 16/16`, `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`, `SEASON_GUARD_AUDIT_PASS 128/0/0`, `WALKABILITY_AUDIT_PASS 24/24`, `PERF002_UMBRA_BAKE occAssetBytes=1062980`, `Berezhki.exe 313.87 MB`, `UNITY_EXIT_CODE=0`, **`SMOKE_QA_PASS exit=0 dur=19.95s shots=6/6 gates=3 winter_vs_summer=21.081 winter_vs_evening=51.893`**, `0` ошибок `player.log`, Senior Code Review APPROVED).
- **Rolling implementation velocity (Sprint 17/18/19):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 19 циклам `8.16 SP/цикл`; **пятнадцать спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `3 SP` (`REF-068`, `QA-005`) закрыты инструментально; `5 SP` Sprint 19 (`ENV-003C`, `ENV-003E`) + `98 SP` прошлых спринтов (`103 SP` суммарно) ожидают живой приёмки пользователя в `Berezhki.exe` (`release_decision: dev_build_verified`).
- **Консервативная гипотеза capacity на Sprint 20:** **`8 SP`** (уточняется 4-агентным межспринтовым PBR-роем; базовый ориентир — `H4-010C` `3` + `ENV-003D` `3` + `PLAY-074` `2`).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_19

## После Sprint 20 Review/Retro — 09.12.2026
Committed `8 SP` (`BUG-001` `2` + `BUG-002` `2` + `BUG-003` `2` + `BUG-004` `2`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (все 4 P0-карточки `needs_review` с `technical_verification: PASS`, `ai_review: PASS_WITH_REMARKS` от 4-ролевого ревью-роя, `SEASON_WALL_GUARD_PASS unsafe_count=0`, `COURTYARD_PROPORTIONS_AUDIT_PASS 17/17`, `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`, `SEASON_GUARD_AUDIT_PASS 131/0/0`, `WALKABILITY_AUDIT_PASS 24/24`, `PERF002_UMBRA_BAKE occAssetBytes=1042264`, `UNITY_EXIT_CODE=0`, 12 зимних рендеров Blender + 12 зимних GPU-рендеров Unity осмотрены глазами, **`SMOKE_QA_PASS exit=0 dur=55.49s shots=6/6 gates=3/3 snowClipCount=6 maxSnowPeak=0.33 footstepGainScale=0.22`**, `0` ошибок `player.log`, Senior Code Review APPROVED).
- **Rolling implementation velocity (Sprint 18/19/20):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 20 циклам `8.15 SP/цикл`; **шестнадцать спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** живая сборка Sprint 15–19 была отклонена (`human_acceptance: rejected`); P0-реабилитация Sprint 20 (`8 SP`) находится в статусе `human_acceptance: pending`, `release_decision: hold_for_human_acceptance` и ожидает живой проверки пользователя в `Berezhki.exe`.
- **Консервативная гипотеза capacity на Sprint 21:** **`8 SP`** (уточняется 4-агентным межспринтовым PBR-роем; базовый ориентир — `VIS-005` `3` + `VIS-007` `2` + `VIS-008` `2` + `QA-006` `1` — погода, освещение под `Intel UHD Graphics 0x4628`, приёмы Сергея Носкова и 4 минорные полировки из Sprint 20 Review).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_20

## После Sprint 21 Review/Retro — 09.12.2026
Committed `8 SP` (`QA-006` `1` + `VIS-005` `3` + `VIS-007` `2` + `VIS-008` `2`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (все 4 карточки `needs_review` с `technical_verification: PASS`, `ai_review: PASS_WITH_REMARKS` от 4-ролевого ревью-роя; `VIS005_SHADER_COMPILE_PASS shaders=5`, `VIS007_POSTPROCESS_PASS components=5`, `SEASON_WALL_GUARD_PASS unsafe_count=0`, `SEASON_GUARD_AUDIT_PASS 131/0/0`, `WALKABILITY_AUDIT_PASS 24/24`, `PERF002_UMBRA_BAKE occAssetBytes=1042752 light_probes=88`, `Berezhki.exe 381 096 899` байт, 14 зимних GPU-кадров `12 день + 2 вечер` осмотрены глазами, **`SMOKE_QA_PASS exit=0 dur=36.22s shots=6/6 gates=3/3 diffs={'winter_vs_summer': 19.725, 'winter_vs_evening': 44.324} renderScale=0.92 spatialEmitterCount=4 maxSpatialAudioPeak=0.25`**, `0` ошибок `player.log`, unit-тесты `4/4 OK`).
- **Rolling implementation velocity (Sprint 19/20/21):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 21 циклу `8.14 SP/цикл`; **семнадцать спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `8 SP` Sprint 20 + `8 SP` Sprint 21 (`human_acceptance: pending`, `release_decision: hold_for_human_acceptance`) ожидают живой проверки пользователя в `Builds/DistrictUnifiedV41/Berezhki.exe`.
- **Консервативная гипотеза capacity на Sprint 22:** **`8 SP`** (уточняется 4-агентным межспринтовым PBR-роем; базовый ориентир — `VIS-006` `3 SP` [износ поверхностей, слякоть цоколей, контраст Roughness и бытовые микродетали Носкова] + `H4-010C` `3 SP` [речной фасад дома №4] или `ENV-003D` `3 SP` [мост Богдана Хмельницкого + реальный Radisson] + `2 SP` доводка 7 замечаний ревью-роя Sprint 21 [SRP Batcher CBUFFER, `LiftGammaGain` против crushed blacks, `ShadowCaster` в `WindFoliage`, пар `4с2` + осколок скамеек E4/E5]).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_21

## После Sprint 22 Review/Retro — 09.12.2026
Committed `8 SP` (`VIS-009` `2` + `VIS-006` `3` + `H4-010C` `3`), stretch `0`. Фактически закрыто по реализации: `implementation_done = 8 SP`, `carryover = 0 SP` (все 3 карточки `needs_review` с `technical_verification: PASS_WITH_WARNINGS`, `ai_review: CONCERNS_FOR_SPRINT23`, `human_acceptance: pending`; `VIS005_SHADER_COMPILE_PASS shaders=6`, `VIS005_VIS008_MATS weather_lit=18 wall_weathering=21 wind_foliage=15`, `VIS007_POSTPROCESS_PASS components=6`, `SEASON_WALL_GUARD_PASS unsafe_count=0`, `H4010C_RIVER_FACADE_PASS total_tris=3944 ds_window_hits=0`, `VIS006_4S2_SNOW_NORMALS_PASS`, `PBR20_WINTER_QA_CAPTURE_PASS count=17`, живой DX11 **`SMOKE_QA_PASS exit=0 dur=30.98s shots=6/6 gates=3/3 diffs={'winter_vs_summer': 23.026, 'winter_vs_evening': 34.544} wallWeatheringActive=true windShaderActive=true hasLiftGammaGain=true smoothedFps=11.9`**, `0` ошибок `player.log`, unit-тесты `4/4 OK`).
- **Rolling implementation velocity (Sprint 20/21/22):** `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 22 циклам `8.14 SP/цикл`; **восемнадцать спринтов подряд `carryover = 0 SP`**).
- **Human-accepted / release throughput:** `24 SP` Sprint 20–22 (`human_acceptance: pending`, `release_decision: hold_for_human_acceptance`) ожидают живой проверки пользователя в `Builds/DistrictUnifiedV41/Berezhki.exe`.
- **Консервативная гипотеза capacity на Sprint 23:** **`8 SP`** (фокус: `PERF-003` `3 SP` [оптимизация `11.9 → 30+ FPS` на `Intel UHD 0x4628` + Umbra] + `H4-010C-FIX` `2 SP` [2F тарелка/короба, водостоки вне балконов, стык пилонов] + `VIS-010` `3 SP` [клиппинг скамейки E5, direct specular, HDR плафоны пл. Европы, замена `nDrip` на текстуру шума]).
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.

FORECAST_UPDATED_AFTER_SPRINT_22

## После Sprint 23 Review/Retro · 11.12.2026

8 SP committed, 0 SP принято по DoD, carryover 8 SP. Диагностические артефакты и частичная реализация света имеют собственные receipts. Rolling implementation velocity S21–23 = (8 + 8 + 0)/3 = 5,33 SP. Предварительная capacity 5 SP. Два независимых инкремента: свет 2 SP, первый замер и одна проверяемая оптимизация PERF-003 3 SP. Три геометрические карточки ждут источника и не занимают WIP. Human-accepted capacity not_measured.

FORECAST_UPDATED_AFTER_SPRINT_23

## После Sprint 24 · 12.12.2026

S22–24 дают (8 + 0 + 0) / 3 = 2,67 SP. Рабочий прогноз 2 SP с учётом досрочного завершения. Вернуть 5 SP на уточнение. Приоритет одного прохода E5 в штатном Player. Пользовательская скорость не измерена.

FORECAST_UPDATED_AFTER_SPRINT_24

## Sprint 25 · 12.12.2026

Реализация 2 из 2 SP, перенос 0. S23–25 (0+0+2)/3 = 0,67 SP. Следующий эксперимент 1 SP, риск переноса повышен. Человеческая приёмка pending, выпусков 0. Прогноз рабочих дней not_estimated из-за досрочных закрытий и отсутствия сопоставимого времени.

FORECAST_UPDATED_AFTER_SPRINT_25

## Спринты с №26 · решение пользователя 12.12.2026

В каждый спринт брать ровно 10 разных задач без дополнительного резерва. WIP ≤ 1. SP и Fibonacci относятся только к истории до Sprint 25 включительно. Считать задачи по статусам, перенос, реализацию, человеческую приёмку и выпуск отдельно. Прогноз отражает фактическую пропускную способность. Правило заменяет прежние нормы объёма и оценивания.

После каждого PBR, Sprint Review и Retro перенести все наблюдения, принятые и отклонённые решения, улучшения, риски и вопросы в GitHub Issues и обновить зеркало BACKLOG.md. Дополнить связанную карточку или завести новую без дубля. Example Mapping — 🟡 цель, 🔵 правило, 🟢 конкретный пример проверки, 🔴 открытый вопрос. Оставить ссылку на отчёт события и источник. До регистрации события сверить полноту по пунктам. Автопроверка ссылки не заменяет сверку смысла.

## После Sprint 26 · 12.12.2026

Первая десятка без SP дала 1 done, 4 needs_review и 5 переносов. В следующем Planning выбрать 10 задач, WIP 1, без резерва. Мой прогноз при таком же размере — около пяти результатов до стадии внутренней проверки с низкой уверенностью. Прогноз приёмки и срока выпуска not_estimated. Для выбора десяти уменьшать размер проверяемого изменения. Приоритет у осей F, материалов G/H и проверки PROCESS-092. Приоритеты не заменяют планирование.

FORECAST_UPDATED_AFTER_SPRINT_26

## После Sprint 27 · 12.12.2026

До внутренней проверки дошли 6 из 10 против прогноза 5. Из шести выполнены две технические задачи, четыре визуальные ждут проверки. Мой прогноз на следующую десятку без SP при WIP 1 — 5–6 до внутренней проверки по результатам 26 и 27, уверенность низкая. Приёмка и выпуск not_estimated. Кандидаты — проёмы F, стекло H, торец D, PROCESS-092/093.

FORECAST_UPDATED_AFTER_SPRINT_27

## После Sprint 28 · 12.12.2026

До внутренней проверки дошли 6 из 10 при прогнозе 5–6. Последние три результата 5, 6, 6. Прогноз на Sprint 29 — 5–6 из 10 при WIP 1 без SP. Уверенность низкая из-за нестабильного света и локальных зависимостей. Приёмка и выпуск not_estimated.

FORECAST_UPDATED_AFTER_SPRINT_28

## После Sprint 29 · 13.12.2026
До внутренней проверки дошли 9 из 10 против прогноза 5–6. Последние три результата 6, 6, 9. Из-за замены задачи и семи открытых проверок прогноз Sprint 30 — 6–7 из десяти при WIP 1. Уверенность низкая. Приёмка игроком и выпуск not_estimated.

FORECAST_UPDATED_AFTER_SPRINT_29
