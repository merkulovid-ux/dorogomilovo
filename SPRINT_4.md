# Sprint4 — детальная дворовая секция у пятого подъезда

Статус: Planning проведён16.11.2026 после диалога с пользователем. Первоначальный план Unityотменён пользователем, сохранён в00_Admin/SPRINT_4_SUPERSEDED_DRAFT.md только как история. Gateпосле Review3→Retro3→Forecast3 PASS. Новый план создан совместно: пользователь выбрал Blender, секцию, детальный результат,9SP и таймбокс.

## Зачем — Sprint Goal
**Дворовая секция у пятого подъезда узнаваемо соответствует фотографиям по шагу и ширине окон, устройству балконных дверей и связи балконов с пожарной лестницей — в детальной редактируемой модели Blender.**
Польза: убрать условный равномерный ритм генератора и получить доказуемый образец настоящего дворового фасада для дальнейшей реконструкции дома. Sprint Goal — обязательство по направлению/ценности; список работ — прогноз объёма, не обещание неизвестных фактов.

## Таймбокс и доступная capacity
16–30ноября2026, Europe/Moscow, две календарные недели по прямому выбору пользователя. Граница завершения —30ноября; конкретный час Review не назначен. Спринт не продлевается автоматически ради всех карточек. Никаких автоматизаций событий без отдельного запроса.
Выбранный объём9SP=8продукт+1процесс; stretch0. Это осознанное увеличение против прежней гипотезы3SP/цикл, НЕ новая измеренная скорость. Фокусированные часы и доступность пользователя не измерены; риск переноса высокий. Таймбокс не прогноз полного завершения и не обход лимитов. Предыдущие завершённые циклы3/3/3SP не переписываются. SPотносительны; не часы и не дни.

## Что — Sprint Backlog
|Sprint ID|Backlog ID|SP|Ожидаемый результат|Статус|
|---|---|---:|---|---|
|S4-01|H4-003A|8|Детальная дворовая секция: схема источников/осей, окна/балконные двери, пожарная лестница/площадки, материалы, source-проверка и QA|needs_review|
|S4-02|PROCESS-074|1|Версионная связь sourceSHA↔кадр и отклонение устаревшего кадра; positive/negativeпроверки на артефактахсекци|done|

H4-003A — дочерний срез H4-003, со ссылкой на H4-005 для дверей/лестниц. Родители не закрываются/не суммируются с дочернимSP. H4-005B/B1Unityqueued/deferred_by_user, не committed. PROCESS073 остаётся queued; его урок «наблюдение→гипотеза→тест» применим как дисциплина, но отдельная реализация карточки не засчитывается.

### Граница продукта
Поле над подъездом5, от балконной группы слева до пожарной лестницы справа, от нижнего фасадного уровня до кровли. На первом проходе границы связываются с конкретными видимыми ориентирами06/12 (01 относится к первому подъезду и исключено) и вторым видом; название секции не доказывает кадастровую/мировую привязку. Детализация: видимые проёмы и откосы, рамы/разделения стёкол, балконные двери, плиты/парапеты/остекление по вариантам, лестница/площадки/ограждения и наблюдаемые крепления. Скрытые части не выдумывать. Оборудование/коммуникации включать в пределах выбранного поля только по наблюдаемости, не расширяя в соседний район.
ВходV14 и основной master сохраняются; работа в отдельной ветке/файле сцены. Если мировая привязка не доказана, итог — самостоятельный детальный фрагмент с явной локальной системой координат; это не считается размещением в полном доме.
Не входят Unity, интерьеры, остальные5входов, гаражи/площадки/автомобили/весь двор, публикация/покупки, непроверенные скрытые конструкции. Пользователь выбрал полную детализацию одного поля, а не условный блокинг.

## Definition of Ready и источники
Есть реальный пользовательский выбор/цель/границы, родительH4-003, известный дефект изcourtyard-window-layout-audit.json и предварительнаяcolumn-map. Источники: References/Facade/SourceReview20261112/rear-gallery-06.webp и дополнительный gallery12.webp; photo01=подъезд1, исключён; courtyard-window-source-register.json/column-map/model-reconciliation.json; дополнительные пользовательские фото и панорамы — после проверки идентичности. Старые наблюдения/схемы — кандидаты, не обмеры. PH025/026 не считать автоматически тем же подъездом. Реальная полнота покрытия верхнихдверей/крепежа остаётся риском. Перед детальным моделированием провести source-readinessконтроль; недостаток источника назвать, не скрывать.

## Как — план выполнения и передачи
WIP≤1. Первый приоритет — source/intake H4-003A; прежде чем тратить полный рендер, подключить малый проверяемый шаг074 как отдельную карточку с передачей WIP, а не две in_progress.
1. Аналитик/архитектурный художник: заново открыть исходники, зафиксировать хеши, видимые ориентиры, границы и даты. Перечень различий текущего реального mesh против фото. Тест камеры/плоскостей до метрическихвыводов.
2. Разметить оси/этажныеполосы и типы окон, отдельно балконныедвери/доступклестнице. Таблица видимое/скрытое/оценка, независимые признаки для проверки. Измерения и относительные оценки вбиблиотеке.
3. Создать обратимый исходный фрагмент и сначала проверить крупные объёмы/проёмы. Не растягивать геометрию ради некорректной камеры; первичный контроль до детализации.
4. Художник: детализировать группы окон и балконов; затем лестницу, площадки и видимые стыки/крепления. Индивидуальные варианты не заменять циклическим шаблоном. Каждый проход — малый фиксированный контрольный вид.
5. Материалы/UV: единая базовая кладка с поправкой на освещение, стекло и окрашенный металл отдельно; умеренный локальный износ по источнику, без случайных фасадных пятен. Не переносить старую normalmap на чужуюUV.
6. Tools074→QA: render_provenance.py реализован; PROCESS074 implementationDone1SP, пять positive/negativeпроверок passed; эффектnot_measured. Проверить актуальную пару/изменениеsourceSHA/renderSHA, ограничения путей и отсутствиеобъявлениясходства изhashPASS. Связать с реальным конечным кадром секции.
7. QA: повторно открыть итог, измерить bounds/оси/нормали/конечность/стыки/перекрытия; увидеть нейтральные общий и крупные кадры, сопоставить исходники в двух ракурсах с записанной неопределённостью. Второй ракурс не выдавать за независимый, если это поворот однойпанорамы.
8. Handoff: исходник/хеш/снимок, source-vs-model и3главныхоставшихсярасхождения, актуальныеbacklog/размеры/состояние. Пользовательская оценка и техническийPASS отдельно.

Разбиваем работу на проверяемые малые проходы; SP подэтапам ретроспективно не присваиваем. При новой информации план адаптируется без потери SprintGoal; крупное изменениеграниц обсуждается с пользователем. Невыполненные критерии остаются not_done/needs_review и показываются наReview.

## Definition of Done — продукт
- Один детальный редактируемый фрагмент в выбранных границах с привязкой наблюдаемых деталей к источникам.
- Подтверждены порядок/типы/относительные интервалы проёмов; балконныедвери, лестница/площадки соответствуют наблюдаемым связям. Точные метры не называются обмерами без основания.
- Библиотека размеров хранит каждый применённый размер/единицу/метод/неопределённость. Скрытые детали и непроверенные координаты перечислены.
- Реальный сохранённый файл повторно открыт; конечныевершины, bounds, нормали/стыки и отсутствие заметных артефактов проверены. Недостаточно только manifoldPASS.
- Просмотрены свежие нейтральные общий/крупный кадры с versionSHAmanifest; выполнено source-сопоставление по двум подходящим видам. Состояние сходства явно отдано пользователю; при необходимости humanacceptancepending/needs_review.
- V14/домmaster/Unityнеизменены без обоснованной отдельнойоперации; snapshot и rollbackсохранены, узкийgitdiffпроверен.

## Example Mapping
Синие правила и зелёные Given/When/Then, красные вопросы — canonicalH4-003A/PROCESS074 в BACKLOG.md. Цветпримеранеозначаетприёмку. Важные сценарии: широкоеокно не подменяется узким изcyclicpattern; балконнаядверь связана с площадкойлестницы; невидимыйкрепёж неполучаетвымышленныйточныйразмер; новыйsourceSHAделаетстарыйкадрstale.

## Роли и соглашения
Пользователь — продуктовый выбор/цель/приёмка. Codex: ведущаяархитектурно-аналитическаяперспектива→художник/tools→QA→ScrumMaster. Это не отдельныелюди/независимыеголоса. Применяются AGENTS,TEAM_RULES, AI_DEVELOPMENT_WORKFLOW, RC01..12 поscope, ARCHITECT_ARTIST_WORKFLOW, grill-me/grilling, game-archviz/reference-cameras/survey-control по необходимости. Бесплатно/экстерьер/разрешённыеассеты. Только подтверждённыйfreeOmniRoute; нетмаршрута=not_run, безpaidfallback. Не запускатьдубликатBlender; реальныепроцессы перед каждымзапуском. Никаких внешнихфотоотправок без разрешения.

## Риски и реакция
|Риск|Реакция|
|---|---|
|9SPпротивистории3SP|Высокийрискпереноса принят пользователем; таймбокс нерастягивать; каждыйDailyсверятьостаток/цель|
|Неоднозначность секции/перекрытые верхниедетали|Сначалаориентиры/второйисточник; непроверенноепометить; невыдумывать|
|Перспектива/несовместимаякамера|Отдельныетестыплоскостей, holdout, sourceпиксели неравныметрам|
|Слишкоммного мелкихвариантов|Крупнаяформа→одинконтрольныймодуль→разрешённоеповторение→локальныедетали|
|Старыекадры/материалы/UV|074manifest и фактический крупныйретест; checksumнеподтверждаетсходство|
|Среда/лимиты/недоступность пользователя|Сохранитьсостояние, не обходить; молчаниенепринимаетспорныйвариант|

## События и контроль
Planningфактическизавершён после ответов пользователя. При каждомрабочемвозобновлении Daily: что приблизилоGoal, препятствие, следующийпроверяемыйрезультат; это проектнаялёгкаяадаптация, не фиктивная встреча несколькихлюдей. Refinementподдерживает выбранные детали/риски и нерасширяетscopeсамостоятельно. Reviewвконцетаймбокса показывает реальныйрезультат/неготовое и обратнуюсвязь; затемRetro→собственныйforecast→следующееPlanningтолькочерезgate. Окончание16–30ноября не означаетавтоматическийзапусксобытияпланировщиком. Никаких9SPDoneдоQA.

ОсноваScrumPlanning(зачем/что/как; фиксированныйтаймбокс, SprintGoalvsплан): https://scrumguides.org/scrum-guide.html . Это адаптация к пользователю+Codex, не заявление о полноценной человеческойScrumTeam. Предыдущаялокальнаягипотезадо5сфокусированныхдней дляэтогоспринта заменена явнымвыбором двухкалендарныхнедель пользователя.


16.11 development/QA checkpoint: PROCESS074implementationDone1SP. H4-003A detailedcandidateV2 geometryPASS but sourcegateunmet; needs_review, NOT8SPDone. Actual3finalrenders viewed/sourceSHAverified. User requested stopbeforeReview: noReview/Retro/Forecast held, original16–30Novtimebox retained. Reviewreadinesspacket00_Admin/SPRINT_4_PRE_REVIEW.md; noautomaticdevelopment.

16.11 V3 rejected again by user. H4-003A reopened/in_progress WIP1. Additional gallery08–22 downloaded with URL/SHA; contact sheet and full12/21/06 visually inspected. Photo12 reveals broader balcony-stack/catwalk context; V3 isolated D doors remain unsupported. See References/Sprint4SourceIntake20261116/OTHER_VIEWS_REVIEW.md. No geometry/export/Unity change; source identity12 candidate, hidden leaf geometry unresolved. Next: evidence-backed whole connection diagram before any further candidate. Review not held.

16.11 user-directed adaptation: disputed access/window layout remains deferred/open inside H4-003A. Continue independent balcony/concrete materials; no acceptance or Done8SP inferred. Goal/timebox unchanged; unresolved source likeness still blocks full product DoD.

16.11 user leaves disputed windows open in backlog and authorizes continued Sprint4. H4-003A WIP1. Independent V4surface study: ArtSource/Blender/Studies/House4Entry5RearSurfaceStudyV4.blend, restrained procedural parapet paint/concrete variation; no mesh/window changes. Both actual comparison PNG viewed, fresh-process reopen geometrySHA matchesV3, protected master/V14/V3 SHA confirmed, render version pairs current. InitialQA staleScene reference corrected and separatecheckerPASS; no rerender duplicate. Two bump-distance priors registered. Skills game-archviz/game-environment-art; artist→QA handoff completed. Evidence/Sprint4SurfaceMaterials20261116/receipt.json. NoUnity/export/Review, full8SPnotDone; windows remain deferred_open_by_user.

16.11 user balcony defect addressed: prior1.42m glazing left unsupported gap to upper slab. V5extends4enclosed levels to soffit; V6addsupper enclosure/contextsource12+usercorrection; V7joinsupper parapet corners removing visible black seams. LatestArtSource/Blender/Studies/House4Entry5RearBalconyHeightV7.blend. Actualupper-cover-v7.png and midbalcony views inspected, fresh reopen contact/open-balcony checks PASS, allgeometry outside targetedbalconies unchanged fromV4; versionpair verified. Canopy presence userconfirmed, precise dimensions/upper frame divisions remain priors.10dimensions registered. SourceV4/V5/V6preserved; ladder-side disputed accesses remain deferred open. H4-003A WIP1, notDone8SP; noUnity/master change orReview. Skillsgame-archviz/reference-cameras; artist→QA completed. Evidence/Sprint4BalconyHeight20261116/v7-receipt.json andv7-qa.json.

17.11.2026: development/QA checkpoint V8. H4-003A needs_review, не8SPDone; PROCESS074Done1SP; WIP0. Отложенные окна и неполный source-gate явно сохранены. Review/Retro/Forecast не проводились. Актуальная передача:00_Admin/SPRINT_4_PRE_REVIEW.md.

17.11 новая активная цель пользователя разрешает дальнейшую автономную работу. Предыдущая остановка перед Review снята для продолжения; фиксированный таймбокс16–30ноября сохраняется. Текущий шагH4-003A: диагностическая плоскость стены/камера, без изменения отложенных проёмов. PROCESS066транспорт работает, парная проверкаpartial, проектная консультация pending. Review/Retro спринта4 не объявляются проведёнными.

17.11 Sprint4H4-003A WIP1: independentphoto12manualcontrols saved, sixfitcontrols/eightunusedchecks; maxcheck6.85px inclfoliageB1,nonbottommax3.80px; rawresidualskept. Actualsource12registrationPNG andwallblend viewed. Newfinding: A/Bsame-numberwindowsNOTsource-confirmedequalZ;localframeedgesdifferfromcentrejoins,2columnHabsorbsaffineshear. Centredsquarepixel/orthogonalmodelassumption givesnegativef²; causeunresolved, no roofstretch. Source-to-sourceHuseful, full3DcameraDoDNOTPASS. V8/source hashes unchanged. SixnumericregressiontestsPASS. OmniRouteactualarchitectureDLTrequestrun02548929-b21f-4d0f-acdc-9988d2a0d9d1 answeredHTTP200,Qwen3-14B,356tokens; genericno projectdata. Acceptedrank/noncollinearity; rejectedNDCwording; modifiedsynthetictest toheldoutgeometry. Receiver-specificprojectAIHordeconfirmationstillpending. Next: independenthorizontalconstraints/windowhead-silldirections and separatebalconyplane. Sprint4fixed16–30Nov, noReview/Retroheld. Evidence/Sprint4TwoView20261117/REVIEW.md is technicalanalysis, NOTSprintReview.

<!-- SOURCE_CHECK_CURRENT_20261117 -->
## Текущее состояние —17.11.2026, проверка направлений
H4-003A in_progress, WIP1. V8 не изменён; полный camera/sourceDoD не пройден. По независимым кромкам9/9 противоречат конкретному прежнему H с равными A/Bвысотами;4/4нижние проверки совместимы с направлением по верхним. Схема уровней и отдельное совмещение выступающих экранов балконов сохранены и просмотрены:5ясных checks2.67px, wall-transfer10.97px; метрическая глубина не установлена. Отложенные окна C/D не менялись.
OmniRoute PROCESS066 bounded implementationDone, unestimated/emergent, не входит в9SP Sprint4. Специфическое согласие AIHorde получено; реальный проектный Qwen3-14Bответ616токенов, runf1a35325-c0a1-43eb-9ca6-e0f67434f6b4. Фото/адрес/ключи/cookies не отправлялись. Предыдущие pending-consent/404notes ниже — история. Парная проверка второго ревьюера остаётся partial/timeout.
Доказательства: Evidence/Sprint4FrameDirections20261117/ANALYSIS.md; Evidence/Sprint4BalconyPlane20261117/registration.json; Evidence/OmniDebug20261117/DEBUG_STATUS.json. Навыки: grill-me/grilling, game-reference-cameras, game-survey-control; аналитик→tools→QA→handoff. PROCESS074Done1SP; H4-003A8SPнеDone. Sprint4активен16–30ноября, Review/Retro/Forecastнепроведены.
Следующее действие разработки: независимые вертикальные кромки/согласованная система направлений, затем проверка камеры на отложенных точках; не новые косметические варианты. Unity остаётся отложен.
<!-- /SOURCE_CHECK_CURRENT_20261117 -->

18.11 H4-003A WIP1. По фото06 и кромкам рам B2/B3 располагаются между соседними центрами A. Порядок сохраняется в 5 расчётах с исключением окна и 1000 пробах погрешности. Гипотеза чередования локально устойчива. Метрический сдвиг, верхние уровни и камера открыты. Разбор и PNG: Evidence/Sprint4JambDirections20261118/ANALYSIS.md. Следующее действие — проверить чередование по отдельным направлениям на фото12. V8, спорные проёмы у лестницы и Unity сохранены. Sprint4 активен 16–30 ноября.

18.11 H4-003A WIP1. Независимая разметка фото12 поддерживает тот же локальный порядок окон, что фото06. B2 между A2/A3, B3 между A3/A4. Горизонтальные лучи сохраняют порядок в 984/1000 пробах. Полная поправка на перспективу нестабильна: 359/1000 проб с линией схода внутри поля, 636/1000 сохраняют порядок. Физический шаг и масштаб открыты. V8 проверен SHA, Unity отложен. Доказательства: Evidence/Sprint4Source12Directions20261118/ANALYSIS.md. Следующее действие: проверить независимую шкалу или обратимый вариант раскладки по обоим видам.

Sprint 4 · H4-003A, WIP 1. V26 остаётся базой для сверки фасада. V27 — отдельный вариант левого выступа у скамьи (Q07). Кадр и модель связаны манифестом, при повторном открытии подтверждены контакт с поверхностью и зазор до скамьи в модели. Размеры выступа оценочные. Q02 и Q08 ждут ракурсов с видимыми торцами настилов, порогами и полным контуром D1. PROCESS-074 завершён, 1 SP. H4-003A остаётся в работе, 8 SP. Следующее событие — Sprint 4 Review в конце согласованного таймбокса. Материалы — 00_Admin/SPRINT_4_PRE_REVIEW.md.

30.11.2026 · **Sprint 4 закрыт на границе таймбокса** (`Review` → `Retrospective` → `Forecast`): [SPRINT_4_REVIEW.md](SPRINT_4_REVIEW.md), [SPRINT_4_RETROSPECTIVE.md](SPRINT_4_RETROSPECTIVE.md), `00_Admin/ESTIMATION_AND_FORECASTING.md` (`FORECAST_UPDATED_AFTER_SPRINT_4`). Итог: `PROCESS-074` `1 SP` `done`; `H4-003A` `8 SP` переведена в `needs_review` (`technical_verification: passed` после чистой врезки `V41` в `DorogomilovoUnified.blend`, `342/342` лучей, `0` копланарных дублей, 6 свежих рендеров из Blender; `human_acceptance: pending`, `Q02`/`Q07`–`E12`/`Q08` открыты). `WIP=0`, следующее событие — `Sprint 5 Planning`.
