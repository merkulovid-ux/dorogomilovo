# Sprint 22 — Приёмы Сергея Носкова (`VIS-006` износ/слякоть цоколей/микродетали), речной фасад дома №4 (`H4-010C`) и полировка 7 замечаний ревью Sprint 21 (`VIS-009`) (`8 SP`)

Статус: Закрыт (`09.12.2026`, `8 / 8 SP` реализовано, `carryover = 0 SP`, `WIP = 0`; `technical_verification: PASS_WITH_WARNINGS`, `ai_review: CONCERNS_FOR_SPRINT23`, `human_acceptance: pending`).

## Зачем — Sprint Goal
**Довести визуальную достоверность, производительность и архитектурную полноту `Berezhki.exe` до цельного уровня: полностью закрыть 7 инженерно-художественных замечаний ревью-роя Sprint 21 (`VIS-009`: 100% SRP Batcher CBUFFER, `LiftGammaGain` против `crushed blacks`, 35MM Bloom, тёплые `2500K` фонари пл. Европы, `ShadowCaster` в `WindFoliage`, пар точно из дефлектора `4с2` с fade-in/out, очистка 3D-аудио и `smoothedFps`), внедрить приёмы Сергея Носкова №1 и №7 (`VIS-006`: `WallWeatheringLit` слякоть цоколей `0.0–0.45 м` и Macro Dirt, контраст Roughness, колеи шин/тропинки/потёртые таблички + фикс нормалей конька `4с2` и копланарных стоек скамеек E4/E5) и завершить 2–8 этажи речного фасада дома №4 (`H4-010C`: пилоны `1|2–3|4`, контрастные балконы, карниз над `Roofline LED`, 7 водостоков на простенках, тарелка 2F и кондиционеры).**

## Таймбокс, capacity и управление рисками
- **Период:** `09.12.2026 – 23.12.2026` (`Europe/Moscow`).
- **Capacity:** **`8 SP`** (устойчивая медиана `8.00 SP/цикл`, 3 карточки ≤ `3 SP`, stretch `0`).
- **Дисциплина:** Blender-first (`PROCESS-077`), `WIP ≤ 1`, синхронный запуск Unity через `Start-Process -Wait -PassThru` (без `-nographics`), `VIS005_SHADER_COMPILE_PASS shaders=6`, `VIS007_POSTPROCESS_PASS components=6`, `SEASON_WALL_GUARD_PASS unsafe_count=0`, `H4-010C <= 12 000 tris`, личный визуальный осмотр **17 зимних GPU-кадров Unity** + живой DX11 **`SMOKE_QA_PASS`** + **4-ролевой ревью-рой Sprint 22 Review** + обновление `00_Admin/CODEX_HANDOFF.md`.

## Что — Sprint Backlog (`3` карточки, `8 SP`)

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S22-01 | VIS-009 | 2 | 100% SRP Batcher CBUFFER в `DistrictWeatherLit` + 2-я октава шума + `_AlbedoFloor` асфальта; `LiftGammaGain` + 35MM Bloom (`highQualityFiltering=1`) + 3 тёплых `2500K` фонаря пл. Европы; `ShadowCaster` в `WindFoliage`; `colorOverLifetime` + точный дефлектор для `Boiler4s2Steam`; `OnDestroy` очистка и летний баланс `DistrictAudioController`; стартовый `currentTier` + `smoothedFps` в `smoke-result.json` (`PLAN_AND_RESULT_VIS009.md`) | needs_review |
| S22-02 | VIS-006 | 3 | Шейдер `Dorogomilovo/WallWeatheringLit` (слякоть цоколей `0.0–0.45 м`, Macro Dirt, потёки, `SEASON_WALL_GUARD_PASS unsafe_count=0`), физический контраст `Smoothness` (`0.15 / 0.62 / 0.88`), колеи шин/тропинки/потёртые таблички + фикс вывернутых нормалей конька `4с2` и осколков/стоек скамеек E4/E5 в Blender (`PLAN_AND_RESULT_VIS006.md`) | needs_review |
| S22-03 | H4-010C | 3 | Речной фасад дома №4 (2–8 эт., `<= 12 000` треуг.): сквозные кирпичные пилоны 1-2-3-4, контрастные балконы (`Balcony Cold Glass`), замена `Corner blue parapet`, карниз над `Roofline LED` + продухи, 7 водостоков на простенках (`0` попаданий в окна), 2F решётки/тарелка, 26 кондиционеров + 2 речных GPU QA-ракурса (`PLAN_AND_RESULT_H4010C.md`) | needs_review |

## Definition of Done
- Бэкап `Evidence/Sprint22/before/DorogomilovoUnified_pre_sprint22.blend` до правок, `COURTYARD_PROPORTIONS_AUDIT_PASS`, `VIS005_SHADER_COMPILE_PASS shaders=6`, `VIS007_POSTPROCESS_PASS components=6`, `SEASON_WALL_GUARD_PASS unsafe_count=0`, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS 24/24`, `UNITY_BUILD_EXIT=0`, `PBR20_WINTER_QA_CAPTURE_PASS count=17`, личный визуальный осмотр ключевых кадров + живой DX11 **`SMOKE_QA_PASS`** (`0` ошибок `player.log`, `smoothedFps`, `wallWeatheringActive`, `hasLiftGammaGain`), unit-тесты `OK`, 4-ролевой ревью-рой Sprint 22 Review и 4 персоны в чате, актуализация `00_Admin/CODEX_HANDOFF.md`.
