# Handoff для Google Gemini · Дорогомилово, Бережковская набережная, 4

Актуально на **30.11.2026 (Sprint 7, `SPRINT_7.md`, WIP ≤ 1)**.

## 1. Главный источник 3D-сцены и пайплайн
- **Мастер-файл:** `ArtSource/Blender/District/DorogomilovoUnified.blend` (сцена `01 District unified`). Архивную коллекцию `Archive — replaced district geometry` и `LOCATION UNCONFIRMED` держать выключенными.
- **Состав сцены `01 District unified`:**
  - Район Дорогомилово (`800 м`), дом №4 с врезанной дворовой секцией `02 Facade 5 V41` (`342/342` лучей в `38` апертурах, `0` копланарных дублей), обновлённые подъезды `01–06` (ящички только у подъезда 1, белая доска только у подъезда 5), исправленный бортик `Q07` с `Peach brick`, `36` бесплатных CC0-пропсов Poly Haven (`ATTRIBUTIONS.md`), ориентиры набережной (Киевский вокзал, мост Богдана Хмельницкого), два соединённых ряда гаражей, отдельная котельная `4с2` и детальная труба `GP09` на южном торце.
  - Вспомогательные сцены `02–08` сохранены в файле (`02` V41, `03–04` въезд V5, `05` портал Trio, `06` ограда собачьей площадки, `07–08` свет входа 5).
- **Экспорт и сборка Unity 6 URP (`6000.0.73f1`):**
  1. `Tools/export_unified_v41_to_unity.py` (`FBX + explicit PBR manifest v2`, `PROCESS-077..079`, децимация `Sapling`/`CC0`, `Leaves=0.30`, статический батчинг).
  2. `Dorogomilovo.Editor.UnifiedDistrictV41Build.Run` → сборка `Builds/DistrictUnifiedV41/Berezhki.exe` (`~1.26M` треуг., `309` мешей, `50` коллайдеров, `53` `LODGroup`s через `Whinarn/UnityMeshSimplifier`, `~214 MB`). Перед запуском Unity batchmode обеспечивать `ALLUSERSPROFILE` (`Tools/unity_environment.py`).

## 2. Текущий статус спринта (`Sprint 7`: `30.11.2026 – 14.12.2026`, `8 SP`)
- `S7-01` / `PERF-001` (`3 SP`): **`done`** — оптимизация нагрузки и FPS (`5.46M → 1.26M` треуг., `1526 → 50` коллайдеров, `53` авто-`LODGroup`).
- `S7-02` / **`YARD-010A`** (`3 SP`): **`in_progress` (активная карточка, WIP = 1)** — детализация двора: скульптура балерин на розовом постаменте + дорожка, собачья площадка (`REF-008`), палисадник с подтверждённым в 2026 г. зелёным арочным мостиком и расписной бирюзовой стеной с кувшинками и двумя птицами (`DriveIntake20261112`).
- `S7-03` / `YARD-010B` (`2 SP`): **`todo`** — котельная `4с2`, соединённые гаражи, детская и спортивно-баскетбольная площадки.
- Очередь процессов: `PROCESS-080` (`2 SP`, `todo`) — аудит и перенос дополнительных практик из `C:\Users\U_M16X2\Documents\AI workplace`.

## 3. Обязательный чек-лист при старте сессии
1. Сверить `AGENTS.md`, `.ai-workspace/CURRENT_STATE.md`, `.ai-workspace/HANDOFF.md`, `00_Admin/TEAM_RULES.md`, активный `SPRINT_N.md` и канонический `BACKLOG.md` (Example Mapping).
2. Перед любыми 3D-правками обязательно провести `grill-me` / `grilling` (открыть реальные фото и опорные планы, проверить допущения и координаты до геометрии), сверить `References/Dimensions/library.json` (`python -X utf8 Tools/dimension_library.py`), `Tools/projective_controls.py`, `Tools/build_courtyard_reference_plan.py`, `RC-01..RC-12` и `00_Admin/ARCHITECT_ARTIST_WORKFLOW.md`. В Unity экспортировать только после визуального одобрения Blender-рендеров пользователем.
3. Для независимых проверок использовать бесплатный локальный `OmniRoute` (`127.0.0.1:20128`, `Tools/consultant.ps1`, `maxOutputTokens ≤ 480`, согласие `explicit_AI_Horde_approved` — без фото, адреса, ключей и cookies; ответ показывать дословно в чате).
4. После изменений в бэклоге/спринте прогонять `python -X utf8 Tools/sprint_process.py current` и синхронизировать GitHub Project #5 (`node --test Tools/test_github_project_sync.mjs` → `node Tools/sync_github_project.mjs`).
5. Все Scrum-события (Review с 4 персонами, Retro, Forecast, PBR с Example Mapping, Planning) подробно проговаривать прямо в чате; техническую проверку (`technical_verification`) всегда отделять от визуальной приёмки человеком (`human_acceptance`).
