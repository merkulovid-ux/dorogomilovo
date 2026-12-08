# Sprint 18 — Северный периметр, верхний дворовой фасад дома №4 и оптимизация URP (`8 SP`)

Статус: Закрыт (`08.12.2026`, `8 / 8 SP` реализованы, `carryover = 0 SP`, `WIP = 0`; `S18-01..S18-03` → `needs_review`; проведены `SPRINT_18_REVIEW.md`, `SPRINT_18_RETROSPECTIVE.md`, `FORECAST_UPDATED_AFTER_SPRINT_18`).

## Зачем — Sprint Goal
**Очистить северный периметр, северный торец дома №4, корпус `2А` и ротонду от legacy-артефактов (`YARD-022`), привести верхние этажи дворового фасада дома №4 к аутентичной 8-этажной схеме с 2-ярусными пожарными галереями, тёмными пристенными лестницами, вариативными балконами, техчердаком и ступенчатыми лифтовыми надстройками (`H4-010D`), а также довести техническую чистоту и производительность URP-сборки `Berezhki.exe` до `fallback_assigned = 0`, снятия избыточного `_Cull = 0` с земли, запечённого Umbra `StaticOcclusionCulling.Compute()`, distance-culling `LODGroup` для всей сезонной листвы и калибровки Probes (`PERF-002`).**

## Таймбокс, capacity и управление рисками
- **Период:** `08.12.2026 – 22.12.2026` (`Europe/Moscow`).
- **Capacity:** **`8 SP`** (устойчивая медиана `8.00 SP/цикл`, 13 спринтов подряд `carryover = 0 SP`, все карточки `≤ 3 SP`, stretch `0`).
- **Дисциплина:** `WIP ≤ 1`, единый экспорт FBX + единая сборка Unity 6 URP (`7.71 GB RAM`), `verify_apertures 342/342`, `COURTYARD_PROPORTIONS_AUDIT_PASS 15/15`, `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS checked=23 blocked=0`, `umbraDataSize > 0`, `lod_groups >= 163`, `ground_cull_back = PASS`.

## Что — Sprint Backlog (`3` карточки, `8 SP`)

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S18-01 | YARD-022 | 2 | Удаление паразитных 1.80-м стен (`YARD010B` + `House4 courtyard`), чистка 131-гранного правого 2F балкона северного торца (`+` стекло/отлив, `2+1` AC, СВ-стык), удаление конуса-дубля туи у Балерин (`YARD017`, без касания `YARD036`), срез `0.73 м` оверлапа газона `YARD017`, перекалибровка `2А` (песочный кирпич, 5×10 замкнутых 6-гранных клиньев руста, бордовые переплёты, дентикулы, 3 наличника, ЮВ-водосток), тёмно-серая бетонная ротонда (`Z=0..1.25` цоколь, жалюзи, конический карниз) и тёмно-синий западный забор `D=36.89` до `YARD035` (`PLAN_AND_RESULT_YARD022.md`) | needs_review |
| S18-02 | H4-010D | 3 | Верхний дворовой фасад дома №4 (`2–8 эт.`): удаление 2 ярких до-земли лестниц и 4 серых коробов балконов, 4 тёмные пристенные лестницы `Z>=4.45`, 2-ярусные пожарные галереи 7–8 эт., 5 верхних щелевых окон, 4 обновлённых балконных стека (тонкие белые плиты, графит/коричневые экраны, боковые решётки, холодное остекление, козырьки 8F), техчердак с продухами и 6 ступенчатых лифтовых надстроек, 7 дворовых водостоков (строго вне `V41`, `342/342` луча, `≤ 12 000` треуг., `PLAN_AND_RESULT_H4010D.md`) | needs_review |
| S18-03 | PERF-002 | 3 | Ликвидация всех 14 fallback-материалов (`Archive` для `Playground mapped extent` + удаление 13 пустых слотов `None`, hard gate экспортёра `fallback_assigned=0`), разворот инвертированных нормалей земли (`down==0 && up>0`) и снятие `_Cull=0` с видимых наземных материалов, безопасный Umbra `StaticOcclusionCulling.Compute()` (`OcclusionArea`, `OccluderStatic`/`OccludeeStatic`, `umbraDataSize > 0`), distance-culling `LODGroup` на всех `122` узлах `Season_Summer_Foliage` (`lod_groups >= 163`), `District LightProbeGroup` и тюнинг `2 ReflectionProbes` (`PLAN_AND_RESULT_PERF002.md`) | needs_review |

## Definition of Done
- Бэкап `Evidence/Sprint18/before/DorogomilovoUnified_pre_sprint18.blend` (`SHA-256: A4D389406D3733C06D26C5277A5A6ADBAFD0704FA9D599BFA700F69D94853C2C`), `verify_apertures 342/342`, `COURTYARD_PROPORTIONS_AUDIT_PASS 15/15`, `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `THIN_COLLIDER_AUDIT 3/3`, `WALKABILITY_AUDIT_PASS checked=23 blocked=0`, `umbraDataSize > 0`, `lod_groups >= 163`, `ground_cull_back = PASS`, `Berezhki.exe` (`UNITY_EXIT_CODE=0`), визуальный осмотр свежих PNG глазами, Senior Code Review PASS, закрытие Sprint 18 (Review + 4 симулированные персоны в чате, Retro, Forecast, GitHub Project #5 sync, squash-коммит) и запуск 4-агентного PBR-роя перед Sprint 19.
