# Sprint 9 — Фокус на внутреннем дворе: дворовые подъезды 1–6 (`H4-009`), PBR-рельеф и бордюры (`YARD-012`), детали двора (`YARD-013`) и автозакрытие Issue (`PROCESS-083`)

Статус: завершён `02.12.2026` (`8 / 8 SP` реализовано, `carryover = 0 SP`; `PROCESS-083` `done`, `H4-009` / `YARD-012` / `YARD-013` + 5 метрических правок двора `needs_review` с `technical_verification: PASS` и `WALKABILITY_AUDIT_PASS checked=11 blocked=0`; Review, Retro, Forecast и PBR перед Sprint 10 оформлены).

## Зачем — Sprint Goal
**Довести внутренний двор и дворовой фасад дома №4 в `Berezhki.exe` до высокой узнаваемости по `VISUAL_REFERENCE_ATLAS.md` и метрическому аудиту (`COURTYARD_GEOMETRY_PROPORTIONS_AUDIT_2026-12-02.md`: 5 правок геометрии/расстояний двора; `H4-009`: реальная нумерация и детали подъездов 1–6; `YARD-012`: Normal Map + Macro Variation асфальта/газона и бордюры проезда; `YARD-013`: озеленение у Балерин/4с2, лавка и урна собачьей площадки по `A-07`, ребристые крыши гаражей и жёлтая ромбовидная панель `A-01`) и закрыть риск `stateDrift` в GitHub (`PROCESS-083`).**

## Таймбокс и capacity
- **Период:** `02.12.2026 – 16.12.2026` (`Europe/Moscow`).
- **Capacity:** `8 SP` (`PROCESS-083` `1 SP` + `H4-009` `3 SP` + `YARD-012` `2 SP` + `YARD-013` `2 SP`, stretch `0`; все карточки ≤ `3 SP` по `PROCESS-076`, rolling velocity Sprint 6–8 = `8.33 SP/цикл`).
- **Дисциплина:** `WIP ≤ 1`, GitHub Issues + Project #5 — единый источник задач (`ADR-0001`), `IID`, `grill-me` + `VISUAL_REFERENCE_ATLAS.md`, `PROCESS-077..083`, `Tools/render_eye_level_qa.py`.

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S9-01 | PROCESS-083 | 1 | Автоматическое закрытие GitHub Issue (`state: "closed"`, `state_reason: "completed"`, `stateUpdated`) в `Tools/sync_github_project.mjs` + согласование меток в `Tools/pull_github_backlog.mjs` + тест (`PASS`) → `stateDrift: []` | done |
| S9-02 | H4-009 | 3 | Индивидуальная привязка дворовых подъездов 1–6 по реальной нумерации `1→6` (север→юг из Атласа): читаемые эмалированные таблички «ПОДЪЕЗД 1..6», поручни, швеллеры-пандусы, урны, перенос уникальных ящиков строго на реальный Подъезд №1 (`564 / 15 000` треуг.) | needs_review |
| S9-03 | YARD-012 | 2 | Процедурные бесшовные Normal Map + Macro Variation (анти-тайлинг) для `District Asphalt` и `District Grass` в Blender и Unity URP (`_BumpMap` / `_NORMALMAP`) + бетонные бордюры вдоль дворового проезда и поворота к гаражам (`336 / 15 000` треуг.) | needs_review |
| S9-04 | YARD-013 | 2 | Все 5 метрических правок двора (сдвиг собачьей площадки и палисадника на `+8.0 м`, поднятие `4с2` с `2.47 → 3.40 м`, Балерины вглубь `D: 10 → 14.5 м`, отвод воркаута `REF-022` от двери `4с2`, ребристая крыша гаражей) + цветники/кусты у Балерин и `4с2`, лавка и урна собачьей площадки у восточного забора (`A-07`), жёлто-оранжевая ромбовидная панель гаража с Normal Map (`A-01`) (`1 824 / 15 000` треуг.) | needs_review |

## Definition of Done
- `PROCESS-083`: `node --test Tools/test_github_project_sync.mjs` → `PASS`, `node Tools/pull_github_backlog.mjs --check` → `stateDrift: []`.
- `H4-009`, `YARD-012`, `YARD-013`: сначала в `DorogomilovoUnified.blend` (`≤ 15 000` треуг. на новый блок, `UV0` 100%, `recalc_face_normals`), eye-level QA-рендеры (`Tools/render_eye_level_qa.py`), затем сборка `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked>=11 blocked=0`), свежие рендеры проверены глазами.
- `Tools/sprint_process.py current` → `passed`, GitHub Issues + Project #5 синхронизированы (`0` дрейфа), зелёный CI.
