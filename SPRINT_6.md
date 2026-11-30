# Sprint 6 — Правка кладки и подъездов 1–6, CC0-объекты в Blender, ревизия Example Mapping и GitHub 100%

Статус: Planning проведён `30.11.2026` после прохождения `Tools/sprint_process.py check --next 6` (`passed`) по прямому поручению пользователя после проверки `Builds/DistrictUnifiedV41/Berezhki.exe`.

## Зачем — Sprint Goal
**Устранить визуальные замечания пользователя в `DorogomilovoUnified.blend` (кладка бортика у лавки `Q07` и обновление подъездов 1–4, 6), подключить легальные бесплатные CC0 3D-объекты и уточнить ориентиры (Киевский вокзал, мост Богдана Хмельницкого) сначала в Blender, обновить `BACKLOG.md` по всем фото в Example Mapping, настроить GitHub/Project #5 на 100% как в Dogapp и пересобрать `Berezhki.exe` в Unity 6 URP.**

## Таймбокс и capacity
- **Период:** `30.11.2026 – 14.12.2026` (`Europe/Moscow`).
- **Capacity:** `9 SP` (прямой выбор пользователя из 4 задач ≤ 3 SP каждая по `PROCESS-076`: `H4-007` `3 SP` + `ASSET-001` `2 SP` + `H4-008` `2 SP` + `GITHUB-002` `2 SP`, stretch `0`).
- **Дисциплина:** `WIP ≤ 1`, `PROCESS-077` (Blender-first), `PROCESS-078` (экспорт по коллекциям).

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S6-01 | H4-007 | 3 | Исправлена кладка и UV бортика у лавки (`Q07`/`E12`) с запечённой персиково-кирпичной картой; подъезды `01, 02, 03, 04, 06` обновлены в `DorogomilovoUnified.blend` до детальной группы V41 (исключения: ящики только у входа 1, зашивки только у входа 5); пересобран Unity 6 URP + `Berezhki.exe` | needs_review |
| S6-02 | ASSET-001 | 2 | Бесплатные CC0 3D-объекты (Poly Haven: фонари, урны, люки, шкаф, камеры, кустарники, авто) подключены в `DorogomilovoUnified.blend` + `ATTRIBUTIONS.md`; проверен поиск моделей Киевского вокзала и моста Богдана Хмельницкого, уточнены их силуэты по панорамам 2025/2026; всё перенесено в Unity | needs_review |
| S6-03 | H4-008 | 2 | Повторная ревизия всех 13 фотокаталогов `References/` (572 изображения и обзоры); обновлены истории, правила, примеры и открытые вопросы в `BACKLOG.md` (Example Mapping) и `00_Admin/BACKLOG_ESTIMATES.json` | done |
| S6-04 | GITHUB-002 | 2 | GitHub и Project #5 настроены на 100% по стандарту Dogapp: 5-колоночный `Status`, поля `Priority`/`Size`/`Estimate`/`Iteration`, все labels, Milestones `Sprint 1..6`, `.github/workflows/ci.yml`, шаблоны Issue/PR, `README.md`, обновлённый `Tools/sync_github_project.mjs` + тест и идемпотентный sync | done |

## Definition of Done
- `H4-007`: свежие рендеры из Blender и Unity подтверждают правильную горизонтальную перевязку кирпича вдоль всех граней `Q07` через угол и обновлённые подъезды 1–6 с сохранёнными исключениями; `Builds/DistrictUnifiedV41/Berezhki.exe` собран с `0` ошибок.
- `ASSET-001`: все подключённые внешние объекты имеют лицензию CC0, учтены в `ATTRIBUTIONS.md`, подключены сначала в `DorogomilovoUnified.blend`, затем экспортированы в Unity 6 URP; поиск моделей Киевского вокзала и моста зафиксирован честно.
- `H4-008`: `BACKLOG.md` в формате Example Mapping отражает полный фотоаудит всех каталогов `References/`.
- `GITHUB-002`: `node --test Tools/test_github_project_sync.mjs` PASS, CI workflow и шаблоны запушены в `merkulovid-ux/dorogomilovo`, Project #5 синхронизирован идемпотентно со всеми полями и метками Dogapp.
- `Tools/sprint_process.py current` → `passed`.
