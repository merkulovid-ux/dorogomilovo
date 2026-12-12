# Sprint-Close Git Hygiene — DorogomilovoUnity

Дата внедрения: `30.11.2026` (`GITHUB-001`, адаптация `C:\Users\U_M16X2\Documents\Dogapp\00_Admin\SPRINT_CLOSE_GIT_HYGIENE.md`).

## Цель
Перед Sprint Review, Retrospective и push в [merkulovid-ux/dorogomilovo](https://github.com/merkulovid-ux/dorogomilovo) привести рабочее дерево к чистому, проверяемому состоянию: каждое изменение связано с ID задачи из `BACKLOG.md`, секреты и локальные медиа исключены, а GitHub Project синхронизирован.

## Когда применять
- Перед Sprint Review.
- Перед Retrospective, если после Review были правки.
- Перед push крупного инкремента в GitHub.
- Перед передачей контекста (handoff) в новый чат/сессию.

## Чеклист
1. Проверить рабочее дерево:
```powershell
git status --short
```
2. Убедиться, что нет секретов, `.env*`, `/References/`, `/ArtSource/`, `/Builds/`, крупных бинарников (`>50 MB`).
3. Сгруппировать изменения по backlog ID:

| Группа | Примеры файлов | Решение |
|---|---|---|
| Продуктовый код / сцены Unity | `Assets/Game/**`, `Tools/*.py` | Коммитить с ID задачи (`UNITY-011`, `H4-003A`) |
| Спринт / процесс / GitHub | `SPRINT_*.md`, `BACKLOG.md`, `00_Admin/**`, `Tools/sync_github_project.mjs` | Коммитить отдельно или в логической группе спринта (`GITHUB-001`, `PROCESS-*`) |
| Локальные бинарники / медиа | `ArtSource/`, `Evidence/`, `References/`, `Builds/`, `Tools/ThirdParty/` | Не коммитить (закрыто `.gitignore`) |
| Несвязанные изменения | Правки вне текущего спринта | Не смешивать в закрытие спринта без явного решения |

4. Выполнить проверки перед коммитом и push:
```powershell
python -X utf8 Tools/sprint_process.py current
node --test Tools/test_github_project_sync.mjs
```
5. Сначала проверить node Tools/pull_github_backlog.mjs --check. Сверить изменения с GitHub Issues и Project №5. Только для согласованных изменений метаданных выполнить
```powershell
node Tools/sync_github_project.mjs
```

## Формат сообщений коммитов
Используется conventional commit с явным Backlog ID (или `<BACKLOG-ID>: краткое действие` по шаблону Dogapp):
```text
feat(UNITY-011): export unified V41 district for Unity URP
chore(GITHUB-001): adopt Dogapp GitHub sprint rules and project sync
docs(RES-001): audit 3D Russian urban asset sources for URP
```
В конце спринта или крупной задачи — один аккуратный логический squash-коммит вместо серии мелких технических коммитов.
