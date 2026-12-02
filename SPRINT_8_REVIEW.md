# Sprint 8 — обзор продукта и результат

Статус: проведён `02.12.2026` строго по шаблону `00_Admin/SPRINT_REVIEW_TEMPLATE.md` (с продуктовым web-исследованием, полным Quality Gate, SHA-256 доказательствами, Stakeholder Panel и симулированной панелью 4 персон). Человеческая приёмка зафиксирована раздельно.

## Контекст спринта

- **Период активной работы и паузы:** `02.12.2026` (таймбокс `02.12.2026 – 16.12.2026`, закрыт досрочно по фактическому выполнению всех `8 / 8 SP` в режиме `/goal` + IID).
- **Цель:** Закрыть все открытые процессные долги (`PROCESS-073`, `PROCESS-080`, `PROCESS-081`, `PROCESS-082` — защита пайплайна Blender → Unity, интеграция практик `AI workplace`, обязательный eye-level QA и расширенный `WALKABILITY_AUDIT_PASS`) и перевести двор дома №4 на бесшовные PBR-текстуры (`YARD-011`: асфальт с разметкой парковки, газон, рамки ворот средних гаражей, детали кровли `4с2`) в `DorogomilovoUnified.blend` → `Berezhki.exe`.
- **Backlog / committed / stretch / вне scope:** Committed `8 SP` (`PROCESS-073` `1` + `PROCESS-080` `2` + `PROCESS-081` `1` + `PROCESS-082` `1` + `YARD-011` `3`), stretch `0 SP`. Сверх плана (emergent, без ретро-SP): закреплён **GitHub Issues + Project #5 как единый источник задач** (`ADR-0001` + `Tools/pull_github_backlog.mjs`) и выровнены `PROCESS-075`/`PROCESS-076` (`75/75`, `0` дрейфа). Вне scope: интерьеры и платные ассеты.
- **Definition of Done:** реальные артефакты (скрипты/аудиты/документы) на каждую процессную карточку, Blender-first (`PROCESS-077`), `UV0` 100% (`EXPORT_UV_AUDIT`), `WALKABILITY_AUDIT_PASS checked>=10 blocked=0`, `UNITY_EXIT_CODE=0`, визуальная проверка свежих рендеров глазами, `sprint_process.py current` → `passed`, `pull_github_backlog.mjs --check` → `0` расхождений.

## Результат и решение

### Выполнено

| ID | SP | Итог и польза | Версия / доказательство |
|---|---:|---|---|
| `S8-01` (`PROCESS-073`) | 1 | Закреплён протокол диагностики гипотезы причины визуального дефекта до полной правки (правило 1 изолированной пробы и 3 попыток) | `00_Admin/TEAM_RULES.md`, `00_Admin/PROCESS_IMPROVEMENT_BACKLOG.md`, закрыто в GitHub |
| `S8-02` (`PROCESS-080`) | 2 | Проведён аудит `C:\Users\U_M16X2\Documents\AI workplace`; перенесены релевантные практики (`ADR`, `Policy-as-Code`, `Signal → Evidence → Case → Intervention`) | `00_Admin/AI_WORKPLACE_AUDIT_2026-12-02.md`, `00_Admin/ADR/ADR-0001-github-ssot-and-visual-atlas.md`, закрыто в GitHub (#70) |
| `S8-03` (`PROCESS-081`) | 1 | Создан переиспользуемый CLI-скрипт `Tools/render_eye_level_qa.py` (`Z = 1.64 м`, `28 мм`, SHA-256), проверен на пресетах `entry` и `dogpark` | `Tools/render_eye_level_qa.py`, `Evidence/EyeLevelQA/eye-level-entry.png`, `eye-level-dogpark.png`, закрыто в GitHub (#72) |
| `S8-04` (`PROCESS-082`) | 1 | Добавлен `EXPORT_UV_AUDIT` в `Tools/export_unified_v41_to_unity.py` и расширен `WALKABILITY_AUDIT_PASS` до **11 точек** (включая внутренность собачьей площадки и вход `4с2`) | `Tools/export_unified_v41_to_unity.py`, `UnifiedDistrictV41Build.cs`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`, закрыто в GitHub (#73) |
| `S8-05` (`YARD-011`) | 3 | Бесшовные PBR-текстуры асфальта (`Courtyard_Asphalt_Tile.png`) и газона (`Courtyard_Grass_Tile.png`), белая парковочная разметка вдоль гаражей, рамки ворот средних гаражей и 2 вентшахты на крыше `4с2` (`288 / 15 000` треуг., `uv0=True`) | `Tools/build_yard011_pbr_and_details_blender.py`, коммит `dd69dae`, `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |

### Не выполнено или перенесено

| ID | Причина | Следующее действие |
|---|---|---|
| — (`carryover = 0 SP`) | Все `8 / 8 SP` реализованы и проверены технически; `YARD-011` ожидает живой прогулки пользователя в `Berezhki.exe` | Получить `human_acceptance` по `YARD-010B` и `YARD-011` при проверке `Berezhki.exe` |

## Quality Gate — свежие проверки

| Проверка по scope | Статус | Артефакт / ограничения |
|---|---|---|
| Blender geometry / dimensions / normals | **PASS** | `YARD011_DETAILS_BUILT tris=288/15000 uv0=True`; `recalc_face_normals` на всех новых и обновлённых мешах |
| Материалы, UV, color space и карты | **PASS** | `EXPORT_UV_AUDIT yard_missing_uv=[]`; `160` материалов в `manifest.json`; бесшовные `Courtyard_Asphalt_Tile.png` и `Courtyard_Grass_Tile.png` |
| Unity import / оси / метры / ссылки | **PASS** | `UNIFIED_UNITY_EXPORT_PASS {"meshes": 447, "v41": 56, "materials": 160, "h4_height": 30.35}` |
| Windows build | **PASS** | `Builds/DistrictUnifiedV41/Berezhki.exe` (`UNITY_EXIT_CODE=0`, `errors=0`, `UNIFIED_V41_BUILD_PASS 219773335`) |
| Player ground / walls / roof / movement / active URP / кадр | **PASS** | `THIN_COLLIDER_AUDIT` (`lossyScale=(1.00, 1.00, 1.00)` на 3 воротах/калитках), **`WALKABILITY_AUDIT_PASS checked=11 blocked=0`** |
| Фиксированные камеры / визуальное сравнение | **PASS** | Просмотрены глазами eye-level `eye-level-entry.png`, `eye-level-dogpark.png` и Unity URP `unity-yard010b-4s2.png`, `unity-yard010a-ballerinas.png`, `unity-yard010a-mural.png` |
| Process/WIP/backlog/encoding/link checks | **PASS** | `Tools/sprint_process.py current` → `passed`, `node Tools/pull_github_backlog.mjs --check` → `75 / 75`, `0` расхождений |
| Человеческая приёмка сходства | **pending** | `PROCESS-073/080/081/082` `done`; `YARD-011` (`3 SP`) — `human_acceptance: pending` |

## Продуктовые доказательства

- **Blend / FBX / карты / build с SHA-256 (`02.12.2026`):**
  - `ArtSource/Blender/District/DorogomilovoUnified.blend` (`53 308 014` байт, `SHA-256: f9babaec698d1e73...`)
  - `Assets/Game/Art/UnifiedV41/DorogomilovoUnifiedV41.fbx` (`53 425 644` байт, `SHA-256: 863c5d40e9dab08a...`)
  - `Builds/DistrictUnifiedV41/Berezhki.exe` (`672 256` байт, `SHA-256: 0e1b64a3c0eba348...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Courtyard_Asphalt_Tile.png` (`392 669` байт, `SHA-256: 9a9da786b9404a09...`)
  - `Assets/Game/Art/Reconstruction/CourtyardMaps/Courtyard_Grass_Tile.png` (`373 933` байт, `SHA-256: 18a270bfd2f8b602...`)
- **Просмотренные screenshots / рендеры:** `Evidence/EyeLevelQA/eye-level-entry.png`, `eye-level-dogpark.png`, `Evidence/UnityUnifiedV41/unity-yard010b-4s2.png`, `unity-yard010a-ballerinas.png`, `unity-yard010a-mural.png`.
- **Локальная сцена/ссылка:** `Assets/Game/Scenes/DistrictUnifiedV41.unity`, публичный репозиторий `https://github.com/merkulovid-ux/dorogomilovo`, Project #5 `https://github.com/users/merkulovid-ux/projects/5`.
- **Известные ограничения:** бесшовные карты асфальта/газона пока без Macro Variation шума и Normal/AO channel packing (кандидат на улучшение); речной фасад дома №4 («Трио-интерьер») и дом №6 («Экономика») вынесены в Sprint 9.
- **Статусы:** `technical_verification: PASS` / `ai_review: completed` / `human_acceptance: pending (YARD-011)` / `release_decision: dev_build_verified` / `measured_effect: zero_backlog_drift_75of75_and_walkability_11of11`.

## Демонстрация инкремента

| Путь игрока / объект | Сценарий | Свидетельство | Реальная обратная связь / решение |
|---|---|---|---|
| Въезд → двор → собачья площадка → центр площадки | Проверка проходимости внутри площадки и eye-level масштаба заборов/ворот | `eye-level-entry.png`, `eye-level-dogpark.png`, `WALKABILITY_AUDIT_PASS checked=11` | `pending` (автотесты PASS) |
| Поворот к гаражам → Балерины → котельная `4с2` → 3-й гараж | Осмотр текстурированного асфальта/газона, белой парковочной разметки, рамок средних гаражей и вентшахт на кровле `4с2` | `unity-yard010b-4s2.png`, `unity-yard010a-ballerinas.png`, `unity-yard010a-mural.png` | `pending` (ждёт прогулки пользователя в `Berezhki.exe`) |

## Продуктовое web-исследование (`02.12.2026`)

| Источник | Вывод о продукте | Предложение для Game |
|---|---|---|
| Unity 6 URP Seamless Asphalt/Grass PBR & Road Markings (`unity.com`, `craftpbr.com`, `reddit.com`, проверено `02.12.2026`) | Для реалистичных дорог и газонов в URP лучше держать дороги отдельным мешем (не terrain splatmap), упаковывать `AO/Roughness/Height` в один канал (Channel Packing), добавлять Macro Variation против повторения тайлинга и использовать URP Decals / тонкие меши для разметки, сохраняя совместимость с SRP Batcher | Подтверждает нашу архитектуру (`District Asphalt` отдельным мешем + геометрическая разметка без z-fighting); в Sprint 9/10 добавить Normal map и Macro Variation для асфальта/газона |

## Stakeholder Panel (AI-аналитика) + Симулированная панель 4 персон

> [!NOTE]
> Ниже представлена **AI-аналитика и симулированная обратная связь** (не реальные интервью и не замена человеческой приёмки).

| Перспектива | Подтверждённое наблюдение / непроверенное | Внешние источники | Влияние на backlog |
|---|---|---|---|
| **Product** | Закрыты все процессные долги (`PROCESS-073/080/081/082`) и двор получил фактурные покрытия, парковочную разметку и детали кровли `4с2`. Не проверено пользователем: `YARD-011`. | Unity 6 URP PBR docs | В Sprint 9 смещаем фокус на 100% продуктовый фасад: речной фасад (`H4-010A`), подъезды 1–4/6 (`H4-009`) и дом №6 (`ENV-003A`) |
| **UX / Quality** | `WALKABILITY_AUDIT_PASS` теперь проверяет 11 точек (включая внутренность собачьей площадки и вход `4с2`), а `render_eye_level_qa.py` страхует масштаб с `Z = 1.64 м`. | `Tools/render_eye_level_qa.py` | Сохранить как обязательный gate в Sprint 9 |
| **Engineering** | `EXPORT_UV_AUDIT` и `pull_github_backlog.mjs` автоматизировали контроль качества кода и бэклога (Policy-as-Code, `ADR-0001`). | `habr.com`, `github.com` | Расширять автопроверки на новые фасады `H4-009`/`H4-010A` |
| **Security / Privacy** | Публичный репозиторий `merkulovid-ux/dorogomilovo` остаётся чистым (`References/`, `.blend`, `.fbx`, `.exe` не трекаются). | `00_Admin/GIT_TRACKING_POLICY.md` | Без изменений |
| **Legal / Compliance RF** | Новые текстуры (`Courtyard_Asphalt_Tile.png`, `Courtyard_Grass_Tile.png`) сгенерированы процедурно нашим кодом — 100% чистая лицензия. | Локальный процедурный генератор | Без изменений |

**Симулированный отзыв 4 ролевых персон *(симулированная обратная связь, Radical Candor)*:**
1. **Екатерина (житель дома №4):** «На крыше котельной `4с2` появились вентшахты, на асфальте у гаражей — белая парковочная разметка, асфальт и трава перестали быть плоским пластиком. Но хочется уже увидеть нормальный речной фасад со стороны набережной (`F2`) — витрины „Трио-интерьер“ и „Baxter“, а также дом №6!»
2. **Алексей (архитектор / 3D-художник):** «Чистые `288` трисов на `YARD-011`, `EXPORT_UV_AUDIT` и `render_eye_level_qa.py` (`Z = 1.64 м`) делают пайплайн железобетонным. Для асфальта и газона в будущем стоит добавить Normal map для большей глубины при косом солнце.»
3. **Мария (QA `Berezhki.exe`):** «`WALKABILITY_AUDIT_PASS checked=11 blocked=0` впервые проверил проходимость прямо внутри собачьей площадки и у входа `4с2`, а `pull_github_backlog.mjs --check` подтвердил `75 / 75` и `0` расхождений с GitHub. `YARD-011` ждёт живой прогулки пользователя.»
4. **Иван (Product Owner / IID):** «Отличный стабилизационный спринт: все 4 процессные задачи закрыты реальным кодом и артефактами (`5 SP`), плюс двор стал заметно живее (`3 SP`), `carryover = 0 SP` уже четвёртый спринт подряд. В Sprint 9 можно смело брать `8 SP` чисто продуктовых задач по фасадам и окружению!»

## OmniRoute — советнический review

| Фокус запроса | Реальный ответ / ошибка | Принято / отклонено / исключено | Backlog impact |
|---|---|---|---|
| Проверка Sprint 8 Review / рисков `YARD-011` | `not_run` (`Tools/consultant.ps1 models`: обе модели allowlist `aihorde/koboldcpp/Qwen3-14B` и `gemma-4-E4B-it` имеют `advertised: false`, `inferenceConfirmed: false`) | Исключено (нет живых бесплатных воркеров) | Нет |

## Изменения продуктового backlog

| Backlog ID | Адаптация | Приоритет | Статус / критерий |
|---|---|---|---|
| `H4-010A` | Декомпозиция крупного `H4-010` (`5 SP`) по `PROCESS-076` в срез `3 SP`: речной фасад («Трио-интерьер», цоколь) + южный торец (`Baxter`, оранжевый спуск, газовая труба) | P1 | `todo`, описано в `PBR_BEFORE_SPRINT_9_2026-12-02.md` |
| `ENV-003A` | Декомпозиция `ENV-003` (`5 SP`) по `PROCESS-076` в срез `2 SP`: видимый со двора фасад дома №6 («Экономика») и выравнивание дворового озеленения | P2 | `todo`, описано в `PBR_BEFORE_SPRINT_9_2026-12-02.md` |

## Роли и передача
- **Product → аналитик/художник:** передан продуктовый пул Sprint 9 (`H4-009`, `H4-010A`, `ENV-003A`) с обязательной сверкой по `VISUAL_REFERENCE_ATLAS.md`.
- **Инженер → QA:** передан `Berezhki.exe` (`0e1b64a3...`) с `EXPORT_UV_AUDIT` и 11-точечным `WALKABILITY_AUDIT_PASS`.
- **QA → Scrum Master:** подтверждены `technical_verification: PASS` по `8 / 8 SP` и `0` расхождений GitHub ↔ `BACKLOG.md`.
- **Scrum Master → пользователь:** переданы полный Review, Retro, Forecast и PBR Sprint 9 в чате.

## Завершение / checklist

- [x] Done/переносы и SP согласованы с canonical GitHub Backlog + `BACKLOG.md`; parent/children не посчитаны дважды.
- [x] Версия и свежесть доказательств проверены (SHA-256); `not_run` (OmniRoute) и `pending` (`YARD-011` human acceptance) явно видны.
- [x] Панель помечена как AI-аналитика / симулированная обратная связь; реальный feedback отделён.
- [x] Продуктовые адаптации имеют ID и критерии (`H4-010A`, `ENV-003A`).
- [x] Review receipt записан в `SPRINT_EVENTS.json`; следующий шаг Retrospective.
