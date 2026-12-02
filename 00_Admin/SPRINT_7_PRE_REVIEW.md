# Материалы к обзору Sprint 7

Активная карточка YARD-010A, needs_review, WIP 1. Первый общий проход по двору. Оценки сходства и решения обзора открыты.

## Демонстрация

1. Открыть [сцену Blender](../ArtSource/Blender/Studies/Sprint7WholeYardGazeboJoin.blend) и [общий вид](../Evidence/Sprint7CourtyardYard010A/whole-yard-gazebo-join-review.png). Проследить от дома №4 проезд, гаражные ряды, 4с2 и площадки, затем связь собачьей площадки с домом №6.
2. Сравнить [въезд с уровня пешехода](../Evidence/Sprint7CourtyardYard010A/whole-yard-gazebo-join-review-pedestrian.png) с [GP-10](../References/GooglePanoramas20261113/GP-10.png) и [P001](../References/PanoramaAudit20261110/P001-dog-area-and-gable-2025.png). Сверить стык неподвижной ограды со стеной, будку за оградой, калитку и расширенный тротуар. Камера примерочная.
3. Проверить, читаются ли раздельно путь от калитки площадки до беседки и дорожка от мостика до сплошной ограды. Сравнить с [уточнением по кадру 0:00](../Evidence/Sprint7CourtyardYard010A/dogpark-entry-frame000-review.md).

## Аналитическая панель

| Проверка | Состояние | Что требуется выяснить |
|---|---|---|
| Покрытие общего плана | Общий кадр просмотрен | Достаточно ли читаются входы, связи и границы зон |
| Въезд | Ворота, калитка, ограда, будка и тротуар представлены | Отступ, угол и габариты будки, сторона отката, проход за калиткой |
| Треугольники | 14 957 из 15 000 по [отчёту](../Evidence/Sprint7CourtyardYard010A/gazebo-join-yard-budget.json) | Проверка после переноса и нагрузка в Unity открыты |
| Листва | [Крупный план](../Evidence/Sprint7CourtyardYard010A/palisadnik-entry-budget-close.png) проверен | Соцветия слабо читаются, принять степень упрощения для первого прохода |
| Unity | Визуальная приёмка двора ожидается | Затем проверить экспорт, материалы, коллизии и навигацию |

В ходе обзора записать замечания пользователя, решения по границам и порядку уточнений в BACKLOG.md. Статус карточки сверить с фактическим результатом после встречи.

## Крупный план маршрутов

На [кадре из EntryBudgetFit](../Evidence/Sprint7CourtyardYard010A/dogpark-budget-routes.png) видны два раздельных подхода. Путь от калитки до беседки проходит внутри площадки. Путь от мостика заканчивается поперечным мощением перед оградой. Серая полоса поперёк газона пересекает путь к беседке и требует идентификации по мешу и фото перед изменением.

[Крупный план после скрытия прежней дорожки](../Evidence/Sprint7CourtyardYard010A/dogpark-budget-routes-clean.png). Использовать для сверки маршрутов.

Текущая проверочная сцена Sprint7WholeYardGazeboJoin.blend. После повторного открытия старая дорожка скрыта, действующий подход видим. 14 957 из 15 000 треугольников, четыре прямые текстуры доступны. См. gazebo-join-yard-budget.json. Общий кадр, пешеходный вид и крупный план маршрутов сняты из этой сцены.

Проверка дорожки к беседке в RoutesReview. По проекции центр калитки в 0,015 м от покрытия. У центра порога беседки зазор 0,24 м, при этом сбоку покрытие заходит под основание примерно на 0,036 м². Подвести край дорожки к порогу по оси входа. См. dogpark-route-endpoints.json.

Актуальная правка стыка у беседки в [GazeboJoin](../ArtSource/Blender/Studies/Sprint7WholeYardGazeboJoin.blend). [Рендер сверху](../Evidence/Sprint7CourtyardYard010A/dogpark-gazebo-join.png) и [отчёт бюджета](../Evidence/Sprint7CourtyardYard010A/gazebo-join-yard-budget.json). 14 957 из 15 000 треугольников. Общий кадр и кадр въезда выше сняты из той же GazeboJoin.

## Визуальная обратная связь

Актуальный комплект GazeboJoin представлен в чате. По итогам `grill-me` (02.12.2026) выполнен согласованный проход уточнений в Blender: [Sprint7WholeYardRefined.blend](../ArtSource/Blender/Studies/Sprint7WholeYardRefined.blend) (`SHA-256: 004b7d87bb82e6755d20e733503aa4276977f6bd3fa145c607eadb48a722d9af`, скрипт [refine_sprint7_yard010a_blender.py](../Tools/refine_sprint7_yard010a_blender.py)):
- **Въезд (`YARD-010A-R15`):** добавлена нижняя направляющая рельса и упор отката ворот влево (к собачьей площадке); будка охраны детализирована окнами на проезд и въезд (с рамами, стёклами и подоконниками), дверью со стороны двора, козырьком крыши и цоколем (`1 500` треуг.).
- **Листва палисадника (`image4.jpg`):** угловатые децимированные кусты (`393` треуг.) заменены на 14 скрещённых альфа-карточек хост и кремовых соцветий (`84` треуг., текстура `Assets/Game/Art/Reconstruction/CourtyardMaps/Palisadnik_FoliageCluster_RGBA.png`, материал `YARD010A :: Palisadnik Foliage Alpha` с `Alpha` для Unity `courtyard_alpha_clip`).
- **Беседка (`YARD-010A-Q04`):** на входе добавлена полуступенька (`z = -0.032`) и пороговая планка, перекрывающие перепад `16.5 см` между дорожкой и полом беседки (`164` треуг.).
- **Бюджет и проверка (`refined-yard-budget.json`):** **`14 816 / 15 000`** треугольников (`PASS`, экономия `-141` треуг. относительно `TransferGateRoots`), `uv0_missing: []`, переоткрытие в чистом Blender `--factory-startup` — `exit 0`. Свежие рендеры: `refined-entry-pedestrian.png`, `refined-booth-closeup.png`, `refined-palisadnik-foliage.png`, `refined-gazebo-step.png`.
- **Разделение статусов:** `technical_verification: PASS (Blender + Unity 6 URP)`, `blender_human_acceptance: approved (02.12.2026)`, `unity_human_acceptance: pending`.
- **Перенос в Unity (`02.12.2026`):** после визуального одобрения Blender-рендеров (`«да все ок пока что»`) и прямого запроса пользователя перенести также отложенные этюды Codex (3-й гаражный ряд, вход `4с2`, баскетбольный щит `PH-008`), `Sprint7WholeYardRefined.blend` промотирован в `DorogomilovoUnified.blend` (с бэкапом), выполнен экспорт `export_unified_v41_to_unity.py` (`444` меша, `154` материала, fallback `Concrete` на 15 мешей без слота, сохранены корни ворот и калитки) и собрана игра `Builds/DistrictUnifiedV41/Berezhki.exe` (`UNITY_EXIT_CODE=0`, `errors=0`, `441` меш, `1 282 051` треуг., `56` коллайдеров, `53` `LODGroup`, `208.9 MB`). Свежие QA-кадры Unity (`unity-yard010a-{entry-pedestrian,booth,foliage,gazebo-step,mural}.png`) проверены визуально.
