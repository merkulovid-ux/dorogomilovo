# Sprint Event Sequence Gate

PROCESS-061: тот же порядок и условия Dogapp, CLI адаптирован к Unity/Python без npm-зависимости.

1. Sprint Review.
2. Retrospective.
3. Forecast update.
4. Следующий Sprint Planning.

До создания `SPRINT_N.md` выполнить:

```powershell
python -X utf8 Tools/sprint_process.py check --next N
```

Для N > 1 требуются прошлый plan/review/retro, точный marker `FORECAST_UPDATED_AFTER_SPRINT_<N-1>` после фактического пересчёта, последняя строка `Next Scrum event: Sprint N Planning` в activeContext. Дополнительно Game проверяет завершённые receipts Review → Retro → Forecast по времени в SPRINT_EVENTS.json. Шаблоны и заготовленные будущие события не проходят этот gate.

Для первого спринта явно принят bootstrap: истории предыдущих Game-спринтов нет, фиктивный Sprint 0 не создаётся, velocity не переносится из Dogapp. Исключение действует только для N=1. Дальнейшие обходы возможны только по явному указанию пользователя с записью причины.

Текущая согласованность: `python -X utf8 Tools/sprint_process.py current`. Проверки отрицательных случаев: `python -X utf8 -m unittest discover -s Tools -p test_sprint_process.py`. Gate проверяет минимальные артефакты/порядок/WIP/capacity/статусы, а не смысл обзора и не человеческую приёмку.
