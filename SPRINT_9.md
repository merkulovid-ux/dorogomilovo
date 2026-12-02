# Sprint 9 — Фокус на внутреннем дворе: дворовые подъезды 1–6 (`H4-009`), PBR-рельеф и бордюры (`YARD-012`), детали двора (`YARD-013`) и автозакрытие Issue (`PROCESS-083`)

Статус: Planning скорректирован `02.12.2026` по решению пользователя («сконцентрироваться на внутреннем дворе вместо дома №6 и внешнего фасада»). `H4-010A` и `ENV-003A` сохранены в GitHub Backlog на Sprint 10.

## Зачем — Sprint Goal
**Довести внутренний двор и дворовой фасад дома №4 в `Berezhki.exe` до высокой узнаваемости по `VISUAL_REFERENCE_ATLAS.md` (`H4-009`: реальная нумерация и детали подъездов 1–4/6; `YARD-012`: Normal Map + Macro Variation асфальта/газона и бордюры проезда; `YARD-013`: озеленение у Балерин/4с2, лавка и урна собачьей площадки по `A-07`, жёлтая ромбовидная панель гаража `A-01`) и закрыть риск `stateDrift` в GitHub (`PROCESS-083`).**

## Таймбокс и capacity
- **Период:** `02.12.2026 – 16.12.2026` (`Europe/Moscow`).
- **Capacity:** `8 SP` (`PROCESS-083` `1 SP` + `H4-009` `3 SP` + `YARD-012` `2 SP` + `YARD-013` `2 SP`, stretch `0`; все карточки ≤ `3 SP` по `PROCESS-076`, rolling velocity Sprint 6–8 = `8.33 SP/цикл`).
- **Дисциплина:** `WIP ≤ 1`, GitHub Issues + Project #5 — единый источник задач (`ADR-0001`), `IID`, `grill-me` + `VISUAL_REFERENCE_ATLAS.md`, `PROCESS-077..083`, `Tools/render_eye_level_qa.py`.

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S9-01 | PROCESS-083 | 1 | Автоматическое закрытие GitHub Issue при `done` в `Tools/sync_github_project.mjs` + тест + контроль `pull_github_backlog.mjs --check` → `stateDrift: []` | todo |
| S9-02 | H4-009 | 3 | Индивидуальная привязка дворовых подъездов 1–4 и 6 по реальной нумерации `1→6` (север→юг из Атласа): читаемые таблички номеров, швеллеры/поручни, лавки/урны у входов, проверка уникальных ящиков только у подъезда 1 | todo |
| S9-03 | YARD-012 | 2 | Процедурные бесшовные Normal Map и Macro Variation (анти-тайлинг) для `District Asphalt` и `District Grass` + аккуратные бетонные бордюры вдоль дворового проезда и поворота к гаражам (по `ballerinas-03.jpg`) | todo |
| S9-04 | YARD-013 | 2 | Детализация внутреннего двора по Атласу: цветники/кусты у Балерин и котельной `4с2`, перенос лавки и урны собачьей площадки к восточному забору (`A-07`), жёлто-оранжевая ромбовидная панель на ближнем торце среднего гаража (`A-01`) | todo |

## Definition of Done
- `PROCESS-083`: `node --test Tools/test_github_project_sync.mjs` → `PASS`, `node Tools/pull_github_backlog.mjs --check` → `stateDrift: []`.
- `H4-009`, `YARD-012`, `YARD-013`: сначала в `DorogomilovoUnified.blend` (`≤ 15 000` треуг. на новый блок, `UV0` 100%, `recalc_face_normals`), eye-level QA-рендеры (`Tools/render_eye_level_qa.py`), затем сборка `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked>=11 blocked=0`), свежие рендеры проверены глазами.
- `Tools/sprint_process.py current` → `passed`, GitHub Issues + Project #5 синхронизированы (`0` дрейфа), зелёный CI.
