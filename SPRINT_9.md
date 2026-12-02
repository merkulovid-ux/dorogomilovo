# Sprint 9 — Речной/южный фасад дома №4 (`H4-010A`), дом №6 (`ENV-003A`), PBR Normal/Macro двора (`YARD-012`) и автозакрытие Issue (`PROCESS-083`)

Статус: Planning проведён `02.12.2026` после официального закрытия Sprint 8 (`SPRINT_8_REVIEW.md`, `SPRINT_8_RETROSPECTIVE.md`, `FORECAST_UPDATED_AFTER_SPRINT_8`), прохождения `Tools/sprint_process.py check --next 9` (`passed`) и межспринтового PBR (`00_Admin/PBR_BEFORE_SPRINT_9_2026-12-02.md`).

## Зачем — Sprint Goal
**Сделать узнаваемыми внешние фасады и окружение в `Berezhki.exe` (`H4-010A`: речной фасад «Трио-интерьер» и южный торец `Baxter`; `ENV-003A`: фасад дома №6 «Экономика» с окнами со стороны двора; `YARD-012`: Normal Map + Macro Variation для асфальта и газона) и автоматизировать закрытие GitHub Issues без `stateDrift` (`PROCESS-083`).**

## Таймбокс и capacity
- **Период:** `02.12.2026 – 16.12.2026` (`Europe/Moscow`).
- **Capacity:** `8 SP` (`PROCESS-083` `1 SP` + `H4-010A` `3 SP` + `ENV-003A` `2 SP` + `YARD-012` `2 SP`, stretch `0`; все карточки ≤ `3 SP` по `PROCESS-076`, rolling velocity Sprint 6–8 = `8.33 SP/цикл`).
- **Дисциплина:** `WIP ≤ 1`, GitHub Issues + Project #5 как единый источник задач (`ADR-0001`), `IID`, `grill-me` + `VISUAL_REFERENCE_ATLAS.md`, `PROCESS-077..083`, `Tools/render_eye_level_qa.py`.

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S9-01 | PROCESS-083 | 1 | Автоматическое закрытие GitHub Issue при `done` и проверка `pull_github_backlog.mjs --check` → `stateDrift: []` в `Tools/sync_github_project.mjs` + тест | todo |
| S9-02 | H4-010A | 3 | Речной фасад дома №4 (4-секционный витраж «Трио-интерьер», козырёк, цоколь) и южный торец (`Baxter`, наклонная оранжевая стенка спуска, жёлтая газовая труба) по Атласу в `DorogomilovoUnified.blend` → `Berezhki.exe` | todo |
| S9-03 | ENV-003A | 2 | Детализация видимого со двора фасада дома №6 («Экономика»: оконная сетка, цоколь, входной портик со стороны собачьей площадки) в `DorogomilovoUnified.blend` → `Berezhki.exe` | todo |
| S9-04 | YARD-012 | 2 | Процедурные бесшовные Normal Map и Macro Variation (анти-тайлинг) для `District Asphalt` и `District Grass` в Blender → Unity URP | todo |

## Definition of Done
- `PROCESS-083`: `node --test Tools/test_github_project_sync.mjs` → `PASS`, `node Tools/pull_github_backlog.mjs --check` → `stateDrift: []`.
- `H4-010A`, `ENV-003A`, `YARD-012`: сначала в `DorogomilovoUnified.blend` (`≤ 15 000` треуг. на блок, `UV0` 100%, `recalc_face_normals`), eye-level QA-рендеры (`Tools/render_eye_level_qa.py`), затем сборка `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked>=11 blocked=0`), свежие рендеры проверены глазами.
- `Tools/sprint_process.py current` → `passed`, GitHub Issues + Project #5 синхронизированы (`0` дрейфа), зелёный CI.
