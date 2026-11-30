## Описание изменений
- **Backlog ID:** `<H4-... / YARD-... / GITHUB-...>`
- **Спринт:** `Sprint N`
- **Краткий итог:** что изменено и почему.

## Чеклист качества и правил проекта
- [ ] Изменения в 3D выполнены сначала в `DorogomilovoUnified.blend` (`PROCESS-077`), а не поверх сгенерированного Unity-ассета.
- [ ] Пройдены `python -X utf8 Tools/sprint_process.py current` и `python -X utf8 Tools/test_sprint_process.py`.
- [ ] Пройден `node --test Tools/test_github_project_sync.mjs` (если затрагивалась синхронизация).
- [ ] Разделены `technical_verification` и `human_acceptance` (технический PASS не выдаётся за визуальную приёмку пользователя).
- [ ] Проверена гигиена публичного репозитория: `0` секретов, `0` файлов `/References/`, `/ArtSource/`, `/Evidence/`, `/Builds/`, `.blend`, `.fbx`, `.png`, `.exe`.
- [ ] Синхронизирован [GitHub Project #5](https://github.com/users/merkulovid-ux/projects/5) (`node Tools/sync_github_project.mjs`).
