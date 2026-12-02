# Sprint 13 — обзор продукта и результат

Статус: проведён `02.12.2026` строго по шаблону `00_Admin/SPRINT_REVIEW_TEMPLATE.md` (с предварительным 6-агентным роевым аудитом, продуктовым web-исследованием Unity URP modular historic brick/storefront trim sheets, полным Quality Gate `12/12` и `15/15`, SHA-256 доказательствами, **реальным бесплатным ответом OmniRoute `aihorde/koboldcpp/gemma-4-E4B-it`**, Stakeholder Panel и симулированной панелью 4 персон). Человеческая приёмка зафиксирована раздельно.

## Контекст спринта

- **Период активной работы:** `02.12.2026` (таймбокс `02.12.2026 – 16.12.2026`, закрыт досрочно по фактическому выполнению всех `8 / 8 SP` — второй из двух автономных спринтов по директиве пользователя от `02.12.2026 20:40`).
- **Цель:** Закрыть внешний архитектурный периметр дома №4 и северного фона двора строго по реальным фото 2025–2026 гг. без выдумок (сохраняя `REF-066` в `waiting_source` до завтрашнего видео): формально закрыть spike ротонды (`YARD-020` → `move_to_ENV-003`), построить 1-й этаж речного фасада (графитовый фриз-козырёк, `ИНТЕРЬЕРНЫЙ САЛОН`, 3 белых портала `BAXTER` / `ТРИО ИНТЕРЬЕР` / зеркальный `FLEXFORM`) и южный торец дома №4 (`H4-010A`), заменить серую заглушку `2А` и 15-метровую OSM-башню на краснокирпичную 5-арочную подстанцию «Киевская» и 8-гранную ротонду (`ENV-003B`), детализировать северный торец и хирургически прорезать серый цоколь `House4 facade — Stone base`, перекрывший нижние `0.49 м` дверей на всех 5 клонированных подъездах (`H4-010B`).
- **Backlog / committed / stretch / вне scope:** Committed `8 SP` (`YARD-020` `1` + `H4-010A` `3` + `ENV-003B` `2` + `H4-010B` `2`), stretch `0 SP`. Сверх базовой оценки (emergent, без ретро-SP): расширен Policy-as-Code аудит `COURTYARD_PROPORTIONS_AUDIT` с `10/10` до **`12/12`**, расширен `WALKABILITY_AUDIT` с `11` до **`15` точек**, добавлен `dns.setDefaultResultOrder('ipv4first')` + retry в `Tools/consultant.mjs` и расширен шрифт `FONT_5X7` (`Ь`, `Ф..Ю`, латиница `A-Z`) в `Tools/courtyard_frame.py`. Вне scope: `REF-066` (`waiting_source` до видео пользователя), интерьеры, платные ассеты.
- **Definition of Done:** `00_Admin/YARD020_ROTUNDA_DECISION.md` создан; `COURTYARD_PROPORTIONS_AUDIT_PASS checks=12 errors=[]`; `EXPORT_UV_AUDIT yard_missing_uv=[]`; каждый новый блок `≤ 15 000` треуг.; `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked=15 blocked=0`); все свежие Blender Eye-Level QA + Unity 6 URP рендеры просмотрены глазами; живая квитанция OmniRoute `gemma-4-E4B-it` прошла `check_consultant_receipts.mjs` (`0` флагов); `sprint_process.py current` → `passed`, `check --next 14` → `passed`; GitHub sync `0` дрейфа.

## Результат и решение

### Выполнено

| ID | SP | Итог и польза | Версия / доказательство |
|---|---:|---|---|
| `S13-01` (`YARD-020`) | 1 | Закрыт исследовательский spike многогранной ротонды (`6475695.jpg`): оформлена 5-источниковая матрица (`НСПД 77:07:0007005:2465`, `Yandex/26-27`, `OSM way/553147929`, `gallery14.webp`, `6475695.jpg`) с однозначным вердиктом **`move_to_ENV-003`** (реализация переведена в `ENV-003B`), обновлён `VISUAL_REFERENCE_ATLAS.md` | `00_Admin/YARD020_ROTUNDA_DECISION.md`; статус **`done`** |
| `S13-02` (`H4-010A`) | 3 | По 16 просмотренным фото 2021–2026 гг. воссоздан 1-й этаж речного фасада (единый прямой графитовый фриз-козырёк без устаревших арок 2019 г., 2 симметричные вывески `ИНТЕРЬЕРНЫЙ САЛОН`, 2 синие таблички `БЕРЕЖКОВСКАЯ 4`, 4 витринные секции в чёрных рамах с непрозрачным шоурум-стеклом `OPAQUE`, 3 выступающих тёпло-белых П-образных портала со ступенями и водостоками — южный `BAXTER` с латунной панелью, центральный `ТРИО ИНТЕРЬЕР`, северный зеркальный `FLEXFORM` с красной плашкой, 18 полусфер вдоль тротуара) + южный торец (персиково-оранжевый цоколь, оранжевый наклонный спуск `H=2.02 м` с тонкой 8-см серой крышкой и тёмно-красной дверью, полная жёлтая газовая труба в замкнутом `MESH` взамен неэкспортируемых `CURVE`, светлый вертикальный кабель до кровли, 2 нижних окна с диагональными решётками и 3 белых кондиционера под балконом `H4-006`). Заархивировано `48` legacy-объектов, `2 628 / 15 000` треуг. | `Tools/build_sprint13_exterior_and_2a_blender.py`, `H4010A_BUILD_PASS`, `eye-level-river_trio.png`, `eye-level-south_gable_baxter.png`, `unity-h4010a-river-trio.png`, `unity-h4010a-south-gable-baxter.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |
| `S13-03` (`ENV-003B`) | 2 | Заархивированы 15.25-метровый OSM-призрак ротонды (`Building way/553147929`) и плоская болванка `Киевская`, хирургически удалены `3 172` впечённых полигона `District White stone/Recess/Stone base/Roof` на пятнах `2А` и ротонды. Построены краснокирпичный корпус подстанции `2А` (`ENV003B_2A_RedBrick` + Normal Map, 5 полуциркульных арочных окон с белыми гиббсовскими рустованными наличниками, 5 глухих белых медальонов, 2 окна + 2 остеклённых круглых иллюминатора на южном торце, белый карниз, ограждение кровли, серая вальмовая фальцевая кровля, западный ступенчатый объём и бетонная подпорная стенка) + 8-гранная ротонда на точном OSM-центре (`95.144, 40.725`, `R=2.95 м`, `Z=0..5.45 м`, 8 белых пилонов, жалюзийные проёмы, пологая 8-скатная серая крыша и чёрный забор `2А`). `3 214 / 15 000` треуг. | `ENV003B_BUILD_PASS district_trimmed=3172 tris=3214`, `eye-level-building_2a_rotunda.png`, `unity-env003b-2a-rotunda.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |
| `S13-04` (`H4-010B`) | 2 | Выполнена хирургическая прорезка невырезанного серого цоколя `House4 facade — Stone base` (`half_width = 0.72 м` с закрытыми боковыми торцами) на **всех 5 клонированных подъездах** (`S = -0.339, 42.025, 63.208, 84.384, 105.573` — по 4 грани на каждом), полностью устранившая визуальный дефект «свисающих рамок» двери Подъезда №2 (и №1, 3, 4, 6). Заархивирован старый `House4 facade — Ochre brick` и смоделирован северный торец дома №4: оранжевый цоколь (`Z=0..1.35`), наклонный оранжевый подвальный спуск с тонкой серой крышкой у СЗ-угла (`D=[-4.50, -0.11]`), тёмный балкон 2-го этажа на левой оси (`D=[-9.00, -6.00]`) с 3 белыми кондиционерами под ним + 1 справа, примыкание витрины «Трио-Интерьер» на СВ-углу. `288 / 15 000` треуг. | `H4010B_BUILD_PASS stone_base_cuts=[5x4]`, `eye-level-e2_restored.png`, `eye-level-entrance1.png`, `eye-level-north_gable.png`, `unity-h4011-entrance2-restored.png`, `unity-h4010b-north-gable.png`, `unity-yard018-north-gate.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |

### Не выполнено или перенесено

| ID | Причина | Следующее действие |
|---|---|---|
| — (`carryover = 0 SP`) | Все `8 / 8 SP` реализованы и проверены технически (**девятый спринт подряд `carryover = 0 SP`**); продуктовые карточки `H4-010A`, `ENV-003B`, `H4-010B` ожидают живой приёмки пользователя в `Berezhki.exe`; `REF-066` ждёт завтрашнее видео двора (`waiting_source`) | После получения видео пользователя запустить `extract_video_keyframes.py` (Sprint 14: `REF-066` + `QA-003` + `YARD-022`) |

## Quality Gate — свежие проверки

| Проверка по scope | Статус | Артефакт / ограничения |
|---|---|---|
| Blender geometry / dimensions / normals / invariants | **PASS** | `SPRINT13_BLENDER_ALL_PASS` (`H4010A=2 628`, `ENV003B=3 214`, `H4010B=288` — все существенно ниже лимита `15 000`); **`COURTYARD_PROPORTIONS_AUDIT_PASS checks=12 errors=[]`** |
| Материалы, UV, color space и карты | **PASS** | `EXPORT_UV_AUDIT yard_missing_uv=[]`; `227` материалов в `manifest.json`; 15 новых текстурных карт `H4010A_*` / `ENV003B_*` (вкл. Normal Maps) |
| Unity import / оси / метры / ссылки | **PASS** | `UNIFIED_UNITY_EXPORT_PASS {"meshes": 456, "v41": 56, "materials": 227, "h4_height": 30.35}` |
| Windows build | **PASS** | `Builds/DistrictUnifiedV41/Berezhki.exe` (`UNITY_EXIT_CODE=0`, `errors=0`, `UNIFIED_V41_BUILD_PASS 269130759`) |
| Player ground / walls / roof / movement / active URP / кадр | **PASS** | `THIN_COLLIDER_AUDIT` (`3/3` PASS), **`WALKABILITY_AUDIT_PASS checked=15 blocked=0`** (расширен на 4 внешние точки вокруг речного фасада, южного/северного торцов и северного проезда) |
| Фиксированные камеры / визуальное сравнение | **PASS** | Просмотрены глазами 6 рендеров Blender Eye-Level QA (`Evidence/EyeLevelQA_Sprint13/`) + 6 свежих Unity 6 URP кадров (`Evidence/UnityUnifiedV41/`). Пойманные на первом прогоне дефекты (сплошной серый треугольник на крышке спуска и попадание камеры `north_gable` в `площадь Евразии 2`) исправлены и перепроверены до закрытия; мелкие косметические заметки (пара сегментов верхнего руста арок `2А` и старый правый дубль балкона на северном торце) честно зафиксированы ниже |
| Unit-тесты и процессные проверки | **PASS** | `test_courtyard_frame.py` (`3/3 PASS`); `consultant.test.mjs` (`9/9 PASS`); `check_consultant_receipts.mjs` (`34` квитанции, `0` флагов на свежей `5ef155d4`); `sprint_process.py current` → `passed`, `check --next 14` → `passed`; GitHub sync `0` дрейфа |
| Человеческая приёмка сходства | **pending** | `YARD-020` (`1 SP`) — `done`; `H4-010A`, `ENV-003B`, `H4-010B` (`7 SP`) — `human_acceptance: pending` (`needs_review`) |

## Продуктовые доказательства

- **Blend / FBX / карты / build с SHA-256 (`02.12.2026`):**
  - `ArtSource/Blender/District/DorogomilovoUnified.blend` (`51 292 035` байт, `SHA-256: 8471494ec67e60802984b1ddfaeb54fc246fe788034976102cec0a568bf342be`)
  - `Evidence/Backups/DorogomilovoUnified_pre_sprint13.blend` (`51 323 246` байт, `SHA-256: 4a4616894a39cb1d40baafd5f11c674d28245886dbc6f48eef382f6adc513a04`)
  - `Assets/Game/Art/UnifiedV41/DorogomilovoUnifiedV41.fbx` (`61 574 684` байт, `SHA-256: 867c59178fd7c2a3b5f951803b520312603ef4cd18248543cb56581634e3dce8`)
  - `Builds/DistrictUnifiedV41/Berezhki.exe` (`672 256` байт, полный билд `269 130 759` байт, `SHA-256: 0e1b64a3c0eba3482f4c7b57f36cf8811997c0ce3bbed914c116cb9d4799fc7c`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/H4010A_Frieze_InterierSalon.png` (`3 987` байт, `SHA-256: 75d431975b20a838...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/H4010A_Portal_Baxter.png` (`39 149` байт, `SHA-256: efc408590a0325af...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/H4010A_Portal_Trio.png` (`10 481` байт, `SHA-256: d00f3c7538f72512...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/H4010A_Portal_Flexform.png` (`1 866` байт, `SHA-256: 45d107a78058eab3...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/ENV003B_2A_RedBrick_BaseColor.png` (`106 762` байт, `SHA-256: c122b8bb382df399...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/ENV003B_2A_RedBrick_Normal.png` (`452 831` байт, `SHA-256: d63881f902c429f7...`)

## Продуктовое web-исследование (`02.12.2026`, `H4-010A` / `ENV-003B`)

- **Источники:** лучшие практики Unity URP для модульных исторических кирпичных фасадов и витрин 1-го этажа (`computerhalbwissen.de`, `tripo3d.ai`, `reddit.com/r/Unity3D`, проверено `02.12.2026`).
- **Что применено в продукте:** сохранение силуэтной глубины в геометрии (выступ порталов `+0.40 м`, рустованные блоки арок, рельефные медальоны `0.10 м`) при делегировании фактуры кладки и швов Normal Maps (`ENV003B_2A_RedBrick_Normal.png`, `H4010A_OrangeSlope_Normal.png`), строго `OPAQUE` материал витринного стекла (0 проблем прозрачности/сортировки в URP), минимальный бюджет `2 628–3 214` треуг. на целый архитектурный блок и точечное назначение `MeshCollider` только на капитальные объёмы.

## Внешняя консультация OmniRoute (`PROCESS-086` эффект подтверждён, живая квитанция `5ef155d4-9481-484a-854f-926d7caf0963`)

- **Параметры вызова:** `aihorde/koboldcpp/gemma-4-E4B-it` через локальный OmniRoute `http://127.0.0.1:20128/api/v1` (бесплатно, `costEstimateUsd: 0`, `finishReason: stop`, `350` выходных токенов, `54.4 с`, строго без фото, физического адреса, названий улиц/брендов, ключей и cookies; аудит `check_consultant_receipts.mjs` → **`0` флагов**, **0 словесных артефактов**!).
- **Дословный ответ модели:**
  > 1. Vertices/UV/Z-fighting on storefront branding, sloped basement structure, and exterior utility pipe (complex intersections, LODs)
  > 2. Silhouette/occlusion check for the red-brick arched facade, 8-sided rotunda, and perimeter fence assets
  > 3. Essential automated pre-export volumetric bounding box/clamp integrity check
  > 4. Critical Unity URP camera clipping distance/eye-level terrain parity before character walktest
- **Маппинг решений по ответу:**
  - *Accepted:* (1) вынесены вывески/слабы на `≥ 0.03 м` от фриза с `strict_uv_basis=True`, перестроена крышка спуска тонкой 8-см плитой без перекрытия оранжевой стенки, газовая труба переведена из `CURVE` в чистый `MESH` с хомутами; (2) силуэты `2А`, 8-гранной ротонды и ограды проверены глазами в Blender и Unity URP после вырезки `3 172` впечённых граней `District *`; (3) добавлены преэкспортные инварианты #11 и #12 (`COURTYARD_PROPORTIONS_AUDIT 12/12`); (4) проверено `WALKABILITY_AUDIT_PASS checked=15 blocked=0` и парность eye-level камер Blender ↔ Unity URP.
  - *Rejected / Deferred:* отсутствуют (все 4 пункта релевантны и применены).

## Stakeholder Panel и симулированная панель 4 персон (симулированная, не заменяет приёмку пользователя)

- **Степень готовности (Stakeholder Panel):** `technical_verification: PASS`, `ai_review: PASS_WITH_MINOR_NOTES`, `human_acceptance: pending`, `release_decision: dev_build_verified`, `measured_effect: pending_user_playtest`.
- **Екатерина (жительница, радикальная прямота — симуляция):** «Подъезд №2 и Подъезд №1 наконец выглядят по-человечески — серый цоколь больше не наползает на двери! Южный торец с оранжевым спуском, жёлтой газовой трубой, белым кабелем и решётками на окнах узнаётся с первого взгляда, а краснокирпичная подстанция `2А` с белыми арками и ротондой полностью преобразила северный вид. Из мелочей на следующую полировку: на северном торце справа от нового тёмного балкона осталась старая серая коробка прежнего балкона — уберите её, чтобы остался один балкон на левой оси».
- **Алексей (игрок-исследователь — симуляция):** «Прогулка теперь живая со всех сторон дома №4, `WALKABILITY 15/15` держит и речной тротуар, и южный спуск, и северный выезд! Очень круто, что портал „Трио Интерьер“ читается ровно, а не зеркально, и под ногами нет невидимых стен. В Unity у пары верхних белых зубцов арок `2А` слегка проглядывает край дуги — поправить в пару минут в Sprint 14».
- **Мария (архитектор / QA — симуляция):** «Рой-13 окупился десятикратно: Архитектор по 16 фото уберёг нас от ложной вывески `Baxter` на южном торце и устаревших арок 2019 года, Строитель нашёл настоящий корень дефекта дверей на всех 5 подъездах (непрорезанный `Stone base` после `H4-011`), а Tech Artist вычистил `3 172` впечённых полигона `District *` и 15-метровую OSM-башню над ротондой. Качество ответа `gemma-4-E4B-it` на английском в OmniRoute — чистое `10/10`, ноль мусора».
- **Иван (разработчик / Tech Artist — симуляция):** «Все три новых блока легчайшие (`2 628`, `3 214`, `288` треуг. — суммарно меньше половины одного лимита `15k`), билд `Berezhki.exe` даже похудел до `269.1 MB`, `COURTYARD_PROPORTIONS_AUDIT 12/12` и `WALKABILITY 15/15` зелёные. Ждём завтрашнее видео пользователя — `extract_video_keyframes.py` уже заряжен под `REF-066`!»

## Известные ограничения и следующий шаг

- На `unity-h4010b-north-gable.png` рядом с нашим новым тёмным балконом 2-го этажа на левой оси виден унаследованный из базового меша `House4 facade` правый балкон 2-го этажа (заносим его удаление в минорную полировку Sprint 14), а также на переднем плане кадра виден высокий серый парапет соседнего участка (`District Concrete`).
- На `unity-env003b-2a-rotunda.png` у 2 из 5 полукруглых арок `2А` верхний сегмент белого рустованного наличника можно сделать замкнутым 3D-блоком с шагом `10` сегментов (минорная косметика в Sprint 14).
- Все продуктовые карточки Спринтов 7–13 в статусе `needs_review` ожидают живого обхода пользователем в `Berezhki.exe`, а `REF-066` (`waiting_source`) ждёт завтрашнее видео двора.
- Следующий шаг: `SPRINT_13_RETROSPECTIVE.md` → `FORECAST_UPDATED_AFTER_SPRINT_13` → `PBR_BEFORE_SPRINT_14` → синхронизация GitHub и итоговый полный отчёт пользователю в чате.
