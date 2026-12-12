# Git Tracking Policy — DorogomilovoUnity

Дата внедрения: `30.11.2026` (`GITHUB-001`, перенос и адаптация из `C:\Users\U_M16X2\Documents\Dogapp\00_Admin\GIT_TRACKING_POLICY.md`).

## Цель
Использовать Git и публичный репозиторий [merkulovid-ux/dorogomilovo](https://github.com/merkulovid-ux/dorogomilovo) как версионируемый источник истины для кода Unity/Blender, сцен, бэклога, спринтовых записей, правил процесса и лёгкой проектной документации.

Исключить публикацию секретов, личных/сторонних референсных фото (`References/`), тяжёлых бинарников (`.blend`, `.fbx`, `.glb`, `.exe`, `.png`, `.exr`), локальных сборок (`Builds/`), кэшей Unity (`Library/`, `Temp/`) и локальных Python/Node-окружений (`Tools/.venv*`, `Tools/ThirdParty/`).

## Отслеживать по умолчанию (Track By Default)

| Область | Пути | Зачем |
|---|---|---|
| Код Unity (Runtime/Editor) | `Assets/Game/Runtime/**/*.cs`, `Assets/Game/Editor/**/*.cs`, `*.asmdef`, `*.meta` | Воспроизводимая логика, экспорт и URP-сборка |
| Сцены и настройки Unity | `Assets/Game/Scenes/**/*.unity`, `Assets/Game/Settings/**`, `ProjectSettings/**`, `Packages/manifest.json`, `Packages/packages-lock.json` | Конфигурация Unity 6 URP |
| Инструменты и тесты | `Tools/*.py`, `Tools/*.mjs`, `Tools/*.cjs`, `Tools/*.ps1`, `Tools/*.lock.txt` | Автоматизация Blender, QA и синхронизация GitHub |
| Бэклог и спринты | `BACKLOG.md`, `SPRINT_*.md`, `SPRINT_*_REVIEW.md`, `SPRINT_*_RETROSPECTIVE.md` | Зеркало бэклога и история спринтов |
| Правила и память проекта | `AGENTS.md`, `00_Admin/**/*.md`, `00_Admin/*.json`, `.ai-workspace/CURRENT_STATE.md`, `.ai-workspace/HANDOFF.md`, `.ai-workspace/RECONSTRUCTION_WORKFLOW.md`, `Dimensions/library.json` | Единый источник правил и оценок |

## НЕ отслеживать по умолчанию (Do Not Track By Default)

| Область | Пути / паттерны | Причина |
|---|---|---|
| Секреты и учётные данные | `.env`, `.env.*`, токены, ключи, cookies | Безопасность аккаунтов (`19_security_privacy`) |
| Личные и сторонние фото | `/References/` | Авторские права и приватность; только локальные референсы |
| Мастера Blender и 3D-бинарники | `/ArtSource/`, `*.blend*`, `*.fbx`, `*.glb`, `*.gltf` | Крупные бинарные файлы; хранить локально или через Git LFS по отдельному решению |
| Доказательства и рендеры | `/Evidence/`, `*.png`, `*.jpg`, `*.jpeg`, `*.webp`, `*.exr`, `*.pdf`, `*.mp4` | Большой объём изображений; в Git фиксируются текстовые отчёты и SHA-256 |
| Сборки и кэши Unity | `/Library/`, `/Temp/`, `/Obj/`, `/Logs/`, `/UserSettings/`, `/Builds/`, `*.exe`, `*.dll` | Генерируемые артефакты |
| Локальные окружения и вендоры | `/Tools/.venv*/`, `/Tools/district_vendor/`, `/Tools/open3d_vendor/`, `/Tools/ThirdParty/`, `/.local-versions/`, `*.log` | Воспроизводимые/локальные зависимости |
| Автологи и кэш-дампы | `/00_Admin/RulesRecall/`, `/.ai-workspace/checkpoints/`, `*.csproj`, `*.sln` | Локальный шум |

## Правила синхронизации Backlog ↔ GitHub Project
Перенесены из `Dogapp`:
- Основной бэклог — GitHub Issues и Project №5. Перед работой сверить задачи, описания, статусы и метки с GitHub. BACKLOG.md — локальное зеркало. При конфликте между Issue и доской сохранить обе версии и выяснить причину. Не публиковать устаревшие локальные данные. Планировать 10 задач без SP, WIP ≤ 1.
- Исторические оценки Story Points хранятся в `00_Admin/BACKLOG_ESTIMATES.json` и зеркалируются в поле `Estimate` GitHub Project скриптом `Tools/sync_github_project.mjs`.
- Соответствие локальных статусов `BACKLOG.md` статусам GitHub Project:
  - `done` → `Done` (`status:done`)
  - `in_progress` / `in-progress` → `In progress` (`status:now`)
  - `needs_review` → `In progress` (`status:review` или `status:now` + метка `needs-review`)
  - `ready` / `next` → `Ready` (`status:next`)
  - `todo` / `queued` / `waiting_source` / `blocked` → `Backlog` (`status:later`)
- Перед началом реализации нетривиальной карточки: перевести её в `in_progress` в `BACKLOG.md` и `SPRINT_N.md`, выполнить `node Tools/sync_github_project.mjs` и убедиться, что задача перешла в `In progress`.
- После завершения, перевода в `needs_review`, блокировки или переноса: обновить статус локально и повторно запустить `node Tools/sync_github_project.mjs`.
- Перед изменением самого скрипта синхронизации обязательно прогнать локальный fake-API тест: `node --test Tools/test_github_project_sync.mjs`.
- Скрипт берёт токен из `GITHUB_TOKEN` или `gh auth token` и **никогда** не печатает и не записывает токен в файлы.

## Проверки перед коммитом и закрытием спринта
Перед коммитом бэклога/процесса:
```powershell
python -X utf8 Tools/sprint_process.py current
git status --short
```
Перед Sprint Review и Retrospective обязательно выполнять чеклист [SPRINT_CLOSE_GIT_HYGIENE.md](SPRINT_CLOSE_GIT_HYGIENE.md).
