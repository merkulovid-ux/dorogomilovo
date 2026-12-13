# Sprint 29 · Обзор 13 декабря 2026

## Коррекция после обзора · 13.12.2026
[Повторная проверка](00_Admin/SPRINT_29_QA.json) проведена после первоначального обзора, нарушение порядка сохранено. Результат сейчас — 2 done, 8 todo, 0 needs_review. Семь задач с первоначального обзора возвращены на доработку. Прежние числа ниже относятся ко времени события. С №30 обязательна проверка pre-review до демонстрации.

Цель достигнута частично. По вечернему проезду можно пройти в обе стороны. Выход к воде на развороте трудно найти. Полный путь не снят. Из десяти задач две процессные выполнены, семь на проверке, VIS-011 возвращается в работу при следующем планировании по приоритету. Приёмка игроком открыта. H4-007 заменила отложенную YARD-028 по уточнению пользователя. Не считать фонари у подъездов готовыми.

## Демонстрация и проверка

[Кадры игры](Evidence/Sprint29/review.jpg) · [Маршрут](Evidence/Sprint29/SeatWalk/sheet.jpg) · [Лавочка до и после](Evidence/Sprint29/SeatPlayer/compare.jpg). Локальные материалы. На одном плане сравнить входы E6 и E5, далее бортик Q07, гаражи, галерею и витрину. На развороте найти направление к воде без подсказки. Уверенный ориентир не выявлен.
Tools/verify_unified29.py подтвердил Player, SHA256 уровня в SeatPlayer/verified.json и 46 кадров. Tools/walk29.py проверяет движение, цветовой индикатор не проверяет навигацию. Сравнение с 28 по 32 кадрам проводилось до обновления скамеек. Общая производительность и звук не оценены.

## Продуктовое исследование и аналитическая панель Codex

[Unity Frame Debugger](https://docs.unity3d.com/6000.0/Documentation/Manual/FrameDebugger.html) позволяет разбирать кадр по событиям отрисовки. [Rendering Profiler](https://docs.unity3d.com/6000.0/Documentation/Manual/ProfilerRendering.html) даёт показатели отрисовки. Сравнить один и тот же кадр игры с двумя материалами и атласом при одинаковой камере. Нулевые счётчики пакетного Editor не доказывают экономию.
Product — следующая ценность для игрока в читаемом маршруте до набережной. UX/Quality — проверить на непрерывном видео без телепортации. Engineering — сохранить исходные материалы до замеров. Security/Privacy — исходные видео оставлены локально. Legal RF — не делали правового заключения, новые сторонние ассеты не публиковались. Это аналитика, интервью не проводились. OmniRoute not_run, 127.0.0.1:20128 без слушателя, ответа нет.

## Независимая проверка PROCESS-090

- Architect · C:/Users/U_M16X2/.codex/skills/game-development/3d-games/SKILL.md. p_Q07, gallery18, Bench29.cs. Проверять идентичность лавочки для двух дуг.
- Courtyard/Props · C:/Users/U_M16X2/.codex/skills/game-development/game-art/SKILL.md. p_D, p_D_reverse, p_D_end, UnifiedDistrictV41Build.cs. Оставить геометрию, проверить торец.
- Tech Artist/Audio · C:/Users/U_M16X2/.codex/skills/unity-developer/SKILL.md. ReconstructionWalk.cs и ночные кадры. При пороге 5/255 переключение будки меняет 51 770 пикселей A, 31 042 A_road, ноль в C и H_side. Аудиозаписи проверки нет.
- PO/Persona · C:/Users/U_M16X2/.codex/skills/acceptance-orchestrator/SKILL.md. SeatWalk/sheet.jpg, player.log, walk29.py. Проверить разворот от первого лица.

## Решения по задачам

### [PROCESS-094](https://github.com/merkulovid-ux/dorogomilovo/issues/182) · QA → QA · done

Исходный провал 10 → 0 пикселей оставлен в отчёте вместе с повтором. При следующих изменениях сохранять обе серии.

### [LIGHT-026](https://github.com/merkulovid-ux/dorogomilovo/issues/176) · Unity → QA · needs_review

При 85% контрольная область дала 18 пикселей вместо 0. На обоих проходах пять опор без провалов по метрике. Проверить видимость поворота до воды в реальном времени.

### [PROCESS-092](https://github.com/merkulovid-ux/dorogomilovo/issues/178) · QA → QA · done

SeatWalk — 2 × 90,3 м, по 526 кадров, без боковых столкновений и потери контакта. Добавить переход из двора до видимой набережной.

### [DEF-23-02](https://github.com/merkulovid-ux/dorogomilovo/issues/165) · Unity → QA · needs_review

E6 темнее E5 на паре подходов, свет у порога виден. Лампа будки локальна. Сопоставить пороги при единой экспозиции с видео 210725, 00:12.

### [H4-007](https://github.com/merkulovid-ux/dorogomilovo/issues/59) · Архитектор → QA · needs_review

Шесть поворотов Q07 и 12 дуг. Спинки видимы. В gallery18 опоры изогнуты, в игре прямые, верх бортика однотонный. Проверить принадлежность обеих опор одной лавке, зазор, верх кладки и наличие лавочки E6.

### [REF-066F](https://github.com/merkulovid-ux/dorogomilovo/issues/160) · Художник → QA · needs_review

На F_face читаются два уровня и разные отражения. Сверить рамы на F_close и высоту проёмов с фото.

### [REF-066H](https://github.com/merkulovid-ux/dorogomilovo/issues/159) · Художник → QA · needs_review

H_side_night сохраняет отражение и не меняется от лампы будки. Проверить яркость витрины в движении.

### [REF-066D](https://github.com/merkulovid-ux/dorogomilovo/issues/156) · Архитектор → QA · needs_review

Мурал виден с двух сторон. У двух пар ворот на торце не различимы ручки и петли. Снять две пары фронтально и под углом, сверить с фото.

### [VIS-011](https://github.com/merkulovid-ux/dorogomilovo/issues/167) · Техарт → QA · todo

Отклонение цвета атласа 65 → 1 из 255. Выигрыш не подтверждён, в Player оставлены два материала. Измерить вызовы в Player и проверить Normal/AO, микрофактуру и балконное стекло.

### [UNITY-001](https://github.com/merkulovid-ux/dorogomilovo/issues/20) · Unity → QA · needs_review

Единый Sprint29Seats, 671 зависимость, 46 кадров, два прохода. Остались LOD, память, путь до воды и визуальная приёмка.
