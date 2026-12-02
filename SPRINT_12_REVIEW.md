# Sprint 12 — обзор продукта и результат

Статус: проведён `02.12.2026` строго по шаблону `00_Admin/SPRINT_REVIEW_TEMPLATE.md` (с предварительным 6-агентным роевым аудитом, продуктовым web-исследованием извлечения ключевых кадров из прогулочного видео, полным Quality Gate, SHA-256 доказательствами, **реальным бесплатным ответом OmniRoute `Qwen/Qwen3.8-Flash-Next`**, Stakeholder Panel и симулированной панелью 4 персон). Человеческая приёмка зафиксирована раздельно.

## Контекст спринта

- **Период активной работы:** `02.12.2026` (таймбокс `02.12.2026 – 16.12.2026`, закрыт досрочно по фактическому выполнению всех `8 / 8 SP` в рамках автономного цикла из двух спринтов по директиве пользователя от `02.12.2026 20:40`).
- **Цель:** Устранить все 3 живых замечания пользователя по двору (полный въезд откатных ворот в полый короб, чистый забор собачьей площадки без наслоения решёток, снятие ошибочного мурала `A07` с южного гаража + постановка `REF-066` в бэклог до видео) и 2 скрытых конструктивных дефекта Строителя (`4с2` и угол `2.97°` 3-го гаража) в рамках `YARD-021`, подготовить протестированное бесплатное локальное решение нарезки завтрашнего видео двора на резкие скриншоты (`TOOLS-064`), внедрить единый координатный модуль и `COURTYARD_PROPORTIONS_AUDIT 10/10` (`PROCESS-085`), закрыть серый южный фон двора 5-этажным фасадом дома №6 «Экономика» (`ENV-003A`) и оживить бесплатный советнический review OmniRoute AI Horde (`PROCESS-086`).
- **Backlog / committed / stretch / вне scope:** Committed `8 SP` (`TOOLS-064` `2` + `PROCESS-085` `1` + `YARD-021` `2` + `ENV-003A` `2` + `PROCESS-086` `1`), stretch `0 SP`. Карточка `REF-066` (`1 SP`) переведена в `waiting_source` до получения видео пользователя (`RC-01`, без выдумывания позиции мурала у `4с2`). Вне scope: интерьеры, платные ассеты, речной фасад `H4-010A`, здание `2А`/ротонда `ENV-003B`/`YARD-020` (переходят в Sprint 13).
- **Definition of Done:** `test_extract_video_keyframes.py` + `test_courtyard_frame.py` `5/5 PASS`; `consultant.test.mjs` `9/9 PASS` + живая квитанция OmniRoute с `0` флагами; `COURTYARD_PROPORTIONS_AUDIT_PASS checks=10 errors=[]`, `EXPORT_UV_AUDIT yard_missing_uv=[]`; 7 eye-level Blender QA + 8 Unity 6 URP кадров просмотрены глазами; `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`); `sprint_process.py current` → `passed`, `check --next 13` → `passed`; GitHub Issues + Project #5 синхронизированы (`0` дрейфа).

## Результат и решение

### Выполнено

| ID | SP | Итог и польза | Версия / доказательство |
|---|---:|---|---|
| `S12-01` (`TOOLS-064`) | 2 | Создано полностью бесплатное локальное решение нарезки прогулочного видео двора `Tools/extract_video_keyframes.py` на базе уже установленных `ffmpeg 8.0.1` + `OpenCV 5.1.0` + `numpy 2.3.5`: выбор пика резкости по дисперсии Лапласиана (центральный ROI 960px в скользящем окне), дедупликация HSV-гистограммой + структурным сходством (SSIM) с заменой на более резкий дубль, режим `--mode colmap` с 70–80% перекрытием (LK optical flow), `manifest.json` с SHA-256 и автономный просмотрщик `contact_sheet.html` + руководство съёмки `00_Admin/VIDEO_FRAME_EXTRACTION_GUIDE.md` | `Tools/extract_video_keyframes.py`, `Tools/test_extract_video_keyframes.py` (`5/5 PASS` с `test_courtyard_frame.py`), `00_Admin/VIDEO_FRAME_EXTRACTION_GUIDE.md`; статус **`done`** |
| `S12-02` (`PROCESS-085`) | 1 | Создан единый канонический координатный и pure-Python PNG модуль `Tools/courtyard_frame.py` (ликвидирует расхождения `ORIGIN`/`AXIS_ALONG` между скриптами), переведён `Tools/export_unified_v41_to_unity.py` на `courtyard_frame.py`, расширен Policy-as-Code аудит `COURTYARD_PROPORTIONS_AUDIT` до `10/10` (#9 `no_duplicate_dogpark_fences`, #10 `sliding_gate_box_aligned`), табличка `Plaque Entrance 2` точно отцентрирована по трансому Подъезда №2 (`-0.690 м`) | `Tools/courtyard_frame.py`, `Tools/test_courtyard_frame.py` (`3/3 PASS`), `PROCESS085_PLAQUE2_CENTERED`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=10 errors=[]`, `unity-h4011-entrance2-restored.png`; статус **`done`** |
| `S12-03` (`YARD-021`) | 2 | Исправлены все 3 замечания пользователя и 2 скрытых дефекта Строителя: (1) перестроен соосный полый П-образный короб откатных ворот (`S = -11.072`, `D = [9.178, 13.438]`, удлинён рельс до `13.385 м`, в `UnifiedDistrictV41Build.cs` вектор отката `gateSlideDir = AXIS_OUT * 4.18f` — створка 100% входит в короб); (2) архивированы 7 устаревших дублей забора собачьей площадки, собран 1 чистый розовый забор `Fence with single entrance` (`6 804` треуг.) + 1 чистая внутренняя сетка `Extended fence wire mesh` (`48` треуг.) и исправлен коллайдер в Unity; (3) демонтирован ошибочный мурал `A07` с `FACE 2` (оставлена чистая 3-секционная стена у жёлтой двери `A-01`; монтаж у `4с2` ждёт видео в `REF-066`); (4) перестроены цоколь и парапет `4с2` строго по 4 реальным повёрнутым рёбрам с разрывом у `PH-006` и удалён дубль цоколя; (5) продление 3-го белого гаража выровнено под угол `2.97°` (закрыта щель `24 см`), синий знак поднят выше ворот | `Tools/build_sprint12_fixes_and_economika_blender.py`, `YARD021_GATE_BOX_ALIGNED`, `YARD021_DOGPARK_FENCE_CLEAN archived=7`, `YARD021_GARAGES_4S2_PASS`, `unity-yard021-gate-box.png`, `unity-yard010a-dogpark.png`, `unity-yard013-garage-yellow.png`, `unity-yard010b-4s2.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |
| `S12-04` (`ENV-003A`) | 2 | Архивирован серый дубль-призрак `House 6 - mapped outline with estimated height` и смоделирован видимый со двора 5-этажный фасад дома №6 «Экономика» (`A13`): кассетная светло-бежевая плитка со швами и Normal Map (`Economika_Cladding_BaseColor.png` + `Economika_Cladding_Normal.png`), 2 тёмно-коричневых пояса и карниз, 10 оконных осей восточного фасада + северный торец, белый арочный входной портик со ступенями, фризом (`Economika_Frieze_Sign.png`) и синей адресной табличкой `БЕРЕЖКОВСКАЯ 6` (`Economika_Address_6.png`), `6 048 / 15 000` треуг., `UV0` 100% | `ENV003A_BUILD_PASS archived_ghost=True tris=6048`, `eye-level-economika.png`, `unity-env003a-economika.png`, `unity-yard010a-dogpark.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |
| `S12-05` (`PROCESS-086`) | 1 | Устранён баг команды `Tools/consultant.ps1 models` (переключена на проверку `/api/health` + живого текстового каталога `https://oai.aihorde.net/v1/models`), обновлён allowlist из 5 живых бесплатных моделей AI Horde (`primary: aihorde/Qwen/Qwen3.8-Flash-Next`, `verifier: aihorde/koboldcpp/gemma-4-E4B-it`), усилен `guard()` (`no_paid_fallback`, `aihorde/`, `≤ 480` токенов), пройдены `9/9` тестов `consultant.test.mjs`, выполнен реальный бесплатный QA-прогон (`e8434c3b-831b-41a1-9270-d2ff29cf8c1e`, `cost = 0 USD`, `0` флагов в `check_consultant_receipts.mjs`) | `00_Admin/OMNI_ROUTE_POLICY.json`, `Tools/consultant.mjs`, `Tools/consultant.test.mjs` (`9/9 PASS`), `00_Admin/EXTERNAL_AI_CURRENT_POLICY.md`, `Evidence/OmniDebug20261117/consultations/e8434c3b-831b-41a1-9270-d2ff29cf8c1e.json`; статус **`done`** |

### Не выполнено или перенесено

| ID | Причина | Следующее действие |
|---|---|---|
| — (`carryover = 0 SP`) | Все `8 / 8 SP` реализованы и проверены технически (**восьмой спринт подряд `carryover = 0 SP`**); продуктовые карточки `YARD-021` и `ENV-003A` ожидают живой приёмки пользователя в `Berezhki.exe`; `REF-066` намеренно ждёт завтрашнее видео (`waiting_source`) | После получения видео пользователя прогнать `extract_video_keyframes.py` и закрыть `REF-066` |

## Quality Gate — свежие проверки

| Проверка по scope | Статус | Артефакт / ограничения |
|---|---|---|
| Blender geometry / dimensions / normals / invariants | **PASS** | `SPRINT12_BLENDER_ALL_PASS`; `YARD021` (`box=72`, `rail=36`, `fence=6 804`, `wire=48`, `gar=696`, `4s2_plinth/parapet=456`), `ENV003A` (`6 048 / 15 000`); **`COURTYARD_PROPORTIONS_AUDIT_PASS checks=10 errors=[]`** |
| Материалы, UV, color space и карты | **PASS** | `EXPORT_UV_AUDIT yard_missing_uv=[]`; `204` материала в `manifest.json`; 4 новых текстурных карты «Экономики» (включая `Normal.png`); летняя листва сохранена |
| Unity import / оси / метры / ссылки | **PASS** | `UNIFIED_UNITY_EXPORT_PASS {"meshes": 458, "v41": 56, "materials": 204, "h4_height": 30.35}` |
| Windows build | **PASS** | `Builds/DistrictUnifiedV41/Berezhki.exe` (`UNITY_EXIT_CODE=0`, `errors=0`, `UNIFIED_V41_BUILD_PASS 271368279`) |
| Player ground / walls / roof / movement / active URP / кадр | **PASS** | `THIN_COLLIDER_AUDIT` (`3/3` PASS, `lossyScale=(1.00, 1.00, 1.00)`), **`WALKABILITY_AUDIT_PASS checked=11 blocked=0`** |
| Фиксированные камеры / визуальное сравнение | **PASS** | Просмотрены глазами 7 eye-level кадров Blender (`Evidence/EyeLevelQA_Sprint12/eye-level-*.png`) + 8 свежих Unity 6 URP кадров (`Evidence/UnityUnifiedV41/unity-*.png`). Отмечено мелкое историческое наблюдение на крупном плане Подъезда №2 (`unity-h4011-entrance2-restored.png`): две старые тонкие бордовые рамки остекления слегка выходят ниже дверного полотна на ступеньку — заносим в Sprint 13 cleanup |
| Unit-тесты и процессные проверки | **PASS** | `unittest` `test_extract_video_keyframes.py` + `test_courtyard_frame.py` (`5/5 PASS`); `consultant.test.mjs` (`9/9 PASS`); `check_consultant_receipts.mjs` (`0` флагов на свежей квитанции); `sprint_process.py current` → `passed`, `check --next 13` → `passed`; GitHub sync `0` дрейфа |
| Человеческая приёмка сходства | **pending** | `TOOLS-064`, `PROCESS-085`, `PROCESS-086` (`4 SP`) — `done`; `YARD-021`, `ENV-003A` (`4 SP`) — `human_acceptance: pending` (`needs_review`) |

## Продуктовые доказательства

- **Blend / FBX / карты / build с SHA-256 (`02.12.2026`):**
  - `ArtSource/Blender/District/DorogomilovoUnified.blend` (`51 323 246` байт, `SHA-256: 4a4616894a39cb1d40baafd5f11c674d28245886dbc6f48eef382f6adc513a04`)
  - `Evidence/Backups/DorogomilovoUnified_pre_sprint12.blend` (резервная копия до Спринта 12)
  - `Assets/Game/Art/UnifiedV41/DorogomilovoUnifiedV41.fbx` (`61 724 092` байт, `SHA-256: 8825aa35ffa4f002bc892c991f6a88ad5ac403b76f2185227008531705d6423d`)
  - `Builds/DistrictUnifiedV41/Berezhki.exe` (`672 256` байт, полный билд `271 368 279` байт, `SHA-256: 0e1b64a3c0eba3482f4c7b57f36cf8811997c0ce3bbed914c116cb9d4799fc7c`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Economika_Cladding_BaseColor.png` (`34 413` байт, `SHA-256: e179bb124b283cab44f803bd7bce50ac3809d58d95c9e9610e11502b92f7c32c`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Economika_Cladding_Normal.png` (`64 699` байт, `SHA-256: e706b2064347d47d6ad63cd8acd35bdcc7141a880015a75ac1d008a430253092`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Economika_Frieze_Sign.png` (`1 145` байт, `SHA-256: f40ea9392383fa9d22f7724414d446dd4990f1832bc51d607549b5584cb9a1fd`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Economika_Address_6.png` (`767` байт, `SHA-256: d233e2ab62793c9d831f7c997d79f54bfaac1e46bc617480497eb4d169b2c67a`)
- **Просмотренные глазами рендеры:**
  - Blender Eye-Level (`Evidence/EyeLevelQA_Sprint12/`): `eye-level-gate_box.png`, `eye-level-dogpark.png`, `eye-level-garages_yellow.png`, `eye-level-4s2.png`, `eye-level-mural.png`, `eye-level-e2_restored.png`, `eye-level-economika.png`.
  - Unity 6 URP (`Evidence/UnityUnifiedV41/`): `unity-yard021-gate-box.png`, `unity-yard010a-entry-pedestrian.png`, `unity-yard010a-dogpark.png`, `unity-yard013-garage-yellow.png`, `unity-yard010b-4s2.png`, `unity-yard010a-mural.png`, `unity-h4011-entrance2-restored.png`, `unity-env003a-economika.png`.

## Продуктовое web-исследование (`02.12.2026`, `TOOLS-064`)

- **Источники:** открытые фотограмметрические пайплайны извлечения ключевых кадров из прогулочного видео (`FFmpeg` + `OpenCV` Laplacian Variance + adaptive optical flow для `COLMAP` / `3DGS` на `github.com` и `pypi.org`, проверено `02.12.2026`).
- **Что применено в продукте:** вместо слепой нарезки `ffmpeg -vf fps=1` (которая даёт сотни смазанных и дублирующих кадров при ходьбе) в `Tools/extract_video_keyframes.py` реализован 3-ступенчатый пайплайн: (1) декодирование и автоповорот через `ffmpeg`/`ffprobe`, (2) выбор локального пика резкости по дисперсии Лапласиана в скользящем окне, (3) дедупликация по HSV-гистограмме + структурному сходству с заменой дубля на более резкий кадр, плюс режим `--mode colmap` с 70–80% перекрытием (Lucas-Kanade optical flow) для возможной 3D-реконструкции в `PyCOLMAP 4.2.1`.

## Внешняя консультация OmniRoute (`PROCESS-086`, живая квитанция `e8434c3b-831b-41a1-9270-d2ff29cf8c1e`)

- **Параметры вызова:** `aihorde/Qwen/Qwen3.8-Flash-Next` через локальный OmniRoute `http://127.0.0.1:20128/api/v1` (бесплатно, `costEstimateUsd: 0`, `finishReason: stop`, `236` выходных токенов, `13.5 с`, строго без фото, физического адреса, ключей и cookies; аудит `check_consultant_receipts.mjs` → `0` флагов).
- **Дословный ответ модели:**
  > * **Ворота:** Проверить отсутствие визуальных артефактов (Z-fighting) и коллапсов геометрии в глубине полой ниши при полном втягивании степени открывания 4.18м; убедиться, что коллайдеры не проходят сквозь стены через швы.
  > * **Забор:** Убедиться в бесшовности новой единичной периметровой сетки (отсутствие «дыр» или разрывов texels на стыках сегментов) и корректности действия огранечения (clipping) дляdynamic-объектов/частиц напротив конструкций.
  > * **Коврик/Здание:** После стерного удаления росписи проверить корректность удаления Tiled агент-цоколя на фасаде гаража и проводку свойств полигона into void (нет опасных артефактов света); общий лимит меша (<=15k трианглов) проверить усиленным Серочным мидвизорским метдорн unfolding предупрежден просмотров вспарминга (.binding Мини проекцам).
- **Маппинг решений по ответу:**
  - *Accepted:* проверка отсутствия Z-fighting внутри полого короба при откате `4.18 м` (проверено расчётом зазоров `≥ 0.035 м` + `sliding_gate_box_aligned` в `COURTYARD_PROPORTIONS_AUDIT`), проверка непрерывности единой периметровой сетки собачьей площадки и чистоты стены гаража после снятия `A07` (подтверждено на `unity-yard010a-dogpark.png` и `unity-yard013-garage-yellow.png`), проверка бюджета `≤ 15 000` треуг. (`6 048`).
  - *Rejected:* словесный шум в конце 3-го пункта (артефакт генерации `Qwen3.8-Flash-Next` на русском языке) — отброшен; зафиксировано в `EXTERNAL_AI_CURRENT_POLICY.md`, что для ответственного русского текста предпочтителен `gemma-4-E4B-it` или англоязычный QA-запрос.

## Stakeholder Panel и симулированная панель 4 персон (симулированная, не заменяет приёмку пользователя)

- **Степень готовности (Stakeholder Panel):** `technical_verification: PASS`, `ai_review: PASS_WITH_MINOR_NOTES`, `human_acceptance: pending`, `release_decision: dev_build_verified`, `measured_effect: pending_user_playtest`.
- **Екатерина (жительница, радикальная прямота — симуляция):** «Наконец-то забор собачьей площадки перестал двоиться в глазах, а за площадкой выросла настоящая 5-этажная „Экономика“ в плитке вместо серой глыбы! Очень правильно, что убрали чужой мурал со стены у жёлтой двери и не стали гадать, куда его лепить без видео. Из мелочей — у второго подъезда внизу двери торчат какие-то две тонкие бордовые рамочки, приберите их при случае».
- **Алексей (игрок-исследователь — симуляция):** «Отлично, что ворота теперь физически уезжают ровно в короб по правильной оси `4.18 м`, и табличка „ПОДЪЕЗД 2“ встала по центру. За прогулку по двору `WALKABILITY 11/11`, ничего не мешает. Жду, когда за синим северным забором вместо серой коробки появится красивый кирпичный арочный дом `2А` с ротондой и речной фасад дома №4 перестанет быть базовым».
- **Мария (архитектор / QA — симуляция):** «6-агентный рой с ролями Геодезиста, Архитектора и Строителя окупился с первой минуты: Строитель вытащил кривой цоколь `4с2` по реальным рёбрам и щель `24 см` у 3-го гаража, которые вообще не были названы в баг-репорте. `Tools/courtyard_frame.py` + `COURTYARD_PROPORTIONS_AUDIT 10/10` закрыли коренную причину дрейфа координат. Оценка за дисциплину `RC-01` (`REF-066 waiting_source` вместо догадки) — твёрдая пятёрка».
- **Иван (разработчик / Tech Artist — симуляция):** «Экспорт чистый (`458` мешей, `0` пропавших UV, `Berezhki.exe` `271.4 MB`), `extract_video_keyframes.py` на уже установленных `ffmpeg` + `cv2` готов к завтрашней съёмке с нуля за одну команду, а OmniRoute `PROCESS-086` снова живой и бесплатный (`0 USD`, `0` флагов). Единственный минус — `Qwen3.8-Flash-Next` немного плывёт на длинном русском тексте, в Спринте 13 лучше вызывать `gemma-4-E4B-it` или задавать короткие англоязычные критерии».

## Известные ограничения и следующий шаг

- `REF-066` (`1 SP`, `waiting_source`): точное расположение мурала `A07` на гараже, прилегающем к `4с2`, будет установлено и смоделировано сразу после получения завтрашнего видео двора от пользователя.
- На крупном плане `unity-h4011-entrance2-restored.png` видны две старые тонкие бордовые рамки, слегка выходящие ниже дверного полотна Подъезда №2 — заносим в список правок Спринта 13.
- Все продуктовые карточки Спринтов 7–12 в статусе `needs_review` ожидают живого обхода пользователем в `Berezhki.exe` по чеклисту `00_Admin/COURTYARD_HUMAN_ACCEPTANCE_SPRINT10.md`.
- Следующий шаг: `SPRINT_12_RETROSPECTIVE.md` → `FORECAST_UPDATED_AFTER_SPRINT_12` → `PBR_BEFORE_SPRINT_13` → запуск свежего 6-агентного роя перед `Sprint 13 Planning`.
