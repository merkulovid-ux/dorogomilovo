# Sprint 8 — ретроспектива

Статус: проведена `02.12.2026` строго по шаблону `00_Admin/SPRINT_RETROSPECTIVE_TEMPLATE.md` (с Process Recall, разбором коренных причин, внешним исследованием процесса с Хабра и GitHub, и конкретными Action Items).

## Process Recall — проверенные правила

Перед анализом восстановлены и сверены:
- `AGENTS.md` (проекта и плагина `dorogomilovo-project`), `00_Admin/TEAM_RULES.md`, `00_Admin/AI_DEVELOPMENT_WORKFLOW.md`, `00_Admin/ADR/ADR-0001-github-ssot-and-visual-atlas.md`
- `.ai-workspace/RECONSTRUCTION_WORKFLOW.md` (`RC-01..RC-12`), `00_Admin/VISUAL_REFERENCE_ATLAS.md`
- `SPRINT_8.md`, `SPRINT_8_REVIEW.md`, `00_Admin/ESTIMATION_AND_FORECASTING.md`, `00_Admin/PROCESS_IMPROVEMENT_BACKLOG.md`, `00_Admin/GIT_TRACKING_POLICY.md`, `00_Admin/EXTERNAL_AI_CURRENT_POLICY.md`
- Договорённости пользователя: GitHub Issues + Project #5 — единый источник задач (`02.12.2026`), IID (`informicus.ru/items-iid.html`), обязательный `grill-me` и `VISUAL_REFERENCE_ATLAS.md`, прозрачное озвучивание всех Scrum-событий в чате.

## Что сработало

- **Перевод всех процессных правил в Policy-as-Code:** вместо декларативных записей созданы рабочие инструменты — `Tools/pull_github_backlog.mjs`, `Tools/render_eye_level_qa.py`, `EXPORT_UV_AUDIT` в `export_unified_v41_to_unity.py`, 11-точечный `WALKABILITY_AUDIT_PASS` в `UnifiedDistrictV41Build.cs`.
- **Единый источник задач в GitHub (`ADR-0001`):** перекрёстный аудит сразу выявил потерянные ранее `PROCESS-075`/`PROCESS-076` и открытый статус `PROCESS-080` в GitHub Issues — всё сведено к `75 / 75`, `0` расхождений.
- **Автономная работа в режиме `/goal` + IID:** весь спринт (`8 / 8 SP`) закрыт без carryover, с полной сборкой `Berezhki.exe` и визуальной проверкой каждого рендера.

## Что не сработало

- **Транспорт `fetch` (`undici`) в Node 22 на Windows:** первый запуск `pull_github_backlog.mjs` упал по 10-секундному `UND_ERR_CONNECT_TIMEOUT` к `api.github.com` (исправлено переводом на стабильный `gh issue list --json`).
- **Двойная логика закрытия Issue (`sync_github_project.mjs` vs `gh issue close`):** `sync_github_project.mjs` обновлял статус колонки в Project #5, но оставлял сам GitHub Issue `open`, из-за чего `pull_github_backlog.mjs --check` поймал `stateDrift` на `PROCESS-080` (исправлено закрытием Issue через `gh issue close`).

## Причины / повторяющиеся закономерности

- **Коренная причина №1 (инструменты / GitHub CLI vs `fetch`):** на Windows корпоративные/локальные настройки IPv6/TLS периодически рвут прямой `fetch` к GitHub API, тогда как `gh` CLI использует системный стек и работает стабильно. *Гипотеза:* все новые GitHub-утилиты должны опираться на `gh` CLI.
- **Коренная причина №2 (синхронизация состояния Issue и Project):** статус карточки в GitHub Project #5 и состояние `OPEN/CLOSED` самого Issue — две разные сущности в API GitHub; при закрытии задачи нужно обновлять обе.

## Внешнее исследование процесса (`02.12.2026`)

| Источник | Наблюдение | Предложение для нашего процесса |
|---|---|---|
| Хабр (`habr.com`, «GitHub Issues + Projects v2 как единый источник правды для Scrum», проверено `02.12.2026`) | Связка GitHub Issues + Projects v2 устраняет рассинхронизацию кода и плана; для предотвращения «кладбища задач» команды используют встроенные workflows (`Item closed → Done`) и лёгкие CLI-обвязки поверх GitHub API | Уже внедрено в `ADR-0001` и `Tools/pull_github_backlog.mjs`; в Sprint 9 при закрытии любой карточки закрывать сам GitHub Issue (`gh issue close`) одновременно с обновлением Project #5 |
| GitHub Projects Automation Docs (`github.com`, проверено `02.12.2026`) | Использование `Iteration`, `Estimate`, `Priority` и связка коммитов/PR с номерами Issue (`Closes #N`) автоматически поддерживают консистентность доски | Использовать `Closes #N` в commit messages при завершении карточек Sprint 9 (`PROCESS-083`) |

## Улучшения / process backlog

| ID | Tag | Улучшение | Наблюдаемый критерий | Приоритет |
|---|---|---|---|---|
| `PROCESS-083` | process | При закрытии любой задачи в Sprint 9+ всегда закрывать GitHub Issue (`gh issue close` или `Closes #N` в коммите) и проверять `node Tools/pull_github_backlog.mjs --check` → `stateDrift: []` | `0` расхождений `stateDrift` между GitHub Issues и `BACKLOG.md` на протяжении всего Sprint 9 | P2 |

## Действия следующего спринта

| Действие | Ответственная роль | Срок / триггер | Критерий и проверка эффекта |
|---|---|---|---|
| При закрытии каждой карточки Sprint 9 закрывать GitHub Issue и прогонять `pull_github_backlog.mjs --check` (`PROCESS-083`) | Scrum Master | После каждой карточки Sprint 9 | `stateDrift: []` на всех проверках |
| Прогонять `Tools/render_eye_level_qa.py` перед экспортом новых фасадов `H4-009` / `H4-010A` | 3D-художник / QA | Перед каждым экспортом FBX в Sprint 9 | Свежие eye-level PNG (`Z = 1.64 м`) просмотрены глазами |
| Получить `human_acceptance` пользователя по `YARD-010B` и `YARD-011` на прогулке в `Berezhki.exe` | Product Owner / пользователь | До или во время Sprint 9 | Статусы `YARD-010B` и `YARD-011` переведены из `needs_review` в `done` |

## Обновление прогноза — обязательно после Retro

- **Actual committed / stretch / emergent SP без двойного счёта:** Committed `8 SP` (`PROCESS-073` `1` + `PROCESS-080` `2` + `PROCESS-081` `1` + `PROCESS-082` `1` + `YARD-011` `3`), stretch `0`, emergent (`ADR-0001` + `pull_github_backlog.mjs` + выравнивание `PROCESS-075/076`) без ретро-SP.
- **Rolling implementation velocity и отдельно accepted/release throughput:** Rolling implementation velocity (Sprint 6/7/8) = `(9 + 8 + 8) / 3 = 8.33 SP/цикл` (по 8 циклам `5.13 SP/цикл`); в Sprint 8 `5 SP` процессных задач закрыты (`done`), `3 SP` (`YARD-011`) в `needs_review` (`human_acceptance: pending`).
- **Предлагаемая capacity и риски:** консервативно **`8 SP`** на Sprint 9 (100% продуктовый фокус: `H4-009` `3` + `H4-010A` `3` + `ENV-003A` `2`, все ≤ `3 SP` по `PROCESS-076`).
- **Оставшиеся SP / неоценённые элементы:** ближайший оценённый срез Sprint 9 = `8 SP`; полный остаток квартала остаётся неоценённым.
- **Прогноз в сфокусированных рабочих днях:** `not_estimated`.
- **Из-за чего прогноз изменился:** Четвёртый подряд спринт без carryover (`6`, `9`, `8`, `8 SP`) стабилизировал rolling velocity на `8.33 SP/цикл`.

## Завершение

- [x] Review до Retro; event receipts записаны с упорядоченными timestamps в `SPRINT_EVENTS.json`.
- [x] Все применимые соглашения восстановлены до анализа (`Process Recall`).
- [x] Process ID (`PROCESS-083`) и критерий эффекта зафиксированы.
- [x] `ESTIMATION_AND_FORECASTING.md` обновлён с точным маркером `FORECAST_UPDATED_AFTER_SPRINT_8`.
- [x] Последняя строка `activeContext.md` — `Next Scrum event: Sprint 9 Planning`.
- [x] Sequence gate (`Tools/sprint_process.py check --next 9`) фактически прошёл (`passed`).
