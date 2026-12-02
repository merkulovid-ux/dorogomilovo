# Codex Handoff — `02.12.2026` (Sprint 7 закрыт, Sprint 8 на ПАУЗЕ)

> [!IMPORTANT]
> **Статус спринта:** **Sprint 8 (`8 SP`) ПОСТАВЛЕН НА ПАУЗУ (`PAUSED`, `WIP = 0`)** по прямой команде пользователя (`02.12.2026 15:37`).
> Перед возобновлением работы обязательно перечитать `AGENTS.md`, `00_Admin/VISUAL_REFERENCE_ATLAS.md`, `SPRINT_8.md` и проверить `node Tools/pull_github_backlog.mjs --check`.

---

## 1. Главные договорённости и архитектурные решения (`02.12.2026`, ADR-0001)
1. **GitHub Issues + Project #5 (`merkulovid-ux/dorogomilovo`, Project #5) — ЕДИНЫЙ ИСТОЧНИК ИСТИНЫ по бэклогу** (`00_Admin/ADR/ADR-0001-github-ssot-and-visual-atlas.md`).
   - Локальный `BACKLOG.md` — синхронизируемое зеркало (`75 / 75` задач, `0` дрейфа).
   - Инструменты синхронизации: `node Tools/pull_github_backlog.mjs --check|--apply` (через `gh issue list`) и `node Tools/sync_github_project.mjs`.
2. **Визуальный Атлас Референсов (`00_Admin/VISUAL_REFERENCE_ATLAS.md` + `00_Admin/visual_reference_graph.json`):**
   - `924 КБ`, `300 / 326` уникальных экстерьерных фото, `18` якорей `A01..A18`, `418` перекрёстных связей `↔`, 3 слоя `STATIC / SEMI-STATIC (EPOCH) / TRANSIENT`.
   - **Критическая таблица нумерации подъездов дома №4 (Яндекс: север→юг `1..6` vs перевёрнутые имена мешей в Blender):**
     - Реальный **1-й подъезд** (север, ящичек/коробка) = `House4 entrance 06 — Door` (`+21.7, +51.1`)
     - Реальный **2-й подъезд** = `House4 entrance 05 — Door` (`+10.8, +32.6`)
     - Реальный **3-й подъезд** = `House4 entrance 04 — Door` (`+0.3, +14.6`)
     - Реальный **4-й подъезд** (`кв. 99-130`) = `House4 entrance 03 — Door` (`-10.4, -3.7`)
     - Реальный **5-й подъезд** (`кв. 131-163`, поворот дороги к гаражам, ориентир для Балерин!) = `House4 entrance 02 — Door` (`-21.1, -22.0`)
     - Реальный **6-й подъезд** (юг, у `Baxter` и ворот) = `House4 entrance 01 — Door` (`-31.8, -40.3`)
3. **Методология IID** (`https://www.informicus.ru/items-iid.html`): короткие вертикальные срезы с рабочим `Berezhki.exe` для живой проверки пользователем, без «водопада».

---

## 2. Что полностью завершено в Sprint 7 (закрыт `02.12.2026`, `8 / 8 SP`)
- **`S7-01` / `PERF-001` (`3 SP`) — `done` (`human_acceptance: approved`):** децимация `Sapling`/`CC0`, батчинг статики, `Whinarn/UnityMeshSimplifier` (MIT) `LODGroup`, Static Batching, GPU Instancing, очистка `MeshCollider`ов.
- **`S7-02` / `YARD-010A` (`3 SP`) — `done` (`human_acceptance: approved` `02.12.2026`):**
  - Исправлена блокировка ходьбы в Unity (`SetParent(root, true)` у `ThinCollider` снял `100×` масштаб FBX; добавлены `THIN_COLLIDER_AUDIT` и `WALKABILITY_AUDIT_PASS`).
  - Гладкие бронзовые «Балерины» + круглый гранитный постамент перенесены к реальному 5-му подъезду на угол газона у поворота дороги к гаражам (`(-24.8, -8.5)`) перед котельной `4с2`.
  - Бирюзовый мурал с утками/кувшинками (`Palisadnik_Mural_BaseColor.png`) + 2 белых аиста + альпийская горка перенесены на юго-восточный торец белого 3-го гаражного ряда (`Third row shell`, `(-63.06, -4.03)`), рядом с розовым забором собачьей площадки.
  - Высоты приведены к фото (`P001`, `P005`, `dog-fence-gate`): въездные ворота/калитка/правый забор `2.08 м`, тёмно-зелёный короб отката `2.18 м`, будка `2.38 м`, розовый забор собачьей площадки `2.20 м`, калитка `2.16 м` (перенесена на **угол северо-восточной стороны** к палисаднику, `s = 0.35..1.49 м` от угла `(-42.83, -39.76)`, открывается вовнутрь по `E` через `AnnulusGames/LitMotion` MIT).
- **`S7-03` / `YARD-010B` (`2 SP`) — `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`):**
  - Котельная `4с2`: терракотово-оранжевая штукатурка на всех стенах, тёмно-коричневый цоколь `0.35 м`, белое решётчатое окно на восточной стене (`ballerinas-03.jpg`), вход `PH-006`.
  - Пересчитаны нормали наружу (`recalc_face_normals`) и создан `UV0` на всех `100` мешах `Courtyard — garages and 4с2` + `4s2 entrance study PH-006` (убраны «дыры» в Unity).
  - Детская (`REF-025`), воркаут (`REF-022`), баскетбольная площадка (`PH-008`) проверены в Unity (`14 322 / 15 000` треуг., `uv0_missing = []`).
- **Церемонии закрытия Sprint 7:** `SPRINT_7_REVIEW.md` (по шаблону с web-исследованием, SHA-256, Stakeholder Panel, 4 персонами), `SPRINT_7_RETROSPECTIVE.md` (по шаблону с Хабром, GitHub/Unity и IID), `FORECAST_UPDATED_AFTER_SPRINT_7` (`rolling velocity = 7.67 SP/цикл`), `00_Admin/PBR_BEFORE_SPRINT_8_2026-12-02.md`. `Tools/sprint_process.py check --next 8` → `passed`.

---

## 3. Текущее состояние Sprint 8 (`PAUSED`, `02.12.2026`, `8 SP`)

| Sprint ID | Backlog ID | SP | Статус | Что уже сделано / что осталось для Codex |
|---|---|---:|---|---|
| `S8-01` | `PROCESS-073` | 1 | **`done`** | Протокол проверки гипотез визуальных дефектов добавлен в `00_Admin/TEAM_RULES.md` и `PROCESS_IMPROVEMENT_BACKLOG.md` |
| `S8-02` | `PROCESS-080` | 2 | **`done`** | Проведён аудит `C:\Users\U_M16X2\Documents\AI workplace` → `00_Admin/AI_WORKPLACE_AUDIT_2026-12-02.md` + `00_Admin/ADR/ADR-0001-github-ssot-and-visual-atlas.md` |
| `S8-03` | `PROCESS-081` | 1 | `todo` *(код готов, нужен прогон)* | Скрипт `Tools/render_eye_level_qa.py` (`Z = 1.64 м`, `28 мм`) уже написан и правило добавлено в `TEAM_RULES.md`; осталось прогнать его 1 раз на `DorogomilovoUnified.blend` (`--presets entry,dogpark`), просмотреть PNG и закрыть в `done` |
| `S8-04` | `PROCESS-082` | 1 | `todo` *(код готов, нужен билд)* | `walkCheckPoints` в `Assets/Game/Editor/UnifiedDistrictV41Build.cs` уже расширен до **11 точек** (добавлены `InsideDogParkWicket`, `InsideDogParkCenter`, `Boilerhouse4s2Entrance`); осталось добавить `EXPORT_UV_AUDIT` в `Tools/export_unified_v41_to_unity.py`, пересобрать Unity и подтвердить `WALKABILITY_AUDIT_PASS checked=11 blocked=0` |
| `S8-05` | `YARD-011` | 3 | `todo` | PBR-текстурирование двора (тайловый асфальт с разметкой парковки по `20260820_200427(0).jpg`, газон, брусчатка, ворота средних гаражей, детали кровли `4с2`) в `DorogomilovoUnified.blend` → `Berezhki.exe` |

---

## 4. Актуальные артефакты и SHA-256 (`02.12.2026`)
- `ArtSource/Blender/District/DorogomilovoUnified.blend` (`53 288 574` байт, `SHA-256: 47877d2db1a62bc2...`)
- `Assets/Game/Art/UnifiedV41/DorogomilovoUnifiedV41.fbx` (`53 412 316` байт, `SHA-256: ddd0e86f78152078...`)
- `Builds/DistrictUnifiedV41/Berezhki.exe` (`672 256` байт, `SHA-256: 0e1b64a3c0eba348...`, `UNITY_EXIT_CODE=0`, `errors=0`)

## 5. Точка продолжения для Codex (после снятия паузы пользователем)
1. Проверить `node Tools/pull_github_backlog.mjs --check` и `python -X utf8 Tools/sprint_process.py current`.
2. Прогнать `Tools/render_eye_level_qa.py --presets entry,dogpark` → закрыть `S8-03` (`PROCESS-081`).
3. Добавить `EXPORT_UV_AUDIT` в `Tools/export_unified_v41_to_unity.py` и пересобрать Unity (подтвердив `WALKABILITY_AUDIT_PASS checked=11 blocked=0`) → закрыть `S8-04` (`PROCESS-082`).
4. Выполнить **`S8-05` (`YARD-011`, `3 SP`)** по `grill-me` + `VISUAL_REFERENCE_ATLAS.md` → собрать `Berezhki.exe` → провести закрытие Sprint 8 строго по шаблонам `SPRINT_REVIEW_TEMPLATE.md` и `SPRINT_RETROSPECTIVE_TEMPLATE.md` (с web-исследованиями).
