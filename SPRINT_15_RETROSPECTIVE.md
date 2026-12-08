# Sprint 15 — ретроспектива

Статус: проведена `08.12.2026` строго по шаблону `00_Admin/SPRINT_RETROSPECTIVE_TEMPLATE.md` (с Process Recall, разбором опыта выполнения крупного пакета `34 SP` на ПК с 7.9 GB RAM без единого carryover, анализом 4 дефектов, пойманных визуальным QA, и конкретными Action Items на Sprint 16).

## Process Recall — проверенные правила

Перед анализом восстановлены и сверены:
- `AGENTS.md` (проекта и плагина `dorogomilovo-project`), `00_Admin/TEAM_RULES.md`, `00_Admin/ADR/ADR-0001-github-ssot-and-visual-atlas.md`, `00_Admin/ADR/ADR-0002-seasonal-architecture-winter-spring-summer.md`
- `.ai-workspace/RECONSTRUCTION_WORKFLOW.md` (`RC-01..RC-12`), `00_Admin/PBR_SWARM_VIDEO_AUDIT_2026-12-08.md`, `00_Admin/EXTERNAL_AI_CURRENT_POLICY.md`
- `SPRINT_15.md`, `SPRINT_15_REVIEW.md`, `00_Admin/ESTIMATION_AND_FORECASTING.md`, `00_Admin/GIT_TRACKING_POLICY.md`
- Договорённости пользователя (`08.12.2026`): 5-агентный видео-PBR, включение всех 13 новых карточек (`34 SP`) в Sprint 15, щадящий режим для ПК (`7.9 GB RAM`, 1 тяжёлый процесс за раз), обязательный `grill-me` с просмотром реальных 4K-кадров перед моделированием.

## Что сработало

- **Пакетная волновая стратегия на ПК с `7.9 GB RAM`:** вместо 13 отдельных сборок Unity (что заняло бы часы и перегрузило бы память) мы проверили критичный блокер `VIS-004` + `YARD-032` в Волне 1, затем последовательно собрали Волны 2–4 в `.blend` и `SEASON-005` в Unity, и выполнили **одну чистую сборку Unity (`3–4 мин`) + один быстрый фикс-проход (`3 мин 13 сек`)**. Результат: `34 / 34 SP`, `carryover = 0 SP` (11-й спринт подряд), без зависаний и OOM!
- **Глубокая диагностика `VIS-004` (белые «паруса» берёз):** вскрытие обеих причин (Blender `DECIMATE` + Unity `UnityMeshSimplifier EnableSmartLink=true`) и внедрение scale-invariant `bmesh` sail pruner (`remaining=0`) сняло главный визуальный блокер зимнего режима навсегда.
- **Визуальный просмотр ВСЕХ 18 свежих Unity 6 URP рендеров глазами:** мгновенно поймал 4 реальных визуальных бага (зеркальный `U` на `D-`, наложение окон южного торца, старую стену `YARD010B :: OSM boundary walls` перед СВ-воротами и санитизированные подчёркивания имён `.mat` в `SeasonNightGlowController`) — и все 4 были закрыты и перепроверены глазами до закрытия спринта!
- **Мировой cell-хэш в `Dorogomilovo/WindowNightEmission.shader`:** позволил получить живое выборочное вечернее свечение окон (`~28%` `2800K` + `~7%` `5000K`) без дробления мешей и при 100% сохранённом `Static Batching`.

## Что не сработало

- **Зеркальные UV на восточных (`D-`) вывесках в первом проходе Wave 4:** не проверили ориентацию `AXIS_ALONG` при взгляде со стороны реки до сборки, пришлось делать повторный экспорт и билд.
- **Забытая ловушка Check 9 (`dogpark` + `fence` в имени объекта `YARD-033`) и старая стена `YARD010B :: OSM boundary walls` в створе СВ-ворот:** при переносе узла (`YARD-035`) нужно всегда делать быстрый `bmesh`/bbox-аудит старых OSM-стен в новой зоне ДО экспорта.
- **Прямой запуск `& $unity ...` в PowerShell без ожидания дочернего процесса:** вернул управление раньше времени; запуск через `python subprocess.run(..., env=ue.child_environment())` оказался 100% надёжным.
- **Upstream AI Horde в OmniRoute и host TLS-прокси при `git push`:** оба внешних ограничения сохраняются; фиксируем честно без обхода SSL и без платного fallback.

## Причины / повторяющиеся закономерности

- **Санитизация имён `.mat` в Unity (`UnifiedDistrictV41Build.cs`):** все спецсимволы и пробелы в имени материала заменяются на `_` (`H4010E____Frieze_Interier_Salon`). Любой runtime-контроллер (`SeasonController` в `SEASON-002`, `SeasonNightGlowController` в `SEASON-005`) ОБЯЗАН нормализовать `mat.name.Replace('_', ' ')` перед поиском токенов!
- **Ориентация `D-` (речная грань дома №4):** при взгляде от реки на запад к дому ось `+S` идёт **слева направо** (`u: 0 → 1`), `+Z` идёт **снизу вверх** (`v: 0 → 1`) → стандартный порядок UV `((0,0), (1,0), (1,1), (0,1))` верен для всех вывесок на `D-`.

## Действия следующего спринта (Sprint 16)

| Действие | Ответственная роль | Срок / триггер | Критерий и проверка эффекта |
|---|---|---|---|
| Вернуться к консервативной capacity **`8 SP`** после разового `34 SP` спринта (`SEASON-002` `3 SP` + `SEASON-003` `3 SP` + `YARD-030` или `SEASON-004` `2 SP`) | Scrum Master / PO | Sprint 16 Planning | Сбалансированный объём `8 SP`, `carryover = 0 SP`, высокая предсказуемость |
| В `SEASON-002` (`SeasonController`) обязательно использовать нормализацию `mat.name.Replace('_', ' ')` и проверять чистоту `git status` по `*.mat` после `F9` (`Winter/Spring/Summer`) | Tech Artist | Sprint 16 | Мгновенное переключение `F9` Зима ↔ Весна ↔ Лето + `Season_Winter_Snow :: ENV003H :: Kievsky Christmas Tree` скрывается летом |
| При внедрении `SEASON-004` (`TimeOfDayProfile_Evening`) подключить лёгкий URP Post-Processing Bloom Volume поверх `SeasonNightGlowController` | Tech Artist / QA | Sprint 16/17 | Живой мягкий ореол на вывеске `ИНТЕРЬЕРНЫЙ САЛОН`, `baxter`, контуре кровли и 5-шаровых фонарях |
| Запускать Unity batchmode строго через `subprocess.run` + `unity_environment.child_environment()` (никогда голым `& $unity`) | Dev / QA | Постоянно | Гарантированный синхронный `UNITY_EXIT_CODE` без ложных нулевых выходов |
