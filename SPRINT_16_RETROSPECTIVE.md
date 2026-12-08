# Sprint 16 — ретроспектива

Статус: проведена `08.12.2026` строго по шаблону `00_Admin/SPRINT_RETROSPECTIVE_TEMPLATE.md`.

## Process Recall — проверенные правила
- `AGENTS.md`, `00_Admin/ADR/ADR-0002-seasonal-architecture-winter-spring-summer.md`, `SPRINT_15_RETROSPECTIVE.md` (нормализация имён `.mat`, `subprocess.run` для Unity, консервативная capacity `8 SP`), `00_Admin/GIT_TRACKING_POLICY.md`.

## Что сработало
- **Возврат к консервативной capacity `8 SP`:** идеальный ритм — все 3 карточки (`SEASON-003`, `SEASON-002`, `SEASON-004`) выполнены целиком за один рабочий цикл (`carryover = 0 SP` 12-й спринт подряд, сборка `3m14s`).
- **Сработавший урок Sprint 15 (`mat.name.Replace('_', ' ')`):** с первого запуска `SeasonController` нашёл `44` сезонных материала, а `SeasonNightGlowController` — все `16` эмиссивных материалов без единого пропуска!
- **Парные QA-рендеры (`Winter Day` vs `Summer Day` vs `Winter Evening`):** визуально подтвердили работу `F9` и `F10`, честный `RestoreOriginalMaterials()` и мгновенно выявили мелкий зазор под куполом Radisson.

## Что не сработало
- **Первая компиляция Unity упала за 21 секунду (`CS0234`)** из-за отсутствующих ссылок `Unity.RenderPipelines.Core.Runtime` и `Unity.RenderPipelines.Universal.Runtime` в `Dorogomilovo.Runtime.asmdef` (починено мгновенно).
- **Золотой купол Radisson (`SEASON004`)** на дальнем плане оказался визуально отделён от крыши соседнего корпуса (нужен барабан-опора в Sprint 17).
- **Хостовый TLS-прокси (`UNABLE_TO_VERIFY_LEAF_SIGNATURE`):** стабильно блокирует и внешний AI Horde в OmniRoute, и `git push` (не обходим SSL; фиксируем честно как инфраструктурное ограничение хоста).

## Действия следующего спринта (Sprint 17)
| Действие | Ответственная роль | Срок / триггер | Критерий |
|---|---|---|---|
| Перед добавлением новых `using UnityEngine.Rendering.*` в `Runtime/` всегда проверять `Dorogomilovo.Runtime.asmdef` | Dev / Tech Artist | Постоянно | `0` ошибок `CS0234`/`CS0246` на первом запуске Unity |
| Подвести барабан-подкупольник под золотой купол Radisson в рамках следующего инкремента окружения | 3D Artist | Sprint 17/18 | На `unity-s16-winter-day-a07.png` купол визуально опирается на корпус |
| Провести 4-агентный роевой PBR перед Sprint 17 для выбора оптимальных `8 SP` следующего спринта | Scrum Master + Рой | Немедленно перед Sprint 17 Planning | Сводный отчёт `00_Admin/PBR_SWARM_BEFORE_SPRINT_17_2026-12-08.md` + `PBR_BEFORE_SPRINT_17_2026-12-08.md` |
