# PBR перед Sprint 16 — Example Mapping (`08.12.2026`)

Подготовлен после закрытия Sprint 15 (`34 / 34 SP`, `carryover = 0 SP`, 11-й спринт подряд без переносов). Цель Sprint 16 — вернуться к устойчивой консервативной capacity **`8 SP`** и перевести проект на полноценную **Дневную Зиму по умолчанию с переключением `F9` (Зима / Весна / Лето)** по принятому `ADR-0002`, опираясь на уже готовый в Sprint 14–15 фундамент (`122` сезонных узла: `121` `Season_Summer_Foliage` + `1` `Season_Winter_Snow` новогодняя ёлка у Киевского вокзала, `0` белых парусов на берёзах, готовый `SeasonNightGlowController` на `F10`).

## Рекомендуемый состав Sprint 16 (`8 SP`, все карточки `≤ 3 SP` по `PROCESS-076`)

| Приоритет | ID | SP | Суть | Статус готовности (DoR) |
|---|---|---:|---|---|
| 1 | `SEASON-002` | 3 | Runtime `SeasonController` (`F9` переключение `Winter_Day` [по умолчанию] → `Spring` → `Summer`, CLI `-season=winter|spring|summer`), скрытие/показ `Season_Summer_Foliage` (`121` узел) и `Season_Winter_Snow`, перекраска газонов/земли/неба через runtime-инстансы материалов (0 порчи `.mat` на диске) и нормализация `mat.name.Replace('_', ' ')` | **Ready** (`ADR-0002`, `SEASON-001` done, `VIS-004` done) |
| 2 | `SEASON-003` | 3 | Геометрия зимнего слоя `Season_Winter_Snow` в `DorogomilovoUnified.blend`: 3D-сугробы вдоль бордюров двора и проездов, снежные шапки на гаражах, котельной `4с2`, беседке собачьей площадки, козырьках подъездов и навесе Radisson (`≤ 12 000` треуг., `UV0` 100%, зазор `Z ≥ +0.02 м` без z-fighting, `batched=0`, `colliders=0`, сохраняя `WALKABILITY 15/15`) | **Ready** (4K-видео `UserVideo20261204`, `SEASON_GUARD_AUDIT` активен) |
| 3 (Вариант A) | `YARD-030` | 2 | Финальная доводка котельной `4с2` (бетонный приямок, многоствольное деревце вместо старого икосаэдра у кошачьего домика, трубы/дефлекторы кровли) | **Ready** (`UserVideo20261204/202434`) |
| 3 (Вариант B) | `SEASON-004` | 2 | `TimeOfDayProfile_Evening` + URP Post-Processing Bloom Volume (связка `SeasonNightGlowController` `F10` с `SeasonController` `F9` для живого вечернего ореола вывесок и фонарей по `182941` / `202922`) | **Ready** (`SEASON-005` готов) |

## Example Mapping (правила, примеры и открытые вопросы)

- 🔵 **SEASON-002-R01:** Стартовый пресет `Berezhki.exe` — `Winter_Day` (`Season_Summer_Foliage` скрыты, `Season_Winter_Snow` включены, зимний свет/туман, снежные газоны). Нажатие `F9` циклически переключает `Winter → Spring → Summer`.
- 🔵 **SEASON-002-R02:** Никаких правок `.mat` на диске; нормализация имён материалов `mat.name.Replace('_', ' ')`; `SeasonNightGlowController` (`F10`) сохраняет совместимость во всех 3 сезонах.
- 🟢 **SEASON-002-E01:** Парные QA-рендеры `unity-season002-winter.png` и `unity-season002-summer.png` показывают голые берёзы без белых парусов + новогоднюю ёлку зимой и зелёную листву/цветники без ёлки летом; `git status` чист по `*.mat`.
- 🔵 **SEASON-003-R01:** Все новые снежные меши именуются с префиксом `Season_Winter_Snow :: `, не попадают в `BatchingStatic` и не получают `MeshCollider` (`SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS 15/15`).
- 🔴 **S16-Q01 (вопрос к пользователю перед Sprint 16 Planning):** На оставшиеся `2 SP` в Sprint 16 берём **Вариант A (`SEASON-004` — Вечерняя Зима + URP Bloom к `F10`)** чтобы сразу закрыть весь сезонно-суточный цикл `F9 + F10`, или **Вариант B (`YARD-030` — доводка котельной `4с2` и замена икосаэдра у кошачьего домика)**?
