# Рабочий процесс ИИ-агента: Бережковская, 4

PROCESS-061, 11.11.2026. Форма цикла перенесена из Dogapp; ссылки и предмет проверок адаптированы.

## Источники истины

`AGENTS.md` и иерархия инструкций → `BACKLOG.json`/активный sprint → `00_Admin/TEAM_RULES.md` → `.ai-workspace/RECONSTRUCTION_WORKFLOW.md` → только релевантные источники/размеры/код. Managed `.ai-workspace/rules` обслуживаются штатным механизмом; их вручную не менять.

## Intake → Plan → Implement → Verify → Handoff

1. **Intake.** Один ID, ведущая роль, тип задачи, User Story при изменении поведения, Story Mapping для пути игрока, Example Mapping для правил/исключений. Восстановить реальные процессы и текущие версии перед запуском.
2. **Plan.** Затрагиваемые файлы/объекты, источники, влияние на библиотеку размеров, зависимости, риски, конкретная команда/изображение проверки и rollback.
3. **Implement.** Узкая обратимая правка; менять генератор до результата. Не смешивать несвязанные геометрию, импортёр и оформление. Сначала небольшой фиксированный фрагмент. Не подменять спорную привязку детализацией.
4. **Verify.** Наименьшая проверка, доказывающая изменение, затем необходимые проверки риска. Не повторять успешную дорогую сборку без новой причины. Проверять фактический файл и свежий кадр. Выполнение команды отдельно от эффекта.
5. **Handoff.** Сделано/файлы/проверено/Clean Code/Karpathy/риски/следующий шаг/передача роли; обновить backlog, sprint, evidence, размеры и state.

## Матрица проверок

| Изменение | Gate / доказательство |
|---|---|
| Источники/обмеры | Исходный URL/файл/hash, адрес/дата/сторона, метод и точность; координата карты не геодезическая истина |
| Геометрия | Повторно открыть blend; конечные вершины, габариты, нормали/топология, просмотр рендера фиксированной камеры |
| Материалы/свет | Одна базовая кладка дома4 с поправкой на свет фото; scale/UV, sRGB/linear/normal; нейтральное и игровое сравнение |
| Blender → Unity | RC-11/12: версии/лицензии, профиль осей/метров, фактический импорт, PBR, повторное обновление ссылок, сохранённый rollback |
| C#/runtime/build | Компиляция/Windows build по scope, ground/movement/wall/roof probes, реальный pipeline/шейдер/отсутствие magenta, просмотр свежего кадра |
| Бэклог/процесс | `python -X utf8 Tools/sprint_process.py current`; sequence preflight; JSON/UTF-8/ссылки; визуальный просмотр изменённого HTML |

## Рабочие артефакты

Canonical `BACKLOG.json`; генерируемые `BACKLOG.md/HTML`; `SPRINT_N.md`, `SPRINT_N_REVIEW.md`, `SPRINT_N_RETROSPECTIVE.md`; оценки/прогноз и журнал событий в `00_Admin`; `Evidence` для фактических результатов. Review/Retro создавать как проведённые только по выполненному событию. Шаблоны — [SPRINT_REVIEW_TEMPLATE.md](SPRINT_REVIEW_TEMPLATE.md), [SPRINT_RETROSPECTIVE_TEMPLATE.md](SPRINT_RETROSPECTIVE_TEMPLATE.md).


Consultant contract adopted 2026-11-13: [AI_CONSULTANTS.md](AI_CONSULTANTS.md). Applies to Planning/PBR, substantive QA, Review and Retro; failures recorded honestly.
