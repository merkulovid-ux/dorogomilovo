# Sprint 11 — ретроспектива

Статус: проведена `02.12.2026` строго по шаблону `00_Admin/SPRINT_RETROSPECTIVE_TEMPLATE.md` (с Process Recall, разбором коренных причин, внешним исследованием процесса с Хабра по безопасному рефакторингу/миграции на контрактах и конкретными Action Items).

## Process Recall — проверенные правила

Перед анализом восстановлены и сверены:
- `AGENTS.md` (проекта и плагина `dorogomilovo-project`), `00_Admin/TEAM_RULES.md`, `00_Admin/AI_DEVELOPMENT_WORKFLOW.md`, `00_Admin/ADR/ADR-0001-github-ssot-and-visual-atlas.md`
- `.ai-workspace/RECONSTRUCTION_WORKFLOW.md` (`RC-01..RC-12`), `00_Admin/VISUAL_REFERENCE_ATLAS.md`
- `SPRINT_11.md`, `SPRINT_11_REVIEW.md`, `00_Admin/COURTYARD_HUMAN_ACCEPTANCE_SPRINT10.md`, `00_Admin/ESTIMATION_AND_FORECASTING.md`, `00_Admin/PROCESS_IMPROVEMENT_BACKLOG.md`, `00_Admin/GIT_TRACKING_POLICY.md`, `00_Admin/EXTERNAL_AI_CURRENT_POLICY.md`
- Договорённости пользователя: запуск следующего спринта (Вариант A — внутренний двор и перенос `V41`), обязательный `grill-me` с просмотром реальных фото до моделирования, `WIP ≤ 1`, GitHub Issues + Project #5 как единый источник задач, подробное озвучивание Review/Retro/Forecast/PBR в чате.

## Что сработало

- **«Скучный рефакторинг» через восстановление чистого baseline + автоконтракт `PROCESS-075` (`H4-011`):** вместо хрупкого ручного латания старого выреза на Подъезде №2 мы подтянули 14 неразрезанных базовых мешей дома №4 из `before-v41-mount.blend`, переиспользовали проверенные функции `mount_v41_into_unified.py` на новой матрице `doors[2]` и прогнали независимый 342-лучевой тест `verify_unified_v41_mount.py` прямо внутри скрипта — `H4-011` прошёл с первого раза (`rays=342 neg=6 blockers=0`, `crossing_unresolved={}`).
- **Обязательный `grill-me` по реальным панорамам (`P008-S/W`, `gallery22`, `A-06`, `A-08`, `P001-DOWN`):** просмотр оригинальных фото сразу дал точный облик северного синего забора, вентшахты с решёткой, цепочки белых полусфер, знака «Кирпич», дорожки `A-08` со скамьёй и разметки `06`.
- **Чистый pure-Python PNG writer (`struct` + `zlib`):** после быстрого обнаружения отсутствия `PIL` во встроенном Python Blender 5.2 переход на pure-Python генерацию текстур сделал все скрипты 100% автономными.
- **Расширение `COURTYARD_PROPORTIONS_AUDIT` до `8/8` инвариантов:** перенос `V41` на Подъезд №5 теперь защищён автоматическим Policy-as-Code гейтом на каждом экспорте.

## Что не сработало

- **Расхождение локального `ORIGIN` между скриптами Sprint 10 и Sprint 11:** в `build_sprint10` использовалась опора `Door 01` (`(-31.85, -40.27)`), а в `build_sprint11` — `(-38.685, -45.324)` (разница `ΔS = 7.9 м`), из-за чего `Parking 06` в первом прогоне попала на край газона палисадника (поймано глазами и исправлено до закрытия).
- **Путаница знака `+AXIS_ALONG` при центрировании таблички «ПОДЪЕЗД 2»:** при взгляде на дворовой фасад дома №4 вектор `+AXIS_ALONG` (на север) направлен **влево**, а не вправо — поправка `+0.34 м` увела табличку к левому косяку (зафиксировано честно в известных ограничениях, исправить на `-0.55 м` в следующей правке дома №4).
- **Импорт `PIL` во встроенном Python Blender 5.2:** лишний фальстарт на 10 секунд из-за предположения о наличии Pillow в окружении Blender.
- **Третий спринт подряд OmniRoute AI Horde в статусе `not_run`:** при `396` доступных моделях обе модели из старого allowlist не рекламируются — `PROCESS-086` созрела для обязательного включения в Sprint 12.

## Причины / повторяющиеся закономерности

- **Коренная причина №1 (дублирование констант локальной системы координат `(ORIGIN, AXIS_ALONG, AXIS_OUT)` в каждом новом скрипте):** копирование констант из памяти вместо импорта из единого модуля привело и к сдвигу `Parking 06` на `7.9 м`, и к ошибке знака у таблички №2. *Гипотеза:* в рамках `PROCESS-085` вынести единый модуль `Tools/courtyard_frame.py` (канонический `ORIGIN`, `AXIS_ALONG`, `AXIS_OUT`, `right_facing_house4 = -AXIS_ALONG`, `write_rgb_png`) и запретить хардкодить систему координат в новых скриптах.
- **Коренная причина №2 (отсутствие живого обновления allowlist OmniRoute):** статический список из 2 моделей AI Horde не выдерживает динамической ротации воркеров. *Гипотеза:* выполнить `PROCESS-086` (`1 SP`) в Sprint 12 — обновить allowlist и проверить живую квитанцию `check_consultant_receipts.mjs`.

## Внешнее исследование процесса (`02.12.2026`)

| Источник | Наблюдение | Предложение для нашего процесса |
|---|---|---|
| Хабр (`habr.com`, «Рефакторинг и миграция архитектуры без регрессий: контракты, golden master и скучный рефакторинг», проверено `02.12.2026`) | При переносе сложного модуля в живой системе ключ к нулю регрессий — «скучный рефакторинг» (один тип изменения за раз без смешивания с переделкой внутренностей), опора на эталонный `golden master` и жёсткие автоконтракты на входе/выходе | Подтверждено успехом `H4-011`: чистый перенос `V41` из `before-v41-mount.blend` (golden master) + автоконтракт `342/342` лучей и `COURTYARD_PROPORTIONS_AUDIT 8/8` дали нулевой регресс с первого прогона |

## Улучшения / process backlog

| ID | Tag | Улучшение | Наблюдаемый критерий | Приоритет |
|---|---|---|---|---|
| `PROCESS-085` | process | Вынести единый координатный/PNG helper (`Tools/courtyard_frame.py`), добавить автоконтроль замкнутых 3D-слабов/нормалей (`signed_volume > 0`), UV-базиса табличек и pre-prop инвентаризации в экспортёр | Все новые скрипты импортируют единый `courtyard_frame.py`; `0` ошибок знака `ORIGIN`/`AXIS_ALONG` и `0` backface-граней | P1 (кандидат Sprint 12) |
| `PROCESS-086` | process | Актуализация allowlist бесплатных моделей AI Horde в `Tools/consultant.mjs` и `EXTERNAL_AI_CURRENT_POLICY.md` по живому каталогу OmniRoute | `Tools/consultant.ps1 models` показывает ≥ 2 модели с `advertised: true` + живая квитанция `PASS` | P1 (кандидат Sprint 12) |

## Действия следующего спринта

| Действие | Ответственная роль | Срок / триггер | Критерий и проверка эффекта |
|---|---|---|---|
| Выполнить `PROCESS-085` (`1 SP`, включая единый `Tools/courtyard_frame.py` + поправку центра таблички «ПОДЪЕЗД 2» на `-0.55 м`) | Tech Artist / QA | Начало Sprint 12 | `Plaque Entrance 2` строго по центру двери на рендере + единый `courtyard_frame.py` |
| Выполнить `PROCESS-086` (`1 SP`) и вернуть живой бесплатный советнический review OmniRoute | Scrum Master / Tools | Sprint 12 | Живой ответ и валидная квитанция через `check_consultant_receipts.mjs` |
| Получить реальный вердикт пользователя по чеклисту `00_Admin/COURTYARD_HUMAN_ACCEPTANCE_SPRINT10.md` и переключиться на внешний контур (`H4-010A`, `ENV-003A`, `YARD-020`) | Product Owner / Пользователь | Sprint 12 | Снятие очереди `needs_review` по двору + узнаваемые речной фасад и дом №6 |

## Обновление прогноза — обязательно после Retro

- **Actual committed / stretch / emergent SP без двойного счёта:** Committed `8 SP` (`QA-002` `1` + `H4-011` `3` + `YARD-018` `2` + `YARD-019` `2`), stretch `0`, emergent (8-й инвариант `COURTYARD_PROPORTIONS_AUDIT`, pure-Python PNG генератор) без ретро-SP.
- **Rolling implementation velocity и отдельно accepted/release throughput:** Rolling implementation velocity (Sprint 9/10/11) = `(8 + 8 + 8) / 3 = 8.00 SP/цикл` (по 11 циклам `5.91 SP/цикл`; **семь спринтов подряд `carryover = 0 SP`**). В Sprint 11 `1 SP` (`QA-002`) закрыт (`done`), `7 SP` продуктовых карточек (`H4-011`, `YARD-018`, `YARD-019`) в `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Предлагаемая capacity и риски:** консервативно **`8 SP`** на Sprint 12 (`H4-010A` `3` + `ENV-003A` `2` + `PROCESS-085` `1` + `PROCESS-086` `1` + `YARD-020` `1`, все ≤ `3 SP` по `PROCESS-076`; главный риск — накопление `26 SP` карточек в `needs_review` без живого обхода `Berezhki.exe` пользователем).
- **Оставшиеся SP / неоценённые элементы:** подготовленный срез Sprint 12 = `8 SP`; полный остаток квартала остаётся неоценённым.
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.
- **Из-за чего прогноз изменился:** Седьмой подряд спринт с `carryover = 0 SP` (`6`, `9`, `8`, `8`, `8`, `8`, `8 SP`) подтвердил высокостабильную rolling implementation velocity `8.00 SP/цикл` даже на сложных архитектурных миграциях (`H4-011`).

## Завершение

- [x] Review до Retro; event receipts записаны с упорядоченными timestamps в `SPRINT_EVENTS.json`.
- [x] Все применимые соглашения восстановлены до анализа (`Process Recall`).
- [x] Process IDs (`PROCESS-085`, `PROCESS-086`) и критерии эффекта зафиксированы.
- [x] `ESTIMATION_AND_FORECASTING.md` обновлён с точным маркером `FORECAST_UPDATED_AFTER_SPRINT_11`.
- [x] Последняя строка `activeContext.md` — `Next Scrum event: Sprint 12 Planning`.
- [x] Sequence gate (`Tools/sprint_process.py check --next 12`) фактически прошёл (`passed`).
