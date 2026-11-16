# Sprint3 — проведённый Sprint Review, 16.11.2026

## Контекст и решение
Цель: один исправленный прототип пятого подъезда дома4, H4-005A,3SP. План принят16.11; длительность сфокусированной работы и пауз не измерена. Stretch0. Все6подъездов, соседние объёмы, мировая привязка и Unity-перенос вне committed scope.

Результат: H4-005A выполнен как ограниченный Blender-прототип V14. Implementation3/3SP. ParentH4-005 не закрыт. Реальная обратная связь пользователя: «визуально мне нравится, проведи обзор спринта». Зафиксирована положительная оценка показанного внешнего вида; это не полная приёмка обмеров, игровой сцены или разрешение публикации. release_decision=not_requested, measured_effect=not_measured.

## Демонстрация
В текущем чате ранее показан итоговый нейтральный кадр V14 Evidence/Sprint3PreReview20261116/entry5-final-joined.png. На нём исправленный экран и клумба в боковых границах, дверь с решётками за стеклом и креплениями сзади, отсутствие коробок подъезда1, край козырька и лёгкий износ. Ответ пользователя положительный. Дневной/вечерний этюды относятся к V12; не выдаются за проверку освещения V14 или Unity.

Версия: ArtSource/Blender/Studies/House4EntryScreenCorrectedV14.blend.
SHA256 f68fd8c26daad518771ed8167d12da3fdf1592670562b841f8445e56fb288003 — повторно сверён при Review, совпадает с final-qa.json.

## Quality Gate
|Проверка|Результат|Доказательство/ограничение|
|---|---|---|
|Повторное открытие/конечные вершины|PASS|final-qa.json|
|Замкнутость объединённого узла|PASS|0незамкнутых рёбер; сохранённыйV14|
|Решётки/крепёж/исключения|PASS в прототипе|8прутьев/8болтов — выбранные количества; коробки отсутствуют|
|Клумба без бокового вылета|PASS|проверены границы; реальные метры оценочные|
|Материалы/UV|локальный PASS|после объединения и новыхUV чёрные стыки исчезли на просмотренном рендере; без Unity bake|
|Камера/фото|частичная проверка|фото06/07, топология и пропорции; физическая камера/точный масштаб не калиброваны|
|Человеческая оценка внешнего вида|positive_feedback|дословная реплика выше; scope=показанный прототип|
|Unity import/сборка/runtime|not_run дляV14|вне committed Sprint3; старая игра не изменена|
|Backlog/процесс|PASS|current и ExampleMapping валидаторы после обновления|

## Ограничения и переносы
Невыполненных committed карточек не переносим;3SP соответствуют прототипу, не целому дому. Открыты вопросы H4-005: индивидуальные6входов, соседний белый объём/продолжение козырька, короб у скамьи, точные размеры/координаты. Масса листвы и распределение износа приблизительны. Эти вопросы не скрываются техническим PASS.

## Продуктовое web-исследование
Проверено16.11.2026: официальная документация Unity6.0 URP Lit https://docs.unity.com/en-us/engine/6000.0/manual/materials-and-shaders/built-in/shaders-in-universalrp/reference/lit-shader . SurfaceType/alpha определяют прозрачность; Emission и GI имеют отдельные настройки. Вывод для игрока: потеря прозрачности скроет решётки, потеря излучения изменит вечерний вход. Предложение: малый импорт того же фрагмента с фиксированными дневным/вечерним видами до размещения в доме.

Blender Manual baking https://docs.blender.org/manual/en/latest/render/cycles/baking.html напрямую недоступен402; содержание не использовано как проверенный источник. Новых фотографий/правовых выводов по этому запросу не получено. Исследование ограничено продуктовым риском ближайшего переноса, не подменяет его реализацию.

## Аналитическая панель Codex
Это рабочие перспективы одного Codex, не интервью и не независимые голоса.
|Перспектива|Вывод|Backlog impact|
|---|---|---|
|Product|Пользователь положительно оценил вид V14; следующая ценность — тот же вид при прогулке|H4-005B малый Unity-фрагмент|
|UX/Quality|Рендер не проверяет масштаб при росте1.76м и поведение стекла при обходе|контрольный вид и обход вUnity|
|Engineering|Связанные процедурные узлы и transmission нельзя объявить перенесёнными по flatmanifest|явные карты/эквивалентURP и freshimport|
|Security/Privacy|Review выполнен локально; личные фото/данные советнику не передавались|сохранить границу контекста|
|Legal/Compliance RF|Публикация и новые ассеты не запрашивались; новая правовая оценка not_evaluated|не объявлять локальный review разрешением публикации|

Внешняя опора Engineering/UX — документация URP выше; Product опирается на реальный feedback, а не вымышленное web-интервью. Для Security/Legal новые внешние выводы не заявляются.

## Разрешённый советник
Antigravity/Higgsfield исключены действующей EXTERNAL_AI_CURRENT_POLICY.md. Только OmniRoute. Текущая проверка TCP20128 не нашла LISTEN; бесплатный разрешённый маршрут не подтверждён. consultation=not_run, ответа модели нет; выводы панели принадлежат Codex. Платный fallback не запускался.

## Адаптация backlog и передача
H4-005A → done (implementation); human_acceptance=positive_visual_feedback_only. Новая H4-005Bqueued: проверить вUnity изолированный V14 с сохранением материалов, прозрачности и двухсветовыхрежимов, рост1.76м; без непроверенной мировой привязки. Это не commitment следующего спринта и не новый универсальный аудит EXPORT060.

Архитектурный художник → QA: V14и источники; QA → ScrumMaster: фактический PASS/ограничения; ScrumMaster → пользователь: показанный результат и текущий Review. Перспектива Product фиксирует feedback пользователя в указанном объёме.

Review проведён и записан в SPRINT_EVENTS.json. Следующее событие — Retrospective. Retro, forecast, Sprint4Planning сейчас не проводились; закрытие всего цикла Sprint3 не заявляется. Скорость/прогноз здесь не пересчитываются вместо отдельного шага послеRetro.

---

# История промежуточных проверок до финального Review

# Sprint3 — промежуточный обзор входа5,16.11.2026

Проведён аналитический обзор одного инкремента. Спринт остаётся active, H4-005A needs_review, выполненныеSP не засчитываются до разрешения оставшихся критериев. Человеческая приёмка pending, не состоявшаяся встреча команды не изображается.

## Результат и демонстрация

Повторно открыты оригиналы rear-gallery-06/07. Табличка07 подтверждает номер5; исходная мировая привязка всё ещё отдельно. V2 имел отверстия в плоскости бокового участка стены. Новая V4 гипотеза разделяет сплошной внутренний участок с доской и перпендикулярную перфорированную переднюю часть. Нижняя клумба добавлена, цвет окрашенной кладки единый, швы/нормали заданы отдельно. Восстановлены реальные shader-цвета старого Workbench-прототипа: первый белый render и его вход сохранены в FirstRender, ошибка не скрыта.

Фактически просмотрены v4-source07.png, v4-source06-entry-region.png, v4-overview.png. Сцена повторно открыта в Blender5.2.3:113мешей, конечные вершины,0неманифолдных рёбер экрана,20сквозных отверстий по топологии. Количество отверстий — параметр модели, не подтверждённое полное натурное количество. House8V8/b20da5… и V2/906a8d… не изменены. V3 сохранён для сравнения.

## Камеры, неопределённости и отказ от преждевременной интеграции

На одинаковых6видимыхточках06 старая inline-схема RMSE4.55px, L1.1m1.56px; обе камеры fitted по тем же данным. Это сравнение гипотез, не независимая метрическая калибровка. Вид07 качественно поддерживает сплошную внутреннюю поверхность. Отдельный camera-fit07 по4углам:RMSE2.51px, деления двери6.45–9.84px против ручной цели3px. Эта проверка остаётся failed_target; модельные размеры, principalpoint и соответствия точек требуют следующей проверки. Не менять геометрию только ради снижения этих чисел.

Клумба1.32×.52×.32м — выбранный модельный prior; выступающий бортик даёт большие внешние bounds, они учитываются отдельно. Глубина стены/ширина экрана/протяжённость козырька и кирпичный модуль тоже priors. Листва — простая масса, не точная реконструкция растений. Родитель H4-005, все6подъездов, полная мировая привязка и Unity replacement не завершены. Текущая игровая сцена сохранена без изменений.

## Продуктовое исследование / аналитическая панель

[Blender Manual о камере и shift](https://docs.blender.org/manual/en/latest/render/cameras.html?highlight=lens+type) описывает сдвиг как изменение области кадрирования; источник использован для корректного диагностического crop06, не как доказательство его калибровки. Прямая загрузка исходного URL завершилась402; доступное индексированное содержание официального manual проверено поиском. Локальный результат проверен реальным render5.2.3.

| Перспектива Codex | Факт / решение |
|---|---|
| Product/source analyst | Правильные входы пользователю важнее закрытого отчёта; parent не закрывать |
| Architecturalartist | L-схема согласует сплошную внутреннюю сторону и видимую перфорацию; оставить гипотезой до проверки |
| QA | Source07 residual сохранён как непрошедшийtarget; геометрическийPASS не называть фото-приёмкой |
| Tools/engineering | Генераторы/камеры/параметры и24новыхpriors сохранены; SourceV8House8 не затронут |
| Privacy/licensing | Только локальные уже разрешённые фото, оригинальная геометрия/существующая карта; новых загрузок/покупок нет |

OmniRoute20128 не слушает, разрешённого inference-ответа нет. Antigravity/Higgsfield не вызываются. Независимые голоса или советы не выдумываются.

## Backlog и передача

H4-005A → needs_review; следующая работа: пересмотреть corner/division correspondences07 и независимые признаки06, затем отдельная привязка к фасаду; не размножать вход на6позиций. H4-005 остаётся needs_review. Artist→QA передал V4/receipts, QA→Product — реальные PNG и ограничения, Product→пользователь — сравнимый прототип. Это increment review, не закрытие Sprint3. Retro/финальныйforecast ещё не проводились, Sprint4 не разрешён.

Процессное наблюдение для будущей Retro: первым цветовым кадром проверять shader-цвета при переходе из Workbench в Cycles. Уже действующий RC-05 требует реального сравнения; новый ритуал не нужен. Перепроверены [Gitdiff](https://git-scm.com/docs/git-diff) для узкого stagedscope и [Хабр/Сравни](https://habr.com/ru/companies/sravni/articles/813851/) для различения проверенных результатов и предположений о производительности; ускорение процесса не измерено.

## Userfeedback16.11 — V5
User asked wider planter/rim and plain vertical slightly thicker rods. V5 widensbody1.32→1.60m and depth.52→.76m; rimouter1.64x.80m, all modelpriors. Old ornamental grille30parts replaced by8straightvertical20mm rods (4/window is chosen source-shapedcount, not explicituserconfirmation).65protectedmeshesunchanged; actual2rendersopened and freshBlenderreopenPASS. OriginalV4preserved. Samecamera06 projectedplanterwidth54.96→67.57px, not a new metriccalibration. Library340recordsPASS,10newpriors. MainUnityscene unchanged; parent/childneeds_review, noDoneSP. Evidence/Entry5UserCorrections20261116.

## Userfeedback16.11 — V6/V7

16.11 V6/V7 H4-005A: grille behind actual transmissive glazing, rear bolt mounts; user says side boxes only at entrance1. V7 removes4parts at entrance5 and preserves Entry1OnlyBoxesUnregistered.blend. Fresh reopenPASS and actual front/rear renders viewed. Bolt counts/measurements are priors. SourceV5/V6 preserved, no Unity/master change. H4-005Aneeds_review, WIP0; Sprint3active, camera/registration questions remain. Architect/artist discipline adopted in00_Admin/ARCHITECT_ARTIST_WORKFLOW.md. Hourly rule-recall heartbeat automation id=automation ACTIVE; read-only audit plus local log, not autonomous modeling.

QA:8straight rods behind2glass panes;8rear bolt heads;2door leaves manifold.81other meshes protected atV6; V7only4boxparts removed. User confirms layerorder/boltedattachment and entryexception, not metric sizes or bolt count. This is an increment addendum, no formal Sprint3closure/DoneSP. Next source-camera and world-anchor verification before Unity placement.

16.11 H4-005A camera-coherence audit: original07 source reopened visually; homography band endpoint deviations max2.49px (header0.19px, lowerleaf0.90px). Reuses observed division heights, NOT independent validation. Free-aspect camera reaches upper width multiplier1.3, cornerRMSE2.25px, holdouts5.84–9.36px: unsuccessful, not accepted camera or new dimensions. Existing6–10px residual must not automatically trigger geometry stretching. V7/mainworld/Unity unchanged; taskneeds_review, Sprint3active3SP, noDoneSP/fullReviewRetroForecast. Next inspect intrinsic/plane/control-point ambiguity with independent source landmarks.

16.11 H4-005A V8: source07 top grille rails manually picked254,379 and355,382px±4; shortened rods/upperrearhardware leave clear upperglass~.24m modelprior. Fresh file reopened/manifold/finite/behindglass/boxexceptionPASS; both renders viewed. V7preserved SHA0e0d303b..., protectedmeshes unchanged. Found oldcamera exact corner picks imply negativef_squared for centred squarepixelpinhole, and oldheight2.924 differs from generating2.95; camera gate superseded as invalid for geometry conclusions. Actualwindow plane coherence0.1–3.09px, NOTindependent calibration. H4005Aneeds_review WIP0, Sprint3active, humanpending; noUnity/masterchange orDoneSP. Next source06wholeentry comparison and ready increment Review; globalcamera remains explicit limitation.

16.11 whole-entry V9→V12: source06/07 reviewed; canopy gets separate grey cap/lip, oldslab preserved. USER corrects planter: includingcoping must NOTextend beyondscreen lateral edges; V10rebuild outerwidth1.1m modelprior, body1.06m, depth.76m unchangedprior. V11subtracts concealedwalloverlap, darkscreen-jointslot stillvisible/unresolved;4rayhits=screen. V12subtle lowerdoorwear fromsource07, linkedcolor/roughness on2leaves;125meshgeometries unchanged fromV11, actualoverview/detailviewed, freshreopenPASS. Oldplanterwideningclaim superseded byuser, notsilentlyaccepted. LatestHouse4EntryScreenCorrectedV12.blend SHA76a317a3...; noUnity/masterchange. H4005Aneeds_review WIP0 Sprint3active, noDoneSP/fullReviewRetroForecast. Next resolve lower screen/planter visualjoint and lowerpaint/context; noextraaginguntilcurrentfragmentverified.
