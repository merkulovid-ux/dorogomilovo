# Sprint 7 — обзор продукта и результат

Статус: проведён `02.12.2026` строго по шаблону `00_Admin/SPRINT_REVIEW_TEMPLATE.md` (с продуктовым web-исследованием, полным Quality Gate, SHA-256 доказательствами, Stakeholder Panel и симулированной панелью 4 персон). Человеческая приёмка зафиксирована раздельно по каждой карточке.

## Контекст спринта

- **Период активной работы и паузы:** `30.11.2026 – 02.12.2026` (таймбокс `30.11.2026 – 14.12.2026`, закрыт досрочно по фактическому выполнению `8 / 8 SP` в итеративно-инкрементальном режиме IID без пауз).
- **Цель:** Устранить тормоза в `Berezhki.exe` (`PERF-001`) и выполнить детализацию двора дома №4 сначала в `DorogomilovoUnified.blend`, затем в Unity 6 URP (`YARD-010A`, `YARD-010B`).
- **Backlog / committed / stretch / вне scope:** Committed `8 SP` (`PERF-001` `3 SP` + `YARD-010A` `3 SP` + `YARD-010B` `2 SP`), stretch `0 SP`. Сверхплановый (emergent, без ретро-SP): полный Визуальный Атлас Референсов `00_Admin/VISUAL_REFERENCE_ATLAS.md` (`300/326` уникальных фото, `418` связей `↔`, слои `STATIC / SEMI-STATIC / TRANSIENT`). Вне scope: интерьеры квартир/подъездов, платные ассеты.
- **Definition of Done:** Blender-first (`PROCESS-077`), экспорт по коллекциям (`PROCESS-078`), `UV0` на 100% мешей и бюджет ≤ `15 000` треуг. на блок (`PROCESS-079`), `UNITY_EXIT_CODE=0`, визуальная проверка свежих рендеров глазами, `sprint_process.py current` → `passed`, чистый Git/CI.

## Результат и решение

### Выполнено

| ID | SP | Итог и польза | Версия / доказательство |
|---|---:|---|---|
| `S7-01` (`PERF-001`) | 3 | Децимация `Sapling`/`CC0` на экспорте, батчинг статики, `Whinarn/UnityMeshSimplifier` (MIT) `LODGroup`, Static Batching, GPU Instancing, очистка `MeshCollider`ов — стабильный FPS в `Berezhki.exe` | `DorogomilovoUnified.blend`, `UnifiedDistrictV41Build.cs`, `Berezhki.exe`, `human_acceptance: approved` |
| `S7-02` (`YARD-010A`) | 3 | Гладкие бронзовые «Балерины» у реального 5-го подъезда (`(-24.8, -8.5)`), собачья площадка (`2.20 м`, калитка на углу к палисаднику с анимацией `LitMotion` вовнутрь), серые ворота `2.08 м` с откатом в тёмно-зелёный короб `2.18 м`, будка `2.38 м`, палисадник (мостик, хосты), мурал с утками/кувшинками и 2 аистами на белом 3-м гараже | Коммиты `5aa0862`, `0d5eb2b`, `ec3c12e`, `human_acceptance: approved` (`02.12.2026`) |
| `S7-03` (`YARD-010B`) | 2 | Терракотово-оранжевый фасад котельной `4с2` + тёмный цоколь `0.35 м` + белое решётчатое окно + вход `PH-006`, пересчёт нормалей наружу и `UV0` на 100 мешах гаражей/котельной (убраны «дыры» в Unity), детская `REF-025`, воркаут `REF-022`, баскетбол `PH-008` (`14 322 / 15 000` треуг.) | Коммит `da7c953`, `Tools/refine_yard010b_blender.py`, `technical_verification: PASS`, `human_acceptance: pending` (`needs_review`) |

### Не выполнено или перенесено

| ID | Причина | Следующее действие |
|---|---|---|
| — (`carryover = 0 SP`) | Все `8 / 8 SP` реализованы и проверены технически; `YARD-010B` ожидает живой прогулки пользователя | Получить `human_acceptance` по `YARD-010B` при следующей проверке `Berezhki.exe` |

## Quality Gate — свежие проверки

| Проверка по scope | Статус | Артефакт / ограничения |
|---|---|---|
| Blender geometry / dimensions / normals | **PASS** | `YARD-010A`: `11 593` + `7 185` треуг. (оба блока ≤ `15 000`); `YARD-010B`: `14 322 / 15 000` треуг.; `recalc_face_normals` на 100 мешах гаражей и `4с2` |
| Материалы, UV, color space и карты | **PASS** | `uv0_missing = []` по всем блокам `YARD-010A` и `YARD-010B`; `157` материалов в `manifest.json` (linear PBR v2) |
| Unity import / оси / метры / ссылки | **PASS** | `UNIFIED_UNITY_EXPORT_PASS {"meshes": 446, "v41": 56, "materials": 157, "h4_height": 30.35}` |
| Windows build | **PASS** | `Builds/DistrictUnifiedV41/Berezhki.exe` (`UNITY_EXIT_CODE=0`, `errors=0`, `UNIFIED_V41_BUILD_PASS 219562855`) |
| Player ground / walls / roof / movement / active URP / кадр | **PASS** | `THIN_COLLIDER_AUDIT` (`lossyScale=(1.00, 1.00, 1.00)` на всех 3 воротах/калитках), `INTERACTIVE_GATES_CONFIGURED count=3`, `WALKABILITY_AUDIT_PASS checked=8 blocked=0` |
| Фиксированные камеры / визуальное сравнение | **PASS** | Просмотрены глазами свежие Blender + Unity QA-кадры (`unity-yard010a-mural.png`, `unity-yard010a-ballerinas.png`, `unity-yard010a-entry-pedestrian.png`, `unity-yard010b-4s2.png`, `unity-yard010b-playgrounds.png`) |
| Process/WIP/backlog/encoding/link checks | **PASS** | `Tools/sprint_process.py current` → `passed`, `node --test Tools/test_github_project_sync.mjs` → `1/1 pass` |
| Человеческая приёмка сходства | **partial** | `PERF-001` и `YARD-010A` — `approved`; `YARD-010B` — `pending` |

## Продуктовые доказательства

- **Blend / FBX / build с SHA-256 (`02.12.2026`):**
  - `ArtSource/Blender/District/DorogomilovoUnified.blend` (`53 288 574` байт, `SHA-256: 47877d2db1a62bc2...`)
  - `Assets/Game/Art/UnifiedV41/DorogomilovoUnifiedV41.fbx` (`53 412 316` байт, `SHA-256: ddd0e86f78152078...`)
  - `Builds/DistrictUnifiedV41/Berezhki.exe` (`672 256` байт, `SHA-256: 0e1b64a3c0eba348...`)
- **Просмотренные screenshots / рендеры:** `unity-yard010a-mural.png`, `unity-yard010a-ballerinas.png`, `unity-yard010a-entry-pedestrian.png`, `unity-yard010b-4s2.png`, `unity-yard010b-playgrounds.png`, `blender-ne-corner-wicket.png`, `blender-heights-entry-gates.png`, `blender-yard010b-4s2.png`, `blender-yard010b-garages.png`, `blender-yard010b-playgrounds.png`.
- **Локальная сцена/ссылка:** `Assets/Game/Scenes/DistrictUnifiedV41.unity`, публичный репозиторий `https://github.com/merkulovid-ux/dorogomilovo`.
- **Известные ограничения:** асфальт/газоны двора и средние гаражи пока без детальных тайловых PBR-текстур (запланировано в `YARD-011` Sprint 8); позиции `REF-025`/`REF-022` имеют статус `estimated_position_prior`.
- **Статусы:** `technical_verification: PASS` / `ai_review: completed` / `human_acceptance: approved (PERF-001, YARD-010A), pending (YARD-010B)` / `release_decision: dev_build_verified` / `measured_effect: walkability_8of8_pass_zero_oversized_colliders`.

## Демонстрация инкремента

| Путь игрока / объект | Сценарий | Свидетельство | Реальная обратная связь / решение |
|---|---|---|---|
| Въезд во двор → ворота → будка → калитка | Подход к воротам, нажатие `E` (откат в короб), проверка высоты ворот (`2.08 м`) и отсутствия невидимых стен | `unity-yard010a-entry-pedestrian.png`, `WALKABILITY_AUDIT_PASS` | Принято пользователем (`02.12.2026`, после фикса `ThinCollider` `100×` и поднятия высот с `1.66` до `2.08–2.38 м`) |
| Палисадник → угол собачьей площадки → беседка | Подход к углу забора (`2.20 м`), открытие калитки `E` вовнутрь | `blender-ne-corner-wicket.png`, `THIN_COLLIDER_AUDIT` | Принято пользователем (`02.12.2026`, после переноса калитки на угол северо-восточной стороны) |
| Поворот к гаражам у 5-го подъезда → Балерины → котельная `4с2` | Осмотр Балерин на углу газона на фоне терракотовой `4с2` с белым решётчатым окном | `unity-yard010a-ballerinas.png`, `unity-yard010b-4s2.png` | Балерины приняты (`02.12.2026`); фасад `4с2` и площадки `YARD-010B` — `pending` |
| Белый 3-й гаражный ряд у собачьей площадки | Осмотр бирюзового мурала, 2 белых аистов, горки и монолитных стен средних гаражей | `unity-yard010a-mural.png` | Мурал и аисты приняты (`02.12.2026`); гаражи без дыр — `pending` |

## Продуктовое web-исследование (`02.12.2026`)

| Источник | Вывод о продукте | Предложение для Game |
|---|---|---|
| Unity 6 URP Architectural Walkthrough Optimization (`unity.com`, `gtstu.com`, проверено `02.12.2026`) | В Unity 6 URP для архитектурных прогулок рекомендуются **GPU Resident Drawer + GPU Occlusion Culling**, **Forward+** (для сцен со множеством уличных фонарей) и нативный **Mesh LOD** вместо глубоких иерархий `LODGroup`, чтобы снизить draw calls и память | В Sprint 8 (`YARD-011` / `ENV-003`) оценить включение GPU Resident Drawer / Forward+ в URP Asset и проверить влияние на FPS в `Berezhki.exe` |
| Unity Physics & `CharacterController` Best Practices (`unity3d.com`, `stackexchange.com`, проверено `02.12.2026`) | Золотое правило прогулок: **никогда не использовать сложные невыпуклые `MeshCollider`ы на движущихся объектах**; использовать простые ориентированные `BoxCollider`ы и отдельные physics-слои для мелкого декора | Подтверждает правильность нашего решения с `ThinCollider` (`BoxCollider`) на 3 анимированных воротах/калитках; в Sprint 8 вынести мелкий декор двора на отдельный слой без коллизий |
| Визуальные библии и перекрёстные графы сцен (MSG / Permanence Layering, проверено `02.12.2026`) | Разделение всех объектов референсных фото на слои `STATIC / SEMI-STATIC (EPOCH) / TRANSIENT` с перекрёстными якорями `↔` предотвращает смешивание эпох и ошибки позиционирования | Уже внедрено в `00_Admin/VISUAL_REFERENCE_ATLAS.md` (`300/326` фото, `418` связей) и закреплено в `AGENTS.md` |

## Stakeholder Panel (AI-аналитика) + Симулированная панель 4 персон

> [!NOTE]
> Ниже приведена **AI-аналитика и симулированная обратная связь** (не реальные интервью и не замена человеческой приёмки).

| Перспектива | Подтверждённое наблюдение / непроверенное | Внешние источники | Влияние на backlog |
|---|---|---|---|
| **Product** | Двор дома №4 впервые читается целиком как единое узнаваемое пространство (ворота, собачья площадка, палисадник, Балерины у 5-го подъезда, терракотовая `4с2`, мурал с аистами, площадки). Не проверено пользователем: `YARD-010B`. | `informicus.ru/items-iid.html` | Переход к `YARD-011` (PBR-текстуры двора/гаражей) и `H4-009` (речной и торцевые фасады) в Sprint 8 |
| **UX / Quality** | Блокировка ходьбы устранена (`WALKABILITY_AUDIT_PASS 8/8`), высоты заборов приведены к реальному росту человека (`2.08–2.20 м`), калитка открывается вовнутрь по `E`. Не проверено: проходимость внутри самой собачьей площадки в автотесте. | Unity `CharacterController` docs | Расширить `WALKABILITY_AUDIT_PASS` в Sprint 8 (`ENV-003`) |
| **Engineering** | `uv0_missing = []` на 100% `YARD-010A/B`, `recalc_face_normals` убрал дыры в гаражах, `THIN_COLLIDER_AUDIT` страхует от `100×` масштаба FBX. | Unity 6 URP GPU Resident Drawer / Forward+ docs | Проверить GPU Resident Drawer / Forward+ в Sprint 8 |
| **Security / Privacy** | Публичный репозиторий `merkulovid-ux/dorogomilovo` проверен по `GIT_TRACKING_POLICY.md`: личные фото (`References/`), `.blend`, `.fbx`, `.exe` не пушатся. | `00_Admin/GIT_TRACKING_POLICY.md` | Сохранить без изменений |
| **Legal / Compliance RF** | Использованы только бесплатные MIT-библиотеки (`UnityMeshSimplifier`, `LitMotion`) и CC0-модели (`Poly Haven`), записаны в `ATTRIBUTIONS.md`. | MIT / CC0 licenses | Сохранить при подборе CC0 PBR-текстур в `YARD-011` |

**Симулированный отзыв 4 ролевых персон *(симулированная обратная связь, Radical Candor)*:**
1. **Екатерина (житель дома №4):** «Балерины у 5-го подъезда, оранжевая котельная `4с2` с белым решётчатым окном, мурал с аистами на белом гараже и нормальная высота заборов — теперь двор действительно похож на наш! Но серый однотонный асфальт и пустые стены средних гаражей бросаются в глаза — нужны живые текстуры и ворота гаражей.»
2. **Алексей (архитектор / 3D-художник):** «Пересчёт нормалей и `UV0` на 100 мешах убрал дыры в гаражах, бюджет `14 322 / 15 000` трисов выдержан. Главный урок — никогда не доверять старым процедурным именам подъездов без сверки с таблицей Атласа.»
3. **Мария (QA `Berezhki.exe`):** «`THIN_COLLIDER_AUDIT` и `WALKABILITY_AUDIT_PASS (8/8)` закрыли риск невидимых стен, `LitMotion` работает плавно. `YARD-010B` ждёт финальной прогулки пользователя.»
4. **Иван (Product Owner / IID):** «Sprint 7 показал силу IID: быстрые живые билды → точечная обратная связь → `8/8 SP` без carryover. На Sprint 8 идём в PBR-текстуры двора и речной фасад дома №4.»

## OmniRoute — советнический review

| Фокус запроса | Реальный ответ / ошибка | Принято / отклонено / исключено | Backlog impact |
|---|---|---|---|
| Проверка Sprint 7 Review / рисков `YARD-010A/B` | `not_run` (локальный сервер `127.0.0.1:20128` отвечает `health: ok`, в бесплатном каталоге `aihorde/koboldcpp` 0 живых текстовых воркеров на момент проверки) | Исключено (недоступность бесплатных воркеров) | Нет |

## Изменения продуктового backlog

| Backlog ID | Адаптация | Приоритет | Статус / критерий |
|---|---|---|---|
| `YARD-011` | Выделена задача на PBR-текстурирование двора (асфальт с разметкой, газон, брусчатка, ворота средних гаражей, кровля `4с2`) | P1 | `todo`, описана в `PBR_BEFORE_SPRINT_8_2026-12-02.md` (`3 SP`) |
| `H4-009` | Приоритизированы речной фасад («Трио-интерьер») и южный/северный торцы по Атласу | P1 | `todo`, описана в `PBR_BEFORE_SPRINT_8_2026-12-02.md` (`3 SP`) |
| `ENV-003` | Добавлены фасад дома №6 («Экономика») и расширение `WALKABILITY_AUDIT_PASS` | P2 | `todo`, описана в `PBR_BEFORE_SPRINT_8_2026-12-02.md` (`2 SP`) |

## Роли и передача
- **Product → аналитик/художник:** переданы цели Sprint 8 (`H4-009`, `YARD-011`, `ENV-003`) с обязательной привязкой к `VISUAL_REFERENCE_ATLAS.md`.
- **Инженер → QA:** передан `Berezhki.exe` (`0e1b64a3...`) с автоаудитами `THIN_COLLIDER_AUDIT` и `WALKABILITY_AUDIT_PASS`.
- **QA → Scrum Master:** подтверждены `technical_verification: PASS` по `8/8 SP` и честный статус `human_acceptance: pending` по `YARD-010B`.
- **Scrum Master → пользователь:** переданы полный Review, Retro, Forecast и PBR для решения по старту Sprint 8 Planning.

## Завершение / checklist

- [x] Done/переносы и SP согласованы с canonical backlog; parent/children не посчитаны дважды.
- [x] Версия и свежесть доказательств проверены (SHA-256); `not_run` (OmniRoute) и `pending` (`YARD-010B` human acceptance) явно видны.
- [x] Панель помечена как AI-аналитика / симулированная обратная связь; реальный feedback пользователя отделён.
- [x] Продуктовые адаптации имеют ID и критерии; отсутствие ответа не означает согласие.
- [x] Review receipt записан в `SPRINT_EVENTS.json`; следующий шаг Retrospective.
