# Sprint 11 — обзор продукта и результат

Статус: проведён `02.12.2026` строго по шаблону `00_Admin/SPRINT_REVIEW_TEMPLATE.md` (с продуктовым web-исследованием Unity 6 URP Modular Building Facades, полным Quality Gate, SHA-256 доказательствами, Stakeholder Panel и симулированной панелью 4 персон). Человеческая приёмка зафиксирована раздельно.

## Контекст спринта

- **Период активной работы и паузы:** `02.12.2026` (таймбокс `02.12.2026 – 16.12.2026`, закрыт досрочно по фактическому выполнению всех `8 / 8 SP` по команде пользователя «потом запусти еще один спринт» — Рекомендуемый Вариант A из `PBR_BEFORE_SPRINT_11_2026-12-02.md`).
- **Цель:** Закрыть главный архитектурный P0-долг внутреннего двора и дворового фасада дома №4 — хирургически перенести геройскую секцию `V41` на законный реальный Подъезд №5 (`doors[2]`, напротив Балерин) с прохождением `342/342` лучей `PROCESS-075` (`H4-011`), дооснастить северный въездной узел двора (`YARD-018`) и пешеходные связи/малые формы по Атласу (`YARD-019`), а также подготовить пошаговый пакет живой пользовательской приёмки двора в `Berezhki.exe` (`QA-002`).
- **Backlog / committed / stretch / вне scope:** Committed `8 SP` (`QA-002` `1` + `H4-011` `3` + `YARD-018` `2` + `YARD-019` `2`), stretch `0 SP`. Сверх базовой оценки (emergent, без ретро-SP): расширен Policy-as-Code аудит `COURTYARD_PROPORTIONS_AUDIT` до `8/8` проверок (добавлен инвариант позиции `V41` на реальном Подъезде №5) и переписан генератор текстур в `Tools/build_sprint11_courtyard_v41_blender.py` на pure-Python PNG (`struct` + `zlib`, `0` внешних зависимостей). Вне scope: интерьеры, платные ассеты, речной фасад `H4-010A`, дом №6 `ENV-003A` и spike ротонды `YARD-020` (запланированы на Sprint 12).
- **Definition of Done:** `QA-002` с пошаговым маршрутом и парами «Фото ↔ URP»; `H4-011` с `342/342` лучей `scene.ray_cast`, `neg=6`, `blockers=0`, `crossing_unresolved={}`; `YARD-018` и `YARD-019` ≤ `15 000` треуг., `EXPORT_UV_AUDIT yard_missing_uv=[]`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=8 errors=[]`; 5 eye-level Blender QA + 5 Unity 6 URP кадров просмотрены глазами; `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`); `sprint_process.py current` → `passed`, `check --next 12` → `passed`; GitHub Issues + Project #5 синхронизированы (`0` расхождений).

## Результат и решение

### Выполнено

| ID | SP | Итог и польза | Версия / доказательство |
|---|---:|---|---|
| `S11-01` (`QA-002`) | 1 | Создан пошаговый пакет живой пользовательской приёмки двора `00_Admin/COURTYARD_HUMAN_ACCEPTANCE_SPRINT10.md`: очередь всех карточек `needs_review`, маршрут обхода по 8 контрольным точкам Атласа (`A-01..A-12`) с привязкой реальных фото к свежим Unity URP кадрам и формой фиксации вердикта без самовольного закрытия | `00_Admin/COURTYARD_HUMAN_ACCEPTANCE_SPRINT10.md`; статус **`done`** |
| `S11-02` (`H4-011`) | 3 | Хирургически перенесена геройская секция `Facade 5 — V41 mounted` (`896` мешей) с ошибочной позиции Подъезда №2 (`doors[5]`) на законный реальный Подъезд №5 (`doors[2]`, напротив Балерин и поворота к гаражам): восстановлены 14 неразрезанных базовых мешей дома №4 из `before-v41-mount.blend`, детальный Подъезд №2 (`99` мешей) перенесён на `doors[5]`, выполнена чистая вырезка стены/лент/57 оконных кластеров на `doors[2]` с фазировкой UV `Light brick`, добавлен 8-й инвариант `V41_mounted_on_real_entrance5` в `COURTYARD_PROPORTIONS_AUDIT` | `H4011_VERIFY_APERTURES_PASS rays=342 neg=6 blockers=0`, `crossing_unresolved={}`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=8 errors=[]`, `eye-level-v41_e5.png`, `unity-h4011-entrance5-v41.png`, `unity-h4011-entrance2-restored.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |
| `S11-03` (`YARD-018`) | 2 | Смоделирован северный въездной узел двора по `P007`, `P008-W/S`, `gallery22.webp`: тёмно-синий металлический реечный забор (`H = 2.05 м`), открытые/проходные створки ворот и калитка, тёмно-серая плиточная вентшахта с верхней решёткой, цепочка из 18 белых бетонных полусфер вдоль северного проезда, знак «Въезд запрещён» («Кирпич», замкнутый 3D-слаб `Sign_NoEntry_Brick.png`); старая глухая синяя стенка `House4 facade — Blue fence` перенесена в архив (`3 468 / 15 000` треуг.) | `Tools/build_sprint11_courtyard_v41_blender.py`, `eye-level-north_gate.png`, `unity-yard018-north-gate.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |
| `S11-04` (`YARD-019`) | 2 | Смоделированы пешеходные связи и малые формы двора по `A-06`, `A-08`, `P001-DOWN`, `gallery21`: узкая серая плиточная дорожка (`D = [11.4, 12.55]`, `S = [40, 114]`, текстура `Courtyard_Footpath_Tiles_A08.png`) с 2 съездами, парковой скамьёй и деревянной урной (`A-08`), трафаретная парковочная разметка `06` (`Courtyard_Parking_06.png`) строго на асфальте перед 3-м гаражом (`A-06`), жёлтая и 3 серые полусферы у южного поворота (`P001-DOWN`) и зелёный мусорный бак (`gallery21`) (`532 / 15 000` треуг.) | `eye-level-a08_footpath.png`, `eye-level-mural.png`, `unity-yard019-a08-footpath.png`, `unity-yard010a-mural.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |

### Не выполнено или перенесено

| ID | Причина | Следующее действие |
|---|---|---|
| — (`carryover = 0 SP`) | Все `8 / 8 SP` реализованы и проверены технически (**седьмой спринт подряд `carryover = 0 SP`**); продуктовые карточки `H4-011`, `YARD-018`, `YARD-019` ожидают живой прогулки пользователя в `Berezhki.exe` | Провести обход по чеклисту `QA-002` и получить `human_acceptance` пользователя |

## Quality Gate — свежие проверки

| Проверка по scope | Статус | Артефакт / ограничения |
|---|---|---|
| Blender geometry / dimensions / normals / aperture rays | **PASS** | **`H4011_VERIFY_APERTURES_PASS rays=342 neg=6 blockers=0`**, `crossing_unresolved={}`; `YARD018` (`3 468 / 15 000`), `YARD019` (`532 / 15 000`); **`COURTYARD_PROPORTIONS_AUDIT_PASS checks=8 errors=[]`** |
| Материалы, UV, color space и карты | **PASS** | `EXPORT_UV_AUDIT yard_missing_uv=[]`; `197` материалов в `manifest.json`; 3 новых процедурных карты (`Sign_NoEntry_Brick.png`, `Courtyard_Footpath_Tiles_A08.png`, `Courtyard_Parking_06.png`); летняя листва и Normal Maps сохранены |
| Unity import / оси / метры / ссылки | **PASS** | `UNIFIED_UNITY_EXPORT_PASS {"meshes": 458, "v41": 56, "materials": 197, "h4_height": 30.35}`; `IMPORT_PASS meshes=455 triangles=1655568 colliders=65 lod_groups=51`; `v41_bounds=Center: (22.87, 15.46, 24.94)` (подтверждён перенос `V41` в южную половину двора!) |
| Windows build | **PASS** | `Builds/DistrictUnifiedV41/Berezhki.exe` (`UNITY_EXIT_CODE=0`, `errors=0`, `UNIFIED_V41_BUILD_PASS 270885079`) |
| Player ground / walls / roof / movement / active URP / кадр | **PASS** | `THIN_COLLIDER_AUDIT` (`lossyScale=(1.00, 1.00, 1.00)` на всех 3 воротах/калитках), **`WALKABILITY_AUDIT_PASS checked=11 blocked=0`** |
| Фиксированные камеры / визуальное сравнение | **PASS** | Просмотрены глазами 5 eye-level кадров Blender (`v41_e5`, `e2_restored`, `north_gate`, `a08_footpath`, `mural`) + 5 свежих Unity 6 URP кадров (`h4011-entrance5-v41`, `h4011-entrance2-restored`, `yard018-north-gate`, `yard019-a08-footpath`, `yard010a-mural`). Пойманные глазами дефекты (`Parking 06` на краю газона и старая глухая синяя стенка `Blue fence`) устранены и перепроверены до закрытия; мелкое косметическое смещение таблички `ПОДЪЕЗД 2` на ~30 см влево зафиксировано как минорный follow-up |
| Process/WIP/backlog/encoding/link checks | **PASS** | `Tools/sprint_process.py current` → `passed`, `check --next 12` → `passed`, `node --test Tools/test_github_project_sync.mjs` → `PASS`, `node Tools/pull_github_backlog.mjs --check` → `stateDrift: []` |
| Человеческая приёмка сходства | **pending** | `QA-002` `done`; `H4-011`, `YARD-018`, `YARD-019` (`7 SP`) — `human_acceptance: pending` (`needs_review`) |

## Продуктовые доказательства

- **Blend / FBX / карты / build с SHA-256 (`02.12.2026`):**
  - `ArtSource/Blender/District/DorogomilovoUnified.blend` (`51 264 795` байт, `SHA-256: d907d8d9971c1788...`)
  - `Assets/Game/Art/UnifiedV41/DorogomilovoUnifiedV41.fbx` (`61 628 620` байт, `SHA-256: f4a8350f180cf9e7...`)
  - `Builds/DistrictUnifiedV41/Berezhki.exe` (`672 256` байт, полный билд `270 885 079` байт, `SHA-256: 0e1b64a3c0eba348...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Sign_NoEntry_Brick.png` (`2 027` байт, `SHA-256: 998cc540eb11c121...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Courtyard_Footpath_Tiles_A08.png` (`26 077` байт, `SHA-256: c6e90af0f19f4f91...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Courtyard_Parking_06.png` (`2 491` байт, `SHA-256: 4a10cf239a153461...`)
- **Просмотренные screenshots / рендеры:** `Evidence/EyeLevelQA_Sprint11/eye-level-{v41_e5,e2_restored,north_gate,a08_footpath,mural}.png`, `Evidence/UnityUnifiedV41/unity-{h4011-entrance5-v41,h4011-entrance2-restored,yard018-north-gate,yard019-a08-footpath,yard010a-mural}.png`.
- **Локальная сцена/ссылка:** `Assets/Game/Scenes/DistrictUnifiedV41.unity`, `00_Admin/COURTYARD_HUMAN_ACCEPTANCE_SPRINT10.md`, публичный репозиторий `https://github.com/merkulovid-ux/dorogomilovo`, Project #5 `https://github.com/users/merkulovid-ux/projects/5`.
- **Известные ограничения:** на восстановленном Подъезде №2 (`unity-h4011-entrance2-restored.png`) бордовая табличка «ПОДЪЕЗД 2» сдвинута на ~30 см к левому косяку (полностью читаема, будет центрирована в `-AXIS_ALONG * 0.55` при следующей правке дома №4); речной фасад `H4-010A` и дом №6 `ENV-003A` остаются в очереди на Sprint 12.
- **Статусы:** `technical_verification: PASS` / `ai_review: completed` / `human_acceptance: pending (H4-011, YARD-018, YARD-019)` / `release_decision: dev_build_verified` / `measured_effect: v41_relocated_with_342_rays_pass_and_north_yard_complete`.

## Демонстрация инкремента

| Путь игрока / объект | Сценарий | Свидетельство | Реальная обратная связь / решение |
|---|---|---|---|
| Подъезд №5 (напротив Балерин) ↔ Подъезд №2 | Проверка перенесённой секции `V41` (белая зашитая витрина, решётка, пожарная лестница, табличка «ПОДЪЕЗД 5») и восстановленного типового Подъезда №2 | `unity-h4011-entrance5-v41.png`, `unity-h4011-entrance2-restored.png`, `H4011_VERIFY_APERTURES_PASS rays=342` | `pending` (автотесты и визуальный QA PASS) |
| Северный выезд двора (у северного торца дома №4) | Осмотр синего реечного забора, открытых ворот, тёмно-серой плиточной вентшахты с решёткой, цепочки белых полусфер и знака «Кирпич» | `unity-yard018-north-gate.png` | `pending` (автотесты и визуальный QA PASS) |
| Узкая плиточная дорожка `A-08` вдоль берёзовой аллеи → парковочная площадка `06` перед 3-м гаражом | Прогулка по серой плиточной дорожке мимо парковой скамьи с урной; осмотр разметки `06` на асфальте перед аистами и полусфер южного поворота | `unity-yard019-a08-footpath.png`, `unity-yard010a-mural.png` | `pending` (ждёт обхода по `QA-002`) |

## Продуктовое web-исследование (`02.12.2026`)

| Источник | Вывод о продукте | Предложение для Game |
|---|---|---|
| Unity 6 URP Modular Building Facade Optimization (`gtstu.com`, `unity.com`, `theknightsofu.com`, проверено `02.12.2026`) | Для модульных фасадов в Unity 6 URP критично выравнивать стыки строго по сетке/плоскости (исключая микрощели и Z-fighting), объединять мелкие элементы оконных рам в батчи, использовать Trim Sheets / единые карты материалов (SRP Batcher) и избегать невидимой геометрии за накладными модулями | Подтверждено и реализовано в `H4-011`: чистая переврезка `V41` по единой матрице `mount_matrix_E2` с удалением `57` перекрывающихся оконных кластеров, единой фазировкой `Light brick` UV и батчингом `896 → 56` V41-мешей без Z-fighting; на будущем `H4-010A` применить тот же контракт Trim Sheet + чистого выреза |

## Stakeholder Panel (AI-аналитика) + Симулированная панель 4 персон

> [!NOTE]
> Ниже представлена **AI-аналитика и симулированная обратная связь** (не реальные интервью и не замена человеческой приёмки).

| Перспектива | Подтверждённое наблюдение / непроверенное | Внешние источники | Влияние на backlog |
|---|---|---|---|
| **Product** | Внутренний двор дома №4 теперь замкнут и целостен от южных ворот до северного синего забора (`YARD-018`), геройская секция `V41` стоит ровно напротив Балерин на реальном Подъезде №5 (`H4-011`), есть дорожка `A-08` со скамьёй и разметка `06` (`YARD-019`), а для живой приёмки готов чеклист `QA-002`. Не проверено пользователем: живой обход `Berezhki.exe`. | `COURTYARD_HUMAN_ACCEPTANCE_SPRINT10.md`, Unity 6 URP docs | В Sprint 12 переключиться на внешний контур и соседние здания: `H4-010A` (`3 SP`, речной фасад + южный торец), `ENV-003A` (`2 SP`, дом №6 «Экономика»), `PROCESS-085`/`086` и `YARD-020` |
| **UX / Quality** | Контракт `PROCESS-075` (`342/342` лучей `scene.ray_cast`) и `COURTYARD_PROPORTIONS_AUDIT` (`8/8`) гарантировали перенос `896` мешей `V41` с нулём сломанных проёмов и нулём регрессий проходимости (`11/11`). | `Tools/verify_unified_v41_mount.py`, `Tools/export_unified_v41_to_unity.py` | Поправить знак смещения таблички «ПОДЪЕЗД 2» (`-0.55 м` вдоль `AXIS_ALONG`) в `H4-010A` или отдельным микрофиксом |
| **Engineering** | Отказ от внешней зависимости `PIL` в пользу pure-Python PNG writer (`struct` + `zlib`) сделал Blender-скрипты 100% автономными на встроенном Python Blender 5.2; переиспользование `mount_v41_into_unified.py` дало чистый откат старого выреза. | `habr.com` (архитектурные контракты и рефакторинг) | Зафиксировать единую константу `ORIGIN` в общем модуле `Tools/courtyard_frame.py` (`PROCESS-085`) |
| **Security / Privacy** | Публичный репозиторий чист от фото, `.blend`, `.fbx`, `.exe` и секретов (`00_Admin/GIT_TRACKING_POLICY.md`). | `GIT_TRACKING_POLICY.md` | Без изменений |
| **Legal / Compliance RF** | Все 3 новые текстуры (`Sign_NoEntry_Brick`, `Courtyard_Footpath_Tiles_A08`, `Courtyard_Parking_06`) сгенерированы чистым Python-кодом — 100% чистая лицензия. | `Tools/build_sprint11_courtyard_v41_blender.py` | Без изменений |

**Симулированный отзыв 4 ролевых персон *(симулированная обратная связь, Radical Candor)*:**
1. **Екатерина (житель дома №4):** «Вот это да! Теперь я стою у Балерин, оборачиваюсь к дому — и прямо передо мной наш родной 5-й подъезд с белой зашитой витриной, решёткой, пожарной лестницей и табличкой «ПОДЪЕЗД 5», а вдоль берёзок тянется та самая узкая плиточная дорожка со скамейкой! На северном выезде появился знакомый синий реечный забор, плиточная вентшахта, белые полусферы и знак «Кирпич», а перед аистами на асфальте написано `06`. Из мелочей — на 2-м подъезде табличку «ПОДЪЕЗД 2» сдвиньте чуть правее, чтобы была ровно по центру, и можем идти проверять набережную (`H4-010A`) и дом №6 (`ENV-003A`)!»
2. **Алексей (архитектор / 3D-художник):** «Перенести 896 мешей `V41` на другой пролёт живого дома, восстановив 14 неразрезанных базовых мешей из baseline и сохранив `342/342` чистых лучей `scene.ray_cast` при `0` пересекающих полуокнах — это хирургический класс. Бюджеты `YARD-018` (`3 468`) и `YARD-019` (`532`) с запасом в лимите `15 000`. Но нужно вынести единый `ORIGIN` и направление `right_dir` в общий helper-модуль, чтобы больше никогда не ловить смещение `7.9 м` как вышло в первом прогоне с `Parking 06` и знак `+AXIS_ALONG` у таблички №2.»
3. **Мария (QA `Berezhki.exe`):** «Чеклист живой приёмки `QA-002` (`00_Admin/COURTYARD_HUMAN_ACCEPTANCE_SPRINT10.md`) готов и структурирован по 8 точкам Атласа — пользователь сможет за 5 минут обойти весь двор и вынести вердикт по всем накопленным `needs_review` карточкам. Автотесты на высоте: `342/342` лучей, `8/8` инвариантов двора, `11/11` walkability, `UNITY_EXIT_CODE=0`. Табличка №2 на `unity-h4011-entrance2-restored.png` действительно смещена на 30 см влево — честно записала это в известные ограничения.»
4. **Иван (Product Owner / IID):** «Седьмой спринт подряд без переносов (`8 / 8 SP`, rolling velocity стабильно `8.00 SP/цикл`)! Самый сложный и рискованный долг внутреннего двора (`H4-011`) закрыт чисто, а весь внутренний двор от южных ворот до северного синего забора готов к живой приёмке пользователя. На Sprint 12 логично наконец выйти на речной фасад `H4-010A` (`3 SP`), дом №6 «Экономика» `ENV-003A` (`2 SP`), `PROCESS-085` (`1 SP`), `PROCESS-086` (`1 SP`) и spike ротонды `YARD-020` (`1 SP`).»

## OmniRoute — советнический review

| Фокус запроса | Реальный ответ / ошибка | Принято / отклонено / исключено | Backlog impact |
|---|---|---|---|
| Проверка доступных бесплатных моделей AI Horde через локальный OmniRoute (`127.0.0.1:20128`) | `Tools/consultant.ps1 models` (`02.12.2026 19:15`): `advertisedModels: 396`, обе allowlist-модели (`aihorde/koboldcpp/Qwen3-14B`, `aihorde/koboldcpp/gemma-4-E4B-it`) вернули `advertised: false, inferenceConfirmed: false` | `not_run` (строго без платного fallback по `EXTERNAL_AI_CURRENT_POLICY.md`) | Поднять приоритет `PROCESS-086` (`1 SP`) и включить его в Sprint 12, чтобы восстановить работу бесплатного внешнего консультанта |
