# Sprint 16 — Полный сезонно-суточный цикл (`ADR-0002`): 3D-сугробы и снежные шапки (`SEASON-003`), Дневная Зима по умолчанию + `F9` (`SEASON-002`) и Вечерний профиль + URP Bloom (`SEASON-004`) (`8 SP`)

Статус: Закрыт (`08.12.2026`, `8 / 8 SP` реализованы, `carryover = 0 SP`, `WIP = 0`; `S16-01..S16-03` → `needs_review`; проведены `SPRINT_16_REVIEW.md`, `SPRINT_16_RETROSPECTIVE.md`, `FORECAST_UPDATED_AFTER_SPRINT_16`).

## Зачем — Sprint Goal
**Перевести `DorogomilovoUnity` (`Berezhki.exe`) на полноценную Дневную Зиму по умолчанию (`ADR-0002`, лор «ЯНВАРЬ 2026») с мгновенным переключением сезонов `F9` (`Зима → Весна → Лето`) и времени суток `F10` (`День ↔ Вечер`) без перезагрузки сцены, без дублирования `.blend` и без порчи `.mat` на диске: построить 3D-слой сугробов и снежных шапок `Season_Winter_Snow` (`SEASON-003`), внедрить ортогональные `SeasonProfile` / `TimeOfDayProfile` и `SeasonController` со снежными/весенними картами и пасмурным небом (`SEASON-002`), а также реализовать полный вечерний профиль `TimeOfDayProfile_Evening` с локальными фонарями, подсветкой моста/Radisson и мягким URP Post-Processing Bloom Volume (`SEASON-004`).**

## Таймбокс, capacity и управление рисками
- **Период:** `08.12.2026 – 22.12.2026` (`Europe/Moscow`).
- **Capacity:** **`8 SP`** (возврат к устойчивой консервативной медиане `8.00 SP/цикл` после разового `34 SP` рывка Sprint 15; все карточки `≤ 3 SP` по `PROCESS-076`, stretch `0`).
- **Дисциплина:** `WIP ≤ 1`, единый базис `Tools/courtyard_frame.py` (`PROCESS-085`), `COURTYARD_PROPORTIONS_AUDIT 14/14`, `SEASON_GUARD_AUDIT_PASS` (`batched = 0`, `colliders = 0` на всех `Season_*`), `THIN_COLLIDER_AUDIT 3/3`, `WALKABILITY_AUDIT_PASS 15/15`, `git status` чист по `*.mat`, запуск Unity batchmode строго через `python subprocess.run(..., env=ue.child_environment())`.

## Что — Sprint Backlog (`3` карточки, `8 SP`)

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S16-01 | SEASON-003 | 3 | 3D-слой `Season_Winter_Snow` в `DorogomilovoUnified.blend` (`≤ 15 000` треуг., `UV0` 100%, зазор `Z ≥ +0.02 м`, без `MeshCollider` и `BatchingStatic`): снежные шапки на гаражах (вкл. `A07`, кошачий домик, велонавес `A06`, козырёк `FACE 2`, крышку короба ворот), `4с2`, 4-скатной беседке, будке охраны, козырьках подъездов 1–6, скамейках, авто и навесе Radisson + сугробы-брустверы вдоль бордюров проездов, ворот и мурала `A07` | needs_review |
| S16-02 | SEASON-002 | 3 | `SeasonProfile` (`Winter` [default], `Spring`, `Summer`), `TimeOfDayProfile`, процедурные бесшовные карты в `Assets/Game/Art/Seasons/Textures/` и `SeasonController.cs` (`F9` цикл сезонов + CLI `-season=...`, скрытие/показ `Season_Summer_Foliage` и `Season_Winter_Snow`, runtime-свап `28–32` материалов с нормализацией `mat.name.Replace('_', ' ')` без порчи `.mat`, `OvercastSky.mat` зимой, компактный HUD-индикатор режима) | needs_review |
| S16-03 | SEASON-004 | 2 | `TimeOfDayProfile_Evening` + URP Post-Processing Bloom & Tonemapping Volume + `6–8` локальных URP `Point Light` (тёплые во дворе/у ворот + холодный LED у «Экономики») + 4 вечерних акцента (`202922`/`202434`: зелёный свод и контур моста Б. Хмельницкого, зелёные LED изгороди, фиолетовая арка и золотой купол Radisson, светящийся навес Radisson и циферблат Киевского вокзала) в единой связке `F9 + F10` с `SeasonNightGlowController` | needs_review |

## Definition of Done
- Бэкап `Evidence/Sprint16/before/DorogomilovoUnified_pre_sprint16.blend` (SHA-256), `COURTYARD_PROPORTIONS_AUDIT_PASS checks=14 errors=[]`, `SEASON_GUARD_AUDIT_PASS` (`batched=0, colliders=0`), `EXPORT_UV_AUDIT yard_missing_uv=[]`, `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `THIN_COLLIDER_AUDIT 3/3`, `WALKABILITY_AUDIT_PASS 15/15`), `git status` чист по `*.mat` после QA.
- Парные свежие Unity 6 URP рендеры **Winter Day** (двор, `A07`, ворота, собачья площадка, набережная), **Summer Day** (возврат листвы, исчезновение сугробов и ёлки) и **Winter Evening** (окна + вывеска с Bloom + фонари + зелёный мост и фиолетовый Radisson) проверены глазами.
- Проведены Senior Code Review, `SPRINT_16_REVIEW.md` (с 4 симулированными персонами в чате), `SPRINT_16_RETROSPECTIVE.md`, `FORECAST_UPDATED_AFTER_SPRINT_16`, PBR на Sprint 17, синхронизация GitHub Project #5 и `sprint_process.py current` + `check --next 17` → `passed`.
