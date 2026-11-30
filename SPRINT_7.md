# Sprint 7 — Оптимизация FPS (`PERF-001`) и детализация двора дома №4 (`YARD-010A`, `YARD-010B`)

Статус: Planning проведён `30.11.2026` после закрытия Sprint 6, прохождения `Tools/sprint_process.py check --next 7` (`passed`) и межспринтового PBR с Example Mapping (`00_Admin/PBR_BEFORE_SPRINT_7_2026-11-30.md`).

## Зачем — Sprint Goal
**Устранить тормоза в `Berezhki.exe` (`PERF-001`: децимация растительности и CC0-пропсов, слияние статики, `Whinarn/UnityMeshSimplifier` MIT `LODGroup`, Static Batching, GPU Instancing, очистка коллайдеров) и приступить к полноценной детализации двора дома №4 сначала в `DorogomilovoUnified.blend` (скульптура «Балерины», собачья площадка `REF-008`, котельная `4с2`, гаражи, площадки).**

## Таймбокс и capacity
- **Период:** `30.11.2026 – 14.12.2026` (`Europe/Moscow`).
- **Capacity:** `8 SP` (`PERF-001` `3 SP` + `YARD-010A` `3 SP` + `YARD-010B` `2 SP`, stretch `0`; все карточки ≤ 3 SP по `PROCESS-076`, DoR подтверждён на PBR).
- **Дисциплина:** `WIP ≤ 1`, `PROCESS-077` (Blender-first), `PROCESS-078` (экспорт по коллекциям), `PROCESS-079` (единый UV0 + полигональный бюджет).

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S7-01 | PERF-001 | 3 | Децимация `Sapling`/`Poly Haven CC0` на экспорте, объединение мелкой статики по материалу (`1 815 → 309` мешей), `Whinarn/UnityMeshSimplifier` MIT `LODGroup`, `Static Batching`, `GPU Instancing`, чистка `MeshCollider`ов, свежий `Berezhki.exe` с замером «до/после» | done |
| S7-02 | YARD-010A | 3 | Скульптура «Балерины» на розовом постаменте + плиточная дорожка + собачья площадка (`REF-008`: розовая ограда, зелёная сетка, калитка, ворота, скамья, урна) + палисадник (`DriveIntake20261112`, подтверждён в 2026 г.: зелёный арочный мостик, плитняк, цепное ограждение, бирюзовая расписная стена с кувшинками и 2 птицами) в `DorogomilovoUnified.blend` → Unity (`+7 428` треуг. ≤ `15 000`) | needs_review |
| S7-03 | YARD-010B | 2 | Детализация котельной `4с2`, уточнение связных гаражных рядов и дворовых площадок (детская `REF-025`, воркаут `REF-022` с пометкой `estimated_position_prior`) в `DorogomilovoUnified.blend` → Unity | todo |

## Definition of Done
- `PERF-001`: снижение треугольников >5×, мешей >4×, коллайдеров >6×, `UNITY_EXIT_CODE=0`, визуальное качество дома №4 и подъездов сохранено.
- `YARD-010A`, `YARD-010B`: модели сначала в `DorogomilovoUnified.blend`, затем в Unity `Berezhki.exe`, свежие рендеры проверены глазами, полигональный бюджет соблюдён.
- `Tools/sprint_process.py current` → `passed`, зелёный GitHub Actions CI, идемпотентный sync Project #5.
