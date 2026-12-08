# Sprint 14 — Свежий двор по 4K-видео `REF-066` (`YARD-029`, `YARD-031`), фундамент сезонности (`SEASON-001`) и пакет приёмки v2 (`QA-003`)

Статус: Завершён `08.12.2026` (`8 / 8 SP` реализовано, `carryover = 0 SP` — десятый спринт подряд; `SPRINT_14_REVIEW.md`, `SPRINT_14_RETROSPECTIVE.md`, `FORECAST_UPDATED_AFTER_SPRINT_14`, `00_Admin/PBR_BEFORE_SPRINT_15_2026-12-08.md`).

## Зачем — Sprint Goal
**Немедленно реализовать в `DorogomilovoUnified.blend` и `Berezhki.exe` ключевые верифицированные находки из 4K-видео двора (`UserVideo20261204`) — построить недостающий зелёный гараж с аутентичным муралом `A07` (без аистов) у южного торца `4с2` с кошачьим домиком и велонавесом у `A06`, добавить вторую ромбовидную секцию `FACE 2` (`G-SW`) и охристый тыл `G-N` (`YARD-029`), довести южные консольные ворота/профлист-короб (убрать наземный рельс, добавить диагональный раскос, 3 таблички и кодовый замок) и собачью площадку (прозрачная сетка `0.80 м` без эффекта наслоения, глухой коричневый восточный экран, квадратная жёлтая беседка, люк и табличка, `YARD-031`), заложить фундамент сезонного переключения «Зима / Весна / Лето» (`SEASON-001` по принятому `ADR-0002`: разделение листвы Sapling на `Bark` + `Season_Summer_Foliage` и защита `Season_*` от `BatchingStatic`/`MeshCollider`), а также подготовить актуальный пакет живой пользовательской приёмки v2 (`QA-003`).**

## Таймбокс и capacity
- **Период:** `04.12.2026 – 18.12.2026` (`Europe/Moscow`).
- **Capacity:** `8 SP` (`QA-003` `1 SP` + `YARD-029` `2 SP` + `YARD-031` `3 SP` + `SEASON-001` `2 SP`, stretch `0`; все карточки ≤ `3 SP`, rolling velocity Sprint 11–13 = `8.00 SP/цикл`).
- **Решения `grill-me` (`04.12.2026`):**
  - `Q1 = A`: приоритет Sprint 14 — свежие дворовые правки по 4K-видео + фундамент Зимы (`SEASON-002/003` идут в Sprint 15).
  - `Q2 = A`: `ADR-0002` принят — переключение на лету клавишами **`F9`** (сезон) / **`F10`** (день/вечер) + CLI; сначала Дневная Зима, затем Вечер (`SEASON-004`).
  - `Q3 = A`: включаем кошачий домик под навесом у `4с2` и велонавес у `A06` (в `YARD-029`), а подъём ограды спортплощадки до `~3.9–4.0 м` фиксируем в `YARD-030`.
- **Дисциплина:** `WIP ≤ 1`, GitHub Issues + Project #5 — единый источник задач (`ADR-0001`), базис `Tools/courtyard_frame.py` (`PROCESS-085`), `COURTYARD_PROPORTIONS_AUDIT`, `THIN_COLLIDER_AUDIT`, `WALKABILITY_AUDIT_PASS` (`15/15`), щадящий последовательный запуск Blender/Unity (по одному процессу), живая бесплатная консультация OmniRoute (`gemma-4-E4B-it`, `PROCESS-086`).

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S14-01 | QA-003 | 1 | Актуальный пакет живой пользовательской приёмки `00_Admin/HUMAN_ACCEPTANCE_PACKAGE_V2.md` (`15` точек S7–S14, включая свежеверифицированные `YARD-029` и `YARD-031`, таблица пакетного вердикта по всем карточкам `needs_review` с привязкой к SHA-256 `Berezhki.exe`) | done |
| S14-02 | YARD-029 | 2 | В `DorogomilovoUnified.blend`: отдельный зелёный металлический гараж у южного торца `4с2` (`S ≈ 30.1..33.35`, `D ≈ 26.7..32.7`, волнистая односкатная крыша, западные серые ворота, жёлто-чёрный угловой отбойник, аутентичный мурал `A07` без аистов, выверка `House4 Birch.009` и подрезка `Garage Apron Asphalt`), кошачий домик под навесом у `4с2`, велонавес у `A06`, 2-я секция ромбовидных ворот `FACE 2` (`G-SW`) с козырьком и опорой, охристая северная стена `G-N` | needs_review |
| S14-03 | YARD-031 | 3 | В `DorogomilovoUnified.blend`: удаление лишнего наземного рельса на проезде, диагональный раскос створки консольных ворот, вертикальный профлист и односкатная крышка зелёного короба, 3 вертикальные таблички и кодовый замок калитки (`PROCESS-085` 3D-слабы); серо-бежевый забор собачьей площадки, замена непрозрачного короба `1.22 м` на прозрачную `alpha-cutout` сетку `0.80 м` в плоскости прутьев, глухой коричневый восточный экран, СВ-калитка (люк, замок, табличка) и квадратная беседка (4-скатная крыша, шпиль, резные столбы с подкосами, светло-жёлтая вагонка, зелёная табличка) | needs_review |
| S14-04 | SEASON-001 | 2 | Реализация фундамента `ADR-0002`: в `Tools/export_unified_v41_to_unity.py` разделение Sapling на `<Name> :: Bark` (`STATIC`) + `Season_Summer_Foliage :: <Name> :: Leaves` без мутации `.blend`, маркировка цветников и `protected_prefixes` для `Season_`; в `Assets/Game/Editor/UnifiedDistrictV41Build.cs` запрет `BatchingStatic` и `MeshCollider` для всех узлов `Season_` с проверкой в логе импорта | done |

## Definition of Done
- `QA-003`: создан `00_Admin/HUMAN_ACCEPTANCE_PACKAGE_V2.md` с таблицей пакетного вердикта и привязкой к свежему SHA-256 `Berezhki.exe`.
- `YARD-029` & `YARD-031`: бэкап `DorogomilovoUnified_pre_sprint14.blend` с SHA-256, единый базис `Tools/courtyard_frame.py`, `COURTYARD_PROPORTIONS_AUDIT_PASS` (включая новые проверки по гаражу `A07`, консольным воротам без рельса и чистой сетке собачьей площадки), `EXPORT_UV_AUDIT yard_missing_uv=[]`, eye-level рендеры Blender + Unity 6 URP просмотрены глазами и сопоставлены с 4K-кадрами `UserVideo20261204`.
- `SEASON-001`: исходный `.blend` не мутируется при экспорте, в FBX и сцене Unity присутствуют раздельные узлы `Bark` и `Season_Summer_Foliage :: ... :: Leaves`, ни один объект `Season_*` не имеет `BatchingStatic` или `MeshCollider`, `THIN_COLLIDER_AUDIT` PASS, `WALKABILITY_AUDIT_PASS` (`15/15`, `blocked=0`), `Berezhki.exe` собран с `UNITY_EXIT_CODE=0`.
- Живая бесплатная консультация OmniRoute (`aihorde/koboldcpp/gemma-4-E4B-it`) проверена через `check_consultant_receipts.mjs` (`0` флагов).
- `SPRINT_14_REVIEW.md` (4 персоны в чате), `SPRINT_14_RETROSPECTIVE.md`, `FORECAST_UPDATED_AFTER_SPRINT_14`, `PBR_BEFORE_SPRINT_15`, `sprint_process.py current` + `check --next 15` → `passed`, GitHub Issues + Project #5 (`stateDrift: []`), `git push origin master`.

## Ближайшая очередь после Sprint 14 (предварительный прогноз, `8 SP/спринт`)
- **Sprint 15 («Дневная Зима + доводка `4с2`/севера», `8 SP`):** `SEASON-002` (`3 SP`, `SeasonProfile Winter/Spring/Summer` + `F9`/`F10` + `OvercastSky` + 16–18 сезонных материалов), `SEASON-003` (`3 SP`, 3D-шапки крыш и сугробы `Season_Winter_Snow` в Blender), `YARD-030` (`2 SP`, светлая охра `4с2`, цоколь `0.60 м`, стеклоблоки `9×5`, двускатный козырёк, серый электрошкаф, ограда спортплощадки `3.9–4.0 м`).
- **Sprint 16 («Север/2А + HDR/SSAO + телепорты + Зимний вечер», `8 SP`):** `YARD-022` (`2 SP`, снятие 1.80-м северных стен и доводка `2А`/`YARD-018`), `VIS-002` (`2 SP`, URP HDR/ACES/SSAO), `PLAY-073` (`2 SP`, маршрутные телепорты `F1–F8`), `SEASON-004` (`2 SP`, пресет `TimeOfDay = Evening` с окнами, фонарями и зелёным мостом).
