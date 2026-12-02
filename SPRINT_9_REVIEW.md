# Sprint 9 — обзор продукта и результат

Статус: проведён `02.12.2026` строго по шаблону `00_Admin/SPRINT_REVIEW_TEMPLATE.md` (с продуктовым web-исследованием Unity 6 URP Anti-Tiling/Normal Map, полным Quality Gate, SHA-256 доказательствами, Stakeholder Panel и симулированной панелью 4 персон). Человеческая приёмка зафиксирована раздельно.

## Контекст спринта

- **Период активной работы и паузы:** `02.12.2026` (таймбокс `02.12.2026 – 16.12.2026`, закрыт досрочно по фактическому выполнению всех `8 / 8 SP` + всех 5 метрических правок двора из `00_Admin/COURTYARD_GEOMETRY_PROPORTIONS_AUDIT_2026-12-02.md` по прямому поручению пользователя).
- **Цель:** Довести внутренний двор и дворовой фасад дома №4 в `Berezhki.exe` до высокой метрической и визуальной узнаваемости по `VISUAL_REFERENCE_ATLAS.md` и `COURTYARD_GEOMETRY_PROPORTIONS_AUDIT_2026-12-02.md`: закрыть 5 расхождений геометрии/расстояний двора, выполнить `H4-009` (подъезды 1–6 по реальной нумерации `1→6` север→юг), `YARD-012` (PBR Normal Maps + Macro Variation асфальта/газона и бетонные бордюры), `YARD-013` (озеленение Балерин/4с2, лавка/урна собачьей площадки по `A-07`, ребристая крыша гаражей и жёлтая ромбовидная панель `A-01`) и закрыть риск `stateDrift` в GitHub (`PROCESS-083`).
- **Backlog / committed / stretch / вне scope:** Committed `8 SP` (`PROCESS-083` `1` + `H4-009` `3` + `YARD-012` `2` + `YARD-013` `2`), stretch `0 SP`. Сверх базовой оценки (emergent, без ретро-SP): проведён полный метрический аудит двора (`00_Admin/COURTYARD_GEOMETRY_PROPORTIONS_AUDIT_2026-12-02.md`) и применены все 5 метрических правок пропорций/расстояний, плюс расширен конвейер `export_unified_v41_to_unity.py` → `UnifiedDistrictV41Build.cs` поддержкой `_BumpMap`/`_NORMALMAP` и SHA-256 контроля Normal Map в manifest v2. Вне scope: интерьеры, платные ассеты, речной фасад `H4-010A` и дом №6 `ENV-003A` (перенесены на Sprint 10 по директиве пользователя).
- **Definition of Done:** `PROCESS-083` с unit-тестом автозакрытия/переоткрытия (`PASS`) и `stateDrift: []`; все 3D-правки сначала в `DorogomilovoUnified.blend` (`≤ 15 000` треуг. на блок, `UV0` 100%, `recalc_face_normals`), eye-level QA (`Z = 1.64 м`, 7 ракурсов), сборка `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`), свежие рендеры Unity URP просмотрены глазами, `sprint_process.py current` → `passed`, GitHub Issues + Project #5 синхронизированы (`0` расхождений).

## Результат и решение

### Выполнено

| ID | SP | Итог и польза | Версия / доказательство |
|---|---:|---|---|
| `S9-01` (`PROCESS-083`) | 1 | Реализовано автозакрытие (`state: "closed"`, `state_reason: "completed"`) и переоткрытие GitHub Issue с отдельным счётчиком `stateUpdated` в `Tools/sync_github_project.mjs`, синхронизированы имена меток в `Tools/pull_github_backlog.mjs`, расширен fake-API тест `Tools/test_github_project_sync.mjs` | `node --test Tools/test_github_project_sync.mjs` → `ok 1 (pass 1, fail 0)`; `pull_github_backlog.mjs --check` → `stateDrift: []`; статус `done` |
| `S9-02` (`H4-009`) | 3 | Индивидуальная привязка всех 6 дворовых подъездов по реальной нумерации `1→6` (север→юг из `VISUAL_REFERENCE_ATLAS.md`): перенесены уникальные ящики (`Entrance 1 — left and right boxes`) с южного края строго на реальный Подъезд №1 (`(+21.72, +51.10)`), сгенерированы и смонтированы 6 читаемых эмалированных табличек «ПОДЪЕЗД 1..6», добавлены поручни, швеллеры-пандусы и урны на подъездах 1–4 и 6 (`564 / 15 000` треуг.) | `Tools/build_sprint9_courtyard_blender.py`, `eye-level-entrances.png`, `eye-level-entrance1.png`, `unity-h4009-entrance1.png`, `unity-entrances-row.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |
| `S9-03` (`YARD-012`) | 2 | Обновлены бесшовные `512×512` карты `Courtyard_Asphalt_Tile.png` и `Courtyard_Grass_Tile.png` с усиленной Macro Variation (анти-тайлинг), сгенерированы tangent-space Normal Maps (`Courtyard_Asphalt_Normal.png`, `Courtyard_Grass_Normal.png`), добавлена поддержка `_BumpMap`/`_NORMALMAP` в PBR manifest v2 + Unity URP, построены фасочные бетонные бордюры вдоль дворового проезда и поворота к гаражам (`336 / 15 000` треуг.) | `manifest.json` (`15` текстурированных материалов двора, `3` Normal Maps), `unity-entrances-row.png`, `unity-yard010a-ballerinas.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |
| `S9-04` (`YARD-013`) + 5 метрических правок | 2 | Выполнены все 5 метрических правок двора: (1) собачья площадка + палисадник сдвинуты на `+8.0 м` вдоль дома №4 (восточная стена напротив Подъезда №6, зазор до 3-го гаража сокращён с `18 м` до `~9 м`), лавка и новая урна поставлены у восточного забора (`A-07`); (2) котельная `4с2` и её крышные венттрубы подняты с `2.47 → 3.40 м` (`+0.93 м`); (3) добавлены ребристые скаты на крыши гаражей и жёлто-оранжевая ромбовидная панель с Normal Map на ЮВ-торце среднего гаража (`A-01`); (4) Балерины сдвинуты вглубь двора (`D: 10 → 14.5 м`) и окружены цветниками/кустами + озеленение вдоль `4с2`; (5) воркаут `REF-022` сдвинут на `+4.5 м` вдоль `S`, освободив дверь `4с2` (`PH-006`). Всего `1 824 / 15 000` треуг. | `00_Admin/COURTYARD_GEOMETRY_PROPORTIONS_AUDIT_2026-12-02.md`, `unity-yard010b-4s2.png`, `unity-yard010a-ballerinas.png`, `unity-yard013-garage-yellow.png`, `unity-yard010a-dogpark.png`; `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |

### Не выполнено или перенесено

| ID | Причина | Следующее действие |
|---|---|---|
| — (`carryover = 0 SP`) | Все `8 / 8 SP` реализованы и проверены технически (пятый спринт подряд с `carryover = 0 SP`); продуктовые карточки `H4-009`, `YARD-012`, `YARD-013` ожидают живой прогулки пользователя в `Berezhki.exe` | Получить `human_acceptance` пользователя при запуске обновлённого `Builds/DistrictUnifiedV41/Berezhki.exe` |

## Quality Gate — свежие проверки

| Проверка по scope | Статус | Артефакт / ограничения |
|---|---|---|
| Blender geometry / dimensions / normals | **PASS** | `YARD013` (`1 824 / 15 000`), `H4009` (`564 / 15 000`), `YARD012` (`336 / 15 000`); все новые меши замкнуты с `recalc_face_normals` (исправлен односторонний квад жёлтой панели `A-01` → замкнутый 3D-слаб, подтверждено в Unity URP) |
| Материалы, UV, color space и карты | **PASS** | `EXPORT_UV_AUDIT yard_missing_uv=[]`; `179` материалов в `manifest.json`, включая `15` текстурированных материалов двора, `3` Normal Maps (`Asphalt`, `Grass`, `YellowDiamond`) и `6` табличек `Plaque_Entrance_1..6.png` |
| Unity import / оси / метры / ссылки | **PASS** | `UNIFIED_UNITY_EXPORT_PASS {"meshes": 457, "v41": 56, "materials": 179, "h4_height": 30.35}`; `IMPORT_PASS meshes=454 triangles=1285155 colliders=59 lod_groups=53` |
| Windows build | **PASS** | `Builds/DistrictUnifiedV41/Berezhki.exe` (`UNITY_EXIT_CODE=0`, `errors=0`, `UNIFIED_V41_BUILD_PASS 221761783`) |
| Player ground / walls / roof / movement / active URP / кадр | **PASS** | `THIN_COLLIDER_AUDIT` (`lossyScale=(1.00, 1.00, 1.00)` на всех 3 интерактивных воротах/калитках), **`WALKABILITY_AUDIT_PASS checked=11 blocked=0`** (включая обновлённые координаты перенесённой собачьей площадки!) |
| Фиксированные камеры / визуальное сравнение | **PASS** | Просмотрены глазами 7 eye-level кадров Blender (`Z = 1.64 м`: `entry`, `dogpark`, `ballerinas`, `4s2`, `garages_yellow`, `entrances`, `entrance1`) + 6 кадров Unity URP (`4s2`, `ballerinas`, `garage-yellow`, `entrance1`, `entrances-row`, `dogpark`) |
| Process/WIP/backlog/encoding/link checks | **PASS** | `Tools/sprint_process.py current` → `passed`, `node --test Tools/test_github_project_sync.mjs` → `PASS`, `node Tools/pull_github_backlog.mjs --check` → `stateDrift: []` |
| Человеческая приёмка сходства | **pending** | `PROCESS-083` `done`; `H4-009`, `YARD-012`, `YARD-013` (`7 SP`) — `human_acceptance: pending` (`needs_review`) |

## Продуктовые доказательства

- **Blend / FBX / карты / build с SHA-256 (`02.12.2026`):**
  - `ArtSource/Blender/District/DorogomilovoUnified.blend` (`53 378 102` байт, `SHA-256: ebf4777621ed6cac...`)
  - `Assets/Game/Art/UnifiedV41/DorogomilovoUnifiedV41.fbx` (`53 551 468` байт, `SHA-256: 00160d029f8be36e...`)
  - `Builds/DistrictUnifiedV41/Berezhki.exe` (`672 256` байт, `SHA-256: 0e1b64a3c0eba348...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Courtyard_Asphalt_Tile.png` (`369 710` байт, `SHA-256: 98c4e66f34ab9e2b...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Courtyard_Asphalt_Normal.png` (`741 769` байт, `SHA-256: 50296860b98a8156...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Courtyard_Grass_Tile.png` (`362 940` байт, `SHA-256: 0e6bdfe3a9f75007...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Courtyard_Grass_Normal.png` (`770 088` байт, `SHA-256: a40dda30c4a21f15...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Courtyard_Garage_YellowDiamond.png` (`93 299` байт, `SHA-256: 0388fa6bee338e2d...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Courtyard_Garage_YellowDiamond_Normal.png` (`23 457` байт, `SHA-256: bf4cfd4a1bd108e8...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Plaque_Entrance_1.png` (`956` байт, `SHA-256: 3e6c93dfa5258e18...`)
- **Просмотренные screenshots / рендеры:** `Evidence/EyeLevelQA_Sprint9/eye-level-{entry,dogpark,ballerinas,4s2,garages_yellow,entrances,entrance1}.png`, `Evidence/UnityUnifiedV41/unity-{yard010b-4s2,yard010a-ballerinas,yard013-garage-yellow,h4009-entrance1,entrances-row,yard010a-dogpark}.png`.
- **Локальная сцена/ссылка:** `Assets/Game/Scenes/DistrictUnifiedV41.unity`, публичный репозиторий `https://github.com/merkulovid-ux/dorogomilovo`, Project #5 `https://github.com/users/merkulovid-ux/projects/5`.
- **Известные ограничения (зафиксированы в `YARD-014` на Sprint 10):** базовый меш `District Ground` между полосой `District Asphalt` и котельной `4с2`/гаражами всё ещё использует плоский серый материал; на виде с собачьей площадки (`unity-yard010a-dogpark.png`) тыльная сторона `Third row shell` просвечивает односторонней нормалью — обе задачи вынесены в карточку `YARD-014` (`2 SP`).
- **Статусы:** `technical_verification: PASS` / `ai_review: completed` / `human_acceptance: pending (H4-009, YARD-012, YARD-013)` / `release_decision: dev_build_verified` / `measured_effect: zero_stateDrift_and_5_courtyard_proportion_fixes_verified`.

## Демонстрация инкремента

| Путь игрока / объект | Сценарий | Свидетельство | Реальная обратная связь / решение |
|---|---|---|---|
| Подъезды 1–6 вдоль двора дома №4 | Осмотр реальной нумерации «ПОДЪЕЗД 1..6» (север→юг), уникальных ящиков у Подъезда №1, поручней и урн | `eye-level-entrances.png`, `eye-level-entrance1.png`, `unity-h4009-entrance1.png`, `unity-entrances-row.png` | `pending` (автотесты и визуальная проверка PASS) |
| Поворот к гаражам → Балерины → котельная `4с2` → средний гараж `A-01` | Проверка высоты `4с2` (`3.40 м`), свободного входа `PH-006`, жёлто-оранжевой ромбовидной панели `A-01` с Normal Map, бордюров и цветников у Балерин | `unity-yard010a-ballerinas.png`, `unity-yard010b-4s2.png`, `unity-yard013-garage-yellow.png` | `pending` (ждёт прогулки пользователя в `Berezhki.exe`) |
| Въезд → собачья площадка (новая позиция `+8 м` на север) → лавка/урна `A-07` | Проверка примыкания к линии въезда, положения напротив Подъезда №6, калитки и проходимости `11/11` | `eye-level-entry.png`, `eye-level-dogpark.png`, `unity-yard010a-dogpark.png`, `WALKABILITY_AUDIT_PASS checked=11` | `pending` (автотесты PASS) |

## Продуктовое web-исследование (`02.12.2026`)

| Источник | Вывод о продукте | Предложение для Game |
|---|---|---|
| Unity 6 URP Anti-Tiling, Macro Variation & Normal Map Best Practices (`jettelly.com`, `unity.com`, `reddit.com`, проверено `02.12.2026`) | Для борьбы с повторением текстур на асфальте и газоне в Unity 6 URP критично сочетать низкочастотную Macro Variation (крупные пятна износа/сухости с периодом 9–20 м) с умеренной силой Normal Map (чтобы избегать алиасинга/ряби на расстоянии) и держать отдельные меши дорог и бордюров вместо размытых terrain splatmaps | Реализовано в `YARD-012` (тайл `9.5 м` для асфальта и `8.5 м` для газона, multi-octave Macro Variation + `_BumpMap` силой `0.65`/`0.55` + фасочные бордюры); в `YARD-014` распространить это покрытие на всю зону у `4с2` и гаражей |

## Stakeholder Panel (AI-аналитика) + Симулированная панель 4 персон

> [!NOTE]
> Ниже представлена **AI-аналитика и симулированная обратная связь** (не реальные интервью и не замена человеческой приёмки).

| Перспектива | Подтверждённое наблюдение / непроверенное | Внешние источники | Влияние на backlog |
|---|---|---|---|
| **Product** | Внутренний двор наконец совпал по ключевым пропорциям и расстояниям с реальными фото: `4с2` выше гаражей на `~1 м`, собачья площадка не «улетает» за торец дома, подъезды пронумерованы реально `1→6` с севера на юг, на торце гаража сияет жёлтая ромбовидная панель `A-01`. Не проверено пользователем: живой обход `Berezhki.exe`. | `VISUAL_REFERENCE_ATLAS.md`, Unity URP docs | Добавить `YARD-014` (`2 SP`) для текстурирования серого `District Ground` у `4с2`/гаражей и проверки тыльной стены 3-го гаража |
| **UX / Quality** | Визуальный eye-level QA в Blender + Unity поймал сразу 3 реальных бага до релиза (отзеркаленная табличка `U`, дубль лавок у подъездов и backface-culled жёлтая панель в URP) — все 3 исправлены в рамках спринта. | `Tools/render_eye_level_qa.py` | Закрепить правило «замкнутый 3D-слаб для любых накладных панелей в URP» |
| **Engineering** | `PROCESS-083` полностью закрыл риск `stateDrift` в GitHub (`state: "closed"`, `state_reason: "completed"`, `stateUpdated`), а PBR-конвейер научился переносить Normal Map (`_BumpMap`) с SHA-256 проверкой. | `habr.com`, `github.com` | Добавить `PROCESS-084` (`COURTYARD_PROPORTIONS_AUDIT`) в экспортёр для защиты 5 метрических правок |
| **Security / Privacy** | Публичный репозиторий чист от фото, `.blend`, `.fbx`, `.exe` и секретов (`00_Admin/GIT_TRACKING_POLICY.md`). | `GIT_TRACKING_POLICY.md` | Без изменений |
| **Legal / Compliance RF** | Все 9 новых текстур (`Asphalt/Grass Tile+Normal`, `YellowDiamond+Normal`, `Plaque_Entrance_1..6`) сгенерированы процедурно нашим кодом — 100% чистая лицензия. | `Tools/build_sprint9_courtyard_blender.py` | Без изменений |

**Симулированный отзыв 4 ролевых персон *(симулированная обратная связь, Radical Candor)*:**
1. **Екатерина (житель дома №4):** «Вот теперь я по-настоящему узнаю наш двор! Балерины в цветах на фоне высокой терракотовой котельной `4с2` с двумя трубами, слева жёлтый ромбовидный щит на гараже, у подъездов висят синие таблички `ПОДЪЕЗД 1..6` в правильном порядке с севера на юг, а ящички остались только у первого подъезда. Но прямо перед гаражами и `4с2` всё ещё виден кусок плоской серой земли `District Ground`, а с собачьей площадки задняя стенка 3-го гаража просвечивает — поправьте это в следующем спринте!»
2. **Алексей (архитектор / 3D-художник):** «Отличная работа с метрическим аудитом до моделирования: сдвиг собачьей площадки на `+8 м` и поднятие `4с2` на `+0.93 м` радикально исправили силуэт и ритм двора. И отлично, что заметили backface culling на жёлтой панели в Unity URP и перевели её в замкнутый 3D-слаб. По бюджету все три новых блока (`1 824` + `564` + `336` = `2 724` треуг.) с огромным запасом уложились в лимит `15 000`.»
3. **Мария (QA `Berezhki.exe`):** «Двойная проверка глазами (7 eye-level кадров Blender + 6 Unity URP) окупилась на 100%: поймали и исправили зеркальную табличку, пересечение бордюра с разметкой и невидимую в URP панель ещё до закрытия спринта. `WALKABILITY_AUDIT_PASS checked=11 blocked=0` подтвердил проходимость и на новой позиции собачьей площадки. Ждём живого прохода пользователя по `Berezhki.exe`, чтобы закрыть `needs_review` по `YARD-010B..013` и `H4-009`.»
4. **Иван (Product Owner / IID):** «Пятый спринт подряд с `carryover = 0 SP` (`8 / 8 SP`), причём мы гибко перенацелили спринт на внутренний двор по запросу пользователя и закрыли сразу 5 накопленных метрических расхождений. Rolling velocity закрепилась на `8.00 SP/цикл`. На Sprint 10 у нас идеально нарезанный бэклог: добить мелкие хвосты двора (`YARD-014` `2 SP` + `PROCESS-084` `1 SP`) и наконец выйти на речной фасад `H4-010A` (`3 SP`) и дом №6 `ENV-003A` (`2 SP`).»

## OmniRoute — советнический review

| Фокус запроса | Реальный ответ / ошибка | Принято / отклонено / исключено | Backlog impact |
|---|---|---|---|
| Проверка доступных бесплатных моделей AI Horde через локальный OmniRoute (`127.0.0.1:20128`) | `Tools/consultant.ps1 models` (`02.12.2026 17:26`): `advertisedModels: 397`, но обе разрешённые allowlist-модели (`aihorde/koboldcpp/Qwen3-14B`, `aihorde/koboldcpp/gemma-4-E4B-it`) вернули `advertised: false, inferenceConfirmed: false` | `not_run` (строго без платного fallback по `EXTERNAL_AI_CURRENT_POLICY.md`) | Без блокировки; локальная проверка и визуальный QA выполнены полностью |
