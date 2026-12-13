# Project instructions

<!-- AI_WORKSPACE_INHERITANCE_START -->
## AI Workspace inheritance

Before substantial work:
1. Read `.ai-workspace/rules/MASTER_INDEX.md`.
2. Apply `.ai-workspace/rules/PRECEDENCE_AND_ROUTING.md` and `HOW_TO_USE.md`.
3. Read `.ai-workspace/PROJECT_CONTEXT.md`, `CURRENT_STATE.md`, and `HANDOFF.md`.
4. Record important decisions, source data, generated artifacts, checks, and reusable learnings.
5. Project-specific rules outside this managed block override the inherited baseline.

Do not edit `.ai-workspace/rules` manually. Refresh it with `project_knowledge_system.py update`.
<!-- AI_WORKSPACE_INHERITANCE_END -->

## Backlog-driven reconstruction
Read BACKLOG.md and 00_Admin/VISUAL_REFERENCE_ATLAS.md (plus 00_Admin/visual_reference_graph.json — full Multi-View Scene Graph with STATIC / SEMI-STATIC (EPOCH) / TRANSIENT permanence layers and cross-view anchors) before choosing work or modeling any object. Follow the user-required queue, WIP limit1; announce task ID, record source and acceptance evidence, and update status. New observations go into backlog instead of causing untracked task switching. Exterior only; interiors excluded.

## Scoped AI Workspace additions

Read `.ai-workspace/supplemental-standards/README.md` for applicability and source paths.
Apply the center's goal/assumption/decision check using `.agents/skills/grill-me/SKILL.md`
and its required sibling `.agents/skills/grilling/SKILL.md`. An installation request does
not start an interview. Already authorized clear work proceeds; ask only material unresolved
choices. Use the user's interactive incremental cycle: one backlog increment, visible
artifact and actual checks, then user feedback before detailed dependent work.
Canonical baseline remains `.ai-workspace/rules`; supplementary copies have their own manifest.
Center snapshots and other-project examples are context, not automatically project instructions.


## Example Mapping & GitHub Single Source of Truth — updated 2026-12-02
**GitHub Issues + GitHub Project #5 (`merkulovid-ux/dorogomilovo`, Project #5) is the Single Source of Truth for all tasks and backlog.** Maintain tasks in Example Mapping format (yellow stories, blue rules, green concrete examples tied to rule/source IDs, red unresolved questions). Local `BACKLOG.md` is a synchronized mirror for offline checks and `Tools/sprint_process.py` (check/pull via `node Tools/pull_github_backlog.mjs --check|--apply`, push metadata via `node Tools/sync_github_project.mjs`). `BACKLOG.json` and `BACKLOG.html` are frozen snapshots; legacy generators (`Tools/build_example_mapping.py`) remain retired. Preserve task IDs/history; photo/panorama observations remain separate from metric measurements and user approval.

## Sprint workflow — adopted by user 2026-11-11
Apply `00_Admin/TEAM_RULES.md` and `00_Admin/AI_DEVELOPMENT_WORKFLOW.md`; read the active `SPRINT_N.md` and `00_Admin/memory-bank/activeContext.md`. Before the next committed sprint run `Tools/sprint_process.py check --next N`: Review → Retro → Forecast → Planning. Keep sprint rows/canonical backlog aligned, WIP≤1; actual receipts and human acceptance remain separate. Provenance: `.ai-workspace/ProcessAdoptionDogapp/ADOPTION.md`.

## Reconstruction workflow — adopted by user2026-11-10
- Read and apply [.ai-workspace/RECONSTRUCTION_WORKFLOW.md](.ai-workspace/RECONSTRUCTION_WORKFLOW.md) before reconstruction/model/material/export work.
- Bind applicable RC-01..RC-12 rules to the selected Example Mapping story; conditional methods need task-specific applicability. Export bridge changes follow RC-12 comparison evidence; routine exports use the verified profile.
- Preserve evidence-backed variants and dimensions; validate a small fixed-camera Blender/Unity fragment before broad material/export changes.
- Record actual implementation/verification separately from adopting a rule. Managed center rules remain untouched.


## AI consultants — user adopted 2026-11-13
Apply `00_Admin/AI_CONSULTANTS.md` for Antigravity and OmniRoute, including small delegated text/code drafts, situation-based model choice, free-only checks, minimal sanitized context, verbatim replies and explicit decision mapping. Advisors do not replace evidence or acceptance.
Current user selection overrides provider choice: read `00_Admin/EXTERNAL_AI_CURRENT_POLICY.md` — external requests through OmniRoute only; no Antigravity or Higgsfield calls.

## Token economy and offline checks — user preference 2026-11-13
Use targeted reads and bounded output; brief updates only on meaningful findings. Avoid repeated catalogue scans and cosmetic variants. Offline Blender verification uses --factory-startup --python-exit-code 1; opening a study for verification should not load user startup add-ons or start their services. Preserve source variants and run snapshot gates for material binary changes.

## Архитектурный разбор — пользователь16.11.2026
Перед изменением геометрии применять `00_Admin/ARCHITECT_ARTIST_WORKFLOW.md`: конструкция/плоскости, пропорции/ритм, видимые стыки/крепления, индивидуальные исключения, затем детали. Проверять порядок слоёв на реальной геометрии. Ежечасная сверка правил через heartbeat `automation` сохраняет журнал в `00_Admin/RulesRecall/`; это не разрешение начинать новые задачи или игнорировать паузу.

## Выбор моделей — пользователь16.11.2026
Пользователь разрешил самостоятельно выбирать модели под задачи и переключаться между6.1Solи другими. Применять только фактически доступные механизмы, без ложных заявлений о переключении. В текущем наборе инструментов нет функции смены модели основного чата; это ограничение возможностей, не отказ в разрешении. Не использовать другие чаты/внешние сервисы для обхода. Для отдельной разрешённой работы с помощником модель выбирать по задаче и экономии, если такой механизм разрешён текущими инструкциями. Никаких покупок/обхода лимитов; внешние провайдеры остаются ограничены EXTERNAL_AI_CURRENT_POLICY.md. Разрешение выбора модели само по себе не разрешает автоматическую передачу личных фото или платные вызовы.

## Инструменты GitHub и Хабра

При выборе и запуске инструментов применять [00_Admin/TOOL_USAGE_RULES.md](00_Admin/TOOL_USAGE_RULES.md). Проверенный статус версий и ограничения среды ведутся в Evidence/ToolSurveyInstall20261123/INSTALLATION.md.

## Работа с GPT-6.3 Astra
[Профиль GPT-6.3 Astra](00_Admin/GPT63_ASTRA.md) задаёт формат задачи, поручения ролям и проверку результата.

## GitHub и правила синхронизации спринтов — перенесено из Dogapp 2026-11-30
- Репозиторий `https://github.com/merkulovid-ux/dorogomilovo` — **публичный**. Применять `00_Admin/GIT_TRACKING_POLICY.md` и `00_Admin/SPRINT_CLOSE_GIT_HYGIENE.md`: запрещено пушить секреты, `/References/`, `/ArtSource/`, `/Evidence/`, `/Builds/`, `.venv`, бинарники `.blend`/`.fbx`/`.png`/`.exe`/`.dll`.
- Основной бэклог — GitHub Issues и Project №5. Перед работой сверить задачи, описания, статусы и метки с GitHub. BACKLOG.md — локальное зеркало. При конфликте между Issue и доской сохранить обе версии и выяснить причину. Не публиковать устаревшие локальные данные. Планировать 10 задач без SP, WIP ≤ 1.
- Перед любым живым запуском синхронизации и после изменений скрипта обязательно прогонять fake-API тест `node --test Tools/test_github_project_sync.mjs`.
- Закрытие спринта требует проверки `git status --short`, чистых коммитов по правилам Conventional Commits (один squash-коммит на веху/спринт), push в `origin` и синхронизации GitHub Project.

## Библиотека размеров SI, проективные контроли и локальный стек — закреплено 2026-11-30
- Перед моделированием фасада или двора сверять `References/Dimensions/library.json` (`506+` записей) через `python -X utf8 Tools/dimension_library.py` и разделять статусы достоверности (`user_confirmed`, `cross_checked`, `map_derived`, `manufacturer_analogue`, `photo_prior`, `unverified_document_claim`, `estimate`).
- Запрещено выводить метры по пиксельному отношению без выравнивания перспективы / проверки общей плоскости (`estimate_from_pixels(..., rectified_or_same_plane=True)`).
- Использовать существующие проективные и плановые утилиты: `Tools/projective_controls.py`, `Tools/build_courtyard_reference_plan.py`, `Tools/build_dog_area_crossview.py`, `Tools/fit_courtyard_photo_candidate.py`, `Tools/audit_map_projection.py`, `Tools/compare_cadastral_footprint.py`, а также локальный стек `00_Admin/RECONSTRUCTION_TOOLCHAIN.md` (`fSpy`, `BlenderGIS`, `PyCOLMAP`, `Open3D` через `Tools/run_reconstruction.py`).
- Подтверждение пользователя 30.11.2026: зелёный арочный мостик и расписная стена с кувшинками и двумя птицами (`DriveIntake20261112`) сохранились в 2026 г. и размещаются в палисаднике отдельно от скульптуры балерин и котельной `4с2`.
- Разрешение пользователя 30.11.2026: при возникновении вопросов по деталям дома и окрестностей можно искать дополнительные фото в интернете (проверять адрес и год съёмки по самому изображению по `RC-01`, сохранять только локально в `References/` как референсы, не пушить в публичный репозиторий и не использовать как игровые фототекстуры).

## Производительность, Blender-first, `grill-me` и Scrum-прозрачность — закреплено 2026-11-30
- **Обязательный `grill-me` / `grilling`:** перед началом любого нового продуктового инкремента или моделирования нового объекта в Blender обязательно проводить проверку по навыкам `grill-me` и `grilling` (открыть реальные фото и опорный план, зафиксировать допущения, координаты и нерешённые развилки до создания геометрии). Запрещено моделировать объекты вслепую по текстовому описанию и экспортировать в Unity до визуальной приёмки Blender-рендеров пользователем.
- **Blender-first и оптимизация (`PROCESS-077..079`):** все 3D-изменения и CC0-модели (только легальные бесплатные источники, без пиратских сайтов) сначала вносятся в `ArtSource/Blender/District/DorogomilovoUnified.blend` с единственным `UV0`, затем экспортируются через `Tools/export_unified_v41_to_unity.py` (фильтр по выключенным коллекциям, децимация `Sapling`/`CC0`, `Leaves=0.30`, бюджет новых дворовых блоков `≤ 15k` треуг.) и собираются в Unity `6000.0.73f1` (`UnifiedDistrictV41Build.Run` с авто-LODs `Whinarn/UnityMeshSimplifier`, `Static Batching`, `GPU Instancing`, фильтрацией декоративных `MeshCollider`ов).
- **Scrum-прозрачность в чате:** итоги каждого Scrum-события (`Sprint Review` с 4 симулированными персонами, `Retrospective`, `Forecast`, межспринтовый `PBR` с Example Mapping, `Planning`) обязательно подробно излагать прямо в чате.
- **OmniRoute (`EXTERNAL_AI_CURRENT_POLICY.md`):** по максимуму поручать независимые QA/архитектурные проверки через `Tools/consultant.ps1` → `127.0.0.1:20128` (при закрытом порте поднимать из `C:\Users\U_M16X2\Documents\OmniRoute` командой `node scripts/dev/run-next.mjs start`), соблюдая бесплатный лимит `maxOutputTokens ≤ 480` для воркеров AI Horde без kudos и согласие `explicit_AI_Horde_approved` (без фото, физического адреса, ключей и cookies). Проверять квитанции через `node Tools/check_consultant_receipts.mjs` и показывать ответы дословно в чате.

## Спринты с №26 · решение пользователя 12.12.2026

В каждый спринт брать ровно 10 разных задач без дополнительного резерва. WIP ≤ 1. SP и Fibonacci относятся только к истории до Sprint 25 включительно. Считать задачи по статусам, перенос, реализацию, человеческую приёмку и выпуск отдельно. Прогноз отражает фактическую пропускную способность. Правило заменяет прежние нормы объёма и оценивания.

После каждого PBR, Sprint Review и Retro перенести все наблюдения, принятые и отклонённые решения, улучшения, риски и вопросы в GitHub Issues через Example Mapping, сверить Project №5 и обновить зеркало BACKLOG.md. Дополнить связанную карточку или завести новую без дубля. Example Mapping — 🟡 цель, 🔵 правило, 🟢 конкретный пример проверки, 🔴 открытый вопрос. Оставить ссылку на отчёт события и источник. До регистрации события сверить полноту по пунктам. Автопроверка ссылки не заменяет сверку смысла.

## Единая сборка Windows

Единственная игровая сборка — Builds/Berezhki/Berezhki.exe. Обновлять её после QA, не оставлять другие Player в проекте. Сохранять исходные сцены, проверки и хеши. Текущая сцена Sprint29EntryC, метод BuildEntry29. Старые пути exe архивные.

## Экономный контекст · 13.12.2026
При старте запусти python -X utf8 Tools/sprint_brief.py. Прочти обязательные правила и три коротких файла состояния. В пределах одной сессии повторно читай изменённые разделы и нужные ссылки. Историю *.history-*.md открывай адресно по задаче. Сохраняй ссылки с SHA256 при обновлении состояния. В BACKLOG.md извлекай нужную карточку по заголовку. GitHub, WIP, навыки, передачи ролей, события и проверки остаются обязательными.
Полные логи и результаты сохраняй на диске. В контекст выводи итог и строки ошибки, расширяй по необходимости. Для визуальной проверки сначала используй контактный лист, затем нужные фрагменты оригинала. Избегай повторных сводок и холостых опросов. Не передавай помощникам полный диалог, если достаточно задачи, путей и критериев.

## До Sprint Review · решение пользователя 13.12.2026
Сначала Codex самостоятельно выполняет техническую и визуальную проверку всех задач, затем проводит обзор. До демонстрации создать 00_Admin/SPRINT_N_QA.json по схеме Tools/sprint_process.py и выполнить python Tools/sprint_process.py pre-review. При ошибке обзор не проводить. Для каждого критерия хранить факт и доказательство в неизменяемом каталоге спринта. Не заменять проверку статусом needs_review. Незавершённое вернуть в бэклог с конкретной причиной и проверкой. Человеческую приёмку не имитировать. При изменении результата повторить QA до обзора. С №30 контроль времени QA обязателен и при переходе к следующему Planning.
