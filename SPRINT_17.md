# Sprint 17 — Живой двор, графика SSAO/снег, маршрутный тур `F1–F8` и звук (`8 SP`)

Статус: Закрыт (`08.12.2026`, `8 / 8 SP` реализованы, `carryover = 0 SP`, `WIP = 0`; `S17-01..S17-04` → `needs_review`; проведены `SPRINT_17_REVIEW.md`, `SPRINT_17_RETROSPECTIVE.md`, `FORECAST_UPDATED_AFTER_SPRINT_17`).

## Зачем — Sprint Goal
**Закрыть главный визуальный долг центра двора (архитектурная доводка котельной `4с2` + опорный барабан-подкупольник Radisson — `YARD-030`) и радикально поднять качество живой прогулки в `Berezhki.exe`: подключить 4-каскадные мягкие тени `2048px`, `4x MSAA`, `ScreenSpaceAmbientOcclusion` и падающий зимний снег (`VIS-002`), устранить наложение HUD и открыть 8 проверенных маршрутных телепортов `F1–F8` со шпаргалкой `Tab` (`PLAY-073`), а также оживить сцену процедурным 2-зонным эмбиентом, сезонными шагами по снегу/асфальту и 3D-звуком ворот/калиток с клавишей `M` (`AUDIO-001`).**

## Таймбокс, capacity и управление рисками
- **Период:** `08.12.2026 – 22.12.2026` (`Europe/Moscow`).
- **Capacity:** **`8 SP`** (консервативная медиана, `4` карточки по `2 SP`, stretch `0`).
- **Дисциплина:** `WIP ≤ 1`, `Tools/courtyard_frame.py`, `COURTYARD_PROPORTIONS_AUDIT 14/14`, `SEASON_GUARD_AUDIT_PASS`, `THIN_COLLIDER_AUDIT 3/3`, `WALKABILITY_AUDIT_PASS` (расширен с `15` до **`23`** точек с учётом всех 8 телепортов `F1–F8`!), синхронный запуск Unity через `subprocess.run`.

## Что — Sprint Backlog (`4` карточки, `8 SP`)

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S17-01 | YARD-030 | 2 | Доводка котельной `4с2` (`≤ 5 000` треуг., `UV0` 100%): светлая тёплая охра стен, цоколь `0.60 м` вровень с окном, матовые белые стеклоблоки с вентпросветом + белая решётка `9×5`, двускатный козырёк `PH-006` + табличка, серый электрошкаф у СВ-угла, замена старых икосфер на многоствольное деревце + бетонный приямок, кровельные дефлекторы выше `Z=3.61 м` + опорный барабан-подкупольник Radisson (`S=137, D=28`) | needs_review |
| S17-02 | VIS-002 | 2 | Апгрейд URP-графики (`DistrictURP.asset` / `DistrictRenderer.asset`): `2048px` тени, `4` каскада, `ShadowDistance = 80`, `SoftShadows`, `RequireDepthTexture = 1`, `4x MSAA`, встроенный `ScreenSpaceAmbientOcclusion` (SSAO) + падающий зимний снег (`ParticleSystem` вокруг игрока, авто-управление через `SeasonController` строго в `Winter`) | needs_review |
| S17-03 | PLAY-073 | 2 | 8 маршрутных телепортов `F1–F8` (`WalkWaypoint[8]`, 100% проходят `WALKABILITY_AUDIT`), устранение наложения HUD (`SeasonController` vs `ReconstructionWalk`), компактная шпаргалка клавиш по `Tab`, удаление мёртвых `F3–F6` и устаревшей нижней строки (0 конфликтов с `F9`/`F10`/`E`/`M`) | needs_review |
| S17-04 | AUDIO-001 | 2 | Живой процедурный звуковой слой (`DistrictAudioController.cs`, `AudioClip.Create` PCM, 0 платных ассетов/тяжёлых файлов, 100% batchmode-safe): 2-зонный кроссфейд эмбиент (двор ↔ набережная + приглушение вечером), сезонные шаги (хруст снега зимой vs асфальт/трава/дерево летом), 3D-звук `InteractiveGate.Toggle()`, клавиша `M` (mute/unmute + статус в HUD) | needs_review |

## Definition of Done
- Бэкап `Evidence/Sprint17/before/DorogomilovoUnified_pre_sprint17.blend`, `COURTYARD_PROPORTIONS_AUDIT_PASS 14/14`, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `THIN_COLLIDER_AUDIT 3/3`, `WALKABILITY_AUDIT_PASS` (вкл. все 8 точек `F1–F8`), `Berezhki.exe` (`UNITY_EXIT_CODE=0`), свежие рендеры `4с2` (Winter + Summer), Radisson с подкупольником, SSAO/теней/снега осмотрены глазами, Senior Code Review PASS, закрытие Спринта 17 и запуск 4-агентного PBR-роя перед Sprint 18.
