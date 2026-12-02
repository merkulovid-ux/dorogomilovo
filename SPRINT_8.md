# Sprint 8 — Все процессные улучшения (`PROCESS-073/080/081/082`) и PBR-текстурирование двора (`YARD-011`)

Статус: Planning проведён `02.12.2026` после официального закрытия Sprint 7 (`SPRINT_7_REVIEW.md`, `SPRINT_7_RETROSPECTIVE.md`, `FORECAST_UPDATED_AFTER_SPRINT_7`), прохождения `Tools/sprint_process.py check --next 8` (`passed`) и межспринтового PBR (`00_Admin/PBR_BEFORE_SPRINT_8_2026-12-02.md`). По прямому поручению пользователя в спринт включены **все открытые процессные задачи** (`5 SP`) плюс продуктовый срез двора (`3 SP`).

## Зачем — Sprint Goal
**Закрыть все открытые процессные долги (`PROCESS-073`, `PROCESS-080`, `PROCESS-081`, `PROCESS-082` — защита пайплайна Blender → Unity, интеграция практик `AI workplace`, обязательный eye-level QA и расширенный `WALKABILITY_AUDIT_PASS`) и перевести двор дома №4 на реалистичные PBR-текстуры (`YARD-011`: асфальт с разметкой, газон, брусчатка, ворота средних гаражей, кровля `4с2`) в `DorogomilovoUnified.blend` → `Berezhki.exe`.**

## Таймбокс и capacity
- **Период:** `02.12.2026 – 16.12.2026` (`Europe/Moscow`).
- **Capacity:** `8 SP` (`PROCESS-073` `1 SP` + `PROCESS-080` `2 SP` + `PROCESS-081` `1 SP` + `PROCESS-082` `1 SP` + `YARD-011` `3 SP`, stretch `0`; все карточки ≤ `3 SP` по `PROCESS-076`, rolling velocity Sprint 5–7 = `7.67 SP/цикл`).
- **Дисциплина:** `WIP ≤ 1`, `IID` (`informicus.ru/items-iid.html`), `grill-me` + `VISUAL_REFERENCE_ATLAS.md`, `PROCESS-077` (Blender-first), `PROCESS-078`, `PROCESS-079`, синхронизация GitHub Project #5.

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S8-01 | PROCESS-073 | 1 | Закрепить и автоматизировать правило проверки гипотезы причины визуального дефекта до полной правки (диагностический чек-лист + запись в `00_Admin/TEAM_RULES.md` и `PROCESS_IMPROVEMENT_BACKLOG.md`) | done |
| S8-02 | PROCESS-080 | 2 | Аудит `C:\Users\U_M16X2\Documents\AI workplace` и перенос релевантных бесплатных практик/шаблонов в `DorogomilovoUnity` с отчётом и обновлением правил | done |
| S8-03 | PROCESS-081 | 1 | Обязательный eye-level (`Z = 1.64 м`) Blender QA-рендер для всех заборов, ворот, проёмов и фасадов до экспорта в Unity (скрипт-помощник `Tools/render_eye_level_qa.py` + фиксация в правилах) | done |
| S8-04 | PROCESS-082 | 1 | Расширенный автоаудит `THIN_COLLIDER_AUDIT` + `WALKABILITY_AUDIT_PASS` (добавить точки внутри собачьей площадки, у входа `4с2` и у 3-го гаража; `checked >= 10`) + обязательный `recalc_face_normals` на экспорте | done |
| S8-05 | YARD-011 | 3 | PBR-текстурирование двора (тайловый асфальт с разметкой парковки, газон, брусчатка, металлические ворота и швы на средних гаражах, детали кровли `4с2`) в `DorogomilovoUnified.blend` → `Berezhki.exe` (`≤ 15 000` треуг., `UV0` 100%, eye-level QA) | needs_review |

## Definition of Done
- Каждая процессная карточка (`PROCESS-073/080/081/082`) подкреплена реальным артефактом (скрипт/проверка/обновлённый документ), а не только текстом.
- `YARD-011`: сначала в `DorogomilovoUnified.blend`, затем в `Berezhki.exe`, eye-level QA-рендеры проверены глазами, `UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked>=10 blocked=0`.
- `Tools/sprint_process.py current` → `passed`, `node Tools/sync_github_project.mjs` выполнен, зелёный GitHub Actions CI.
