# Sprint 19 Review — Геодезия набережной, берега Москвы-реки, 6-полосная Бережковская и живой DX11 Smoke QA (`2026-12-08`)

## 1. Итоги обязательств (Committed `8 SP`, Implemented `8 SP`, Carryover `0 SP`)
- **Период:** `2026-12-08` (15-й подряд спринт с `carryover = 0 SP`!)
- **Исходный бэкап `.blend`:** `Evidence/Sprint19/before/DorogomilovoUnified_pre_sprint19.blend` (`SHA-256: CC02E6B1C96ABC8DDE22F8747967180DE90E63D4EE2F620FF7254E318B71C16B`)
- **Итоговый `.blend`:** `ArtSource/Blender/District/DorogomilovoUnified.blend` (`SHA-256: 2AE2A3979EED8B17A71CA1E70D74BC6B03CCF2275CE788981EFA8B0C42EC7181`)
- **Итоговый билд:** `Builds/DistrictUnifiedV41/Berezhki.exe` (`313 869 235` байт, `0` ошибок, `UNITY_EXIT_CODE=0`)

| Sprint ID | Backlog ID | SP | Technical Verification | AI Review | Human Acceptance | Release Decision |
|---|---|---:|---|---|---|---|
| `S19-01` | `REF-068` | 1 | **PASS** (`18` SI-записей `embankment.*`, `dimension_library.py` → `524` записи `units_valid: true`, `EMBANKMENT_PROFILE_SURVEY.md`) | PASS | `n/a` (`done`, геодезическая документация) | `verified` |
| `S19-02` | `ENV-003C` | 3 | **PASS** (`4 672` треуг. `≤ 12 000`, `Z_water=-3.80 м`, `19` треуг. фонтана пл. Европы развёрнуты вверх, legacy-частокол вычищен, Opaque URP `Dorogomilovo/MoscowRiverWater.shader`, 3-й `ReflectionProbe — Moscow River`, `WALKABILITY 24/24`, `SEASON_GUARD 128/0/0`) | PASS (зимний и летний рендеры набережной осмотрены глазами) | `pending` (`needs_review`) | `dev_build_verified` |
| `S19-03` | `ENV-003E` | 2 | **PASS** (`2 138` треуг. `≤ 6 000`, `59` старых граней разметки удалены, 0 слова `curb`, 6 полос + полоса «А» + 2 «зебры» + 2 Г-светофора + 10 делиниаторов + 2 OSM-остановки + `Season_Winter_Snow`, `WALKABILITY 24/24`) | PASS (`unity-s19-roadway-winter.png` осмотрен глазами) | `pending` (`needs_review`) | `dev_build_verified` |
| `S19-04` | `QA-005` | 2 | **PASS** (`test_run_berezhki_smoke_qa.py` `3/3 OK` + живой DX11 прогон **`SMOKE_QA_PASS exit=0 dur=19.95s shots=6/6 gates=3 diffs={'winter_vs_summer': 21.081, 'winter_vs_evening': 51.893}`**, `0` ошибок `player.log`, `0.0` мадженты, все 6 живых PNG осмотрены глазами) | PASS (Senior Code Review APPROVED) | `n/a` (`done`, автоматический QA-инструмент) | `verified` |

## 2. Инструментальные гейты и Senior Code Review
- `Tools/dimension_library.py`: `records=524, units_valid=true, warnings=[]`
- `COURTYARD_PROPORTIONS_AUDIT_PASS checks=16 errors=[]`
- `EXPORT_MATERIAL_AUDIT_PASS fallback_assigned=0`
- `VIS004_BARK_SAIL_PRUNED remaining=0`, `EXPORT_UV_AUDIT yard_missing_uv=[]`
- `SEASON_GUARD_AUDIT_PASS seasonal_nodes=128 batched=0 colliders=0`
- `THIN_COLLIDER_AUDIT`: `3/3`, `WALKABILITY_AUDIT_PASS checked=24 blocked=0`
- `PERF002_UMBRA_BAKE`: `ok=True`, `occAssetBytes=1062980`, `occluders=23`, `occludees=464`, `lod_groups=163`, `light_probes=40`, `reflection_probes=3`, `ground_cull_back=PASS`
- **Post-build live DX11 Smoke QA (`Tools/run_berezhki_smoke_qa.py`):** **`SMOKE_QA_PASS`**, `exit=0`, `dur=19.95s`, `0` ошибок `player.log`, `6/6` PNG (`1280×720`, `magenta_ratio=0.0`), `3/3` ворот (`4.18 м`, `90.0°`, `90.0°`), `winter_vs_summer=21.081`, `winter_vs_evening=51.893`, квитанция `Evidence/SmokeQA/qa-smoke-receipt.json`.
- **Senior Code Review:** `py_compile` = `0` ошибок (6 Python-файлов), C# + HLSL компиляция Unity 6 = `0` ошибок, `test_run_berezhki_smoke_qa.py` = `3/3 PASS`, `test_github_project_sync.mjs` = `1/1 PASS`, `Blocker = 0`, `Major = 0`. Вердикт: **APPROVED**.
- **OmniRoute:** `not_run` (TLS-прокси хоста на внешнем AI Horde; обход SSL запрещён).

## 3. Симулированный Sprint Review — обратная связь 4 персон *(явно промаркировано как СИМУЛИРОВАННАЯ)*
- **Екатерина (местная жительница, симулировано):** *«Вот это настоящая Бережковская набережная! Прошла глазами по рендерам: сплошной гранитный парапет со снежной шапкой, живая река с рябью, полоса „А“ и жёлто-белая зебра со светофорами. Но на мосту вдали сразу бросаются в глаза старые серые башни-пилоны прямо в реке — в следующем спринте (`ENV-003D`) обязательно нужно поставить нормальный мост Б. Хмельницкого!»*
- **Алексей (архитектор-реставратор, симулировано):** *«Высотный профиль `REF-068` (`Z_water=-3.80 м`, 2 яруса Саввинской `Z_lower=-2.85 м` с чугунной овальной решёткой и сходами, сплошной гранит на Бережковской) выполнен с уважением к 1937-му московскому граниту. Очень правильно, что убрали ошибочный частокол и не тронули фонтан на пл. Европы.»*
- **Мария (Unity Tech Artist / Performance, симулировано):** *«Opaque URP-шейдер `Dorogomilovo/MoscowRiverWater` без Depth/Opaque texture сработал безупречно: 0 мадженты в обоих ассетах, зимний и летний тон реки различаются, `4 672` + `2 138` треуг. — почти вдвое легче бюджета! Отдельно радует живой DX11 Smoke QA за 20 секунд, который теперь поймает любую поломку шейдера, сезона или ворот автоматически.»*
- **Иван (Product Owner / QA, симулировано):** *«15-й спринт подряд без carryover (`8/8 SP`), и наконец-то закрыт `QA-005` — теперь каждый следующий спринт подтверждается живым запуском `Berezhki.exe`. В Sprint 20 логично взять `H4-010C` (верх речного фасада д. №4, `3 SP`) + `ENV-003D` (мост Б. Хмельницкого, фикс его пилонов, Киевский вокзал и Radisson, `3 SP`) + `PLAY-074` (удобный HUD `H/Tab`, компас/зона, look-aware ворота, `F12` скриншот, `2 SP`) = `8 SP`!»*
