# Sprint 21 — Реалистичная погода и освещение под `Intel UHD Graphics`, приёмы Сергея Носкова (`35MM Look`, воздушная перспектива, микродинамика и камерный 3D-звук) и полировка Sprint 20 (`8 SP`)

Статус: Закрыт (`09.12.2026`, `8 / 8 SP` реализовано, `carryover = 0 SP`, `WIP = 0`; `technical_verification: PASS`, `ai_review: PASS_WITH_REMARKS`, `human_acceptance: pending`).

## Зачем — Sprint Goal
**Поднять атмосферу, освещение, погоду и живой звук `Berezhki.exe` на кинематографический уровень в духе Сергея Носкова (*35MM*, *Hail to the Rainbow*) строго в рамках ресурсов ПК пользователя (`Intel(R) UHD Graphics 0x4628`, ~8 ГБ RAM, `PROCESS-091` без GPU-вокселизации APV): внедрить расширенные `Light/Reflection Probes`, сшитую с небом высотную дымку над Москвой-рекой, `SRP Batcher` погодный шейдер снега/мокрого асфальта, 2×2 атлас снежинок и 14-м купол осадков с `FPS Quality Governor`, починить сериализацию URP Post-Processing (`35MM Look`) с тёплыми подъездными акцентами `2500K`, оживить двор вершинным ветром, проводами, поземкой, паром `4с2` и 4-слойным пространственным звуком, а также закрыть 4 минорных замечания Sprint 20 Review.**

## Таймбокс, capacity и управление рисками
- **Период:** `09.12.2026 – 23.12.2026` (`Europe/Moscow`).
- **Capacity:** **`8 SP`** (устойчивая медиана `8.00 SP/цикл`, 4 карточки ≤ `3 SP`, stretch `0`).
- **Дисциплина:** Blender-first для геометрии (`QA-006`), `WIP ≤ 1`, единый экспорт FBX + единая сборка Unity 6 URP (`UNITY_EXIT_CODE=0`), `VIS005_SHADER_COMPILE_PASS`, `VIS007_POSTPROCESS_PASS`, `SEASON_WALL_GUARD_PASS`, `SEASON_GUARD_AUDIT_PASS`, личный визуальный осмотр **Blender + 14 зимних GPU-кадров Unity (12 дневных + 2 вечерних)** + живой DX11 **`SMOKE_QA_PASS`** + **4-ролевой ревью-рой со скиллами на Sprint 21 Review**.

## Что — Sprint Backlog (`4` карточки, `8 SP`)

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S21-01 | QA-006 | 1 | Удаление сиротского `poly[270]` у лавки E4 и ремонт электрощитка/конька снега `4с2` в Blender, приглушение зимней хвои туи `YARD036`, отступ HUD-тоста `82→96`, 1-кадровый прогрев RT + 2 вечерние зимние GPU-камеры и ассерты `VIS-005/007/008` в Smoke QA (`PLAN_AND_RESULT_QA006.md`) | needs_review |
| S21-02 | VIS-005 | 3 | Освещение и погода Unity 6 URP под `Intel UHD Graphics 0x4628` (`LightProbeGroup ~95` + 4 `ReflectionProbes` + blending, `AtmosphericOvercastSky` + `DorogomilovoAtmosphericFog.hlsl`, `DistrictWeatherLit` на горизонталях, 2×2 атлас снежинок + 14-м купол + `SpringDrizzle`, `DorogomilovoQualityGovernor.cs`, `VIS005_SHADER_COMPILE_PASS`) (`PLAN_AND_RESULT_VIS005.md`) | needs_review |
| S21-03 | VIS-007 | 2 | Приёмы Носкова: сшивка `fogColor ↔ скайбокс` (3-плановая воздушная перспектива), 6 нетеневых подъездных ламп `2500K` + `Fake Snow Bounce` light pools, фикс сериализации `DistrictPostProcessProfile.asset` (`AddObjectToAsset`, 5 sub-assets *«35MM Look»*, HDR LUT, `VIS007_POSTPROCESS_PASS`) (`PLAN_AND_RESULT_VIS007.md`) | needs_review |
| S21-04 | VIS-008 | 2 | Приёмы Носкова: `Dorogomilovo/WindFoliage.shader` (ветви деревьев/кустов + катенарные провода, 0 CPU), низовая поземка `WinterGroundSpindrift`, пар из труб `4с2` (`Boiler4s2Steam`), 4 постоянных 3D-аудиослоя в `DistrictAudioController.cs` (гул `4с2`, ветер, скрип калитки, далёкий поезд) (`PLAN_AND_RESULT_VIS008.md`) | needs_review |

## Definition of Done
- Бэкап `.blend` до правок, `COURTYARD_PROPORTIONS_AUDIT_PASS`, `SEASON_WALL_GUARD_PASS unsafe_count=0`, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `VIS005_SHADER_COMPILE_PASS`, `VIS007_POSTPROCESS_PASS`, `WALKABILITY_AUDIT_PASS 24/24`, `UNITY_EXIT_CODE=0`, личный визуальный осмотр свежих рендеров Blender + **14 зимних GPU-кадров Unity (12 день + 2 вечер)** + живой DX11 **`SMOKE_QA_PASS`** с проверкой `atmosphere` (`VIS-005/007/008`), unit-тесты `PASS`, Senior Code Review `APPROVED`, 4-ролевой ревью-рой Sprint 21 Review и 4 персоны в чате.
