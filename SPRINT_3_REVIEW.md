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
