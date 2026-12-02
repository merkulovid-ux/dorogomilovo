# ADR-0001: GitHub Backlog как Single Source of Truth и Визуальный Атлас Референсов

- **Статус:** Accepted (`02.12.2026`)
- **Контекст:** В ходе Sprint 5–7 параллельное ведение `BACKLOG.md`, `PROCESS_IMPROVEMENT_BACKLOG.md` и GitHub Issues приводило к ручному дрейфу, а моделирование по разрозненным фото — к ошибкам позиционирования (нумерация подъездов, стена мурала, угол калитки).
- **Решение:**
  1. **GitHub Issues + Project #5 (`merkulovid-ux/dorogomilovo`)** объявляются единым источником истины по задачам; локальный `BACKLOG.md` синхронизируется через `Tools/pull_github_backlog.mjs --check|--apply` и `Tools/sync_github_project.mjs`.
  2. **`00_Admin/VISUAL_REFERENCE_ATLAS.md`** (`300/326` фото, `418` связей `↔`, слои `STATIC / SEMI-STATIC / TRANSIENT`) и таблица реальной нумерации подъездов `1..6` (север→юг) обязательны к сверке перед любой 3D-правкой.
  3. **Policy-as-Code:** критические правила проверяются кодом (`Tools/sprint_process.py`, `Tools/render_eye_level_qa.py`, `THIN_COLLIDER_AUDIT`, `WALKABILITY_AUDIT_PASS`).
- **Последствия:** Исключается дрейф бэклога и повторные регрессии масштаба/коллайдеров; каждый экспорт требует прохождения автопроверок.
