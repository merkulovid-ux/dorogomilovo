# Sprint 22 Retrospective — Победа авто-гейтов, честная диагностика `11.9 FPS` на iGPU и план Sprint 23

Дата: `09.12.2026` (`Europe/Moscow`)  
Участники: Scrum Master + 4-ролевой ревью-рой Sprint 22.

## 1. Что сработало отлично (Keep)
- **Авто-гейт `vis006_wall_weathering_inactive` в `run_berezhki_smoke_qa.py`:** мгновенно поймал скрытый системный баг, что `ReconstructionPbrTransfer.ApplyConstant()` внутри себя перезаписывал `mat.shader` обратно в `URP/Lit`. После перестановки 3 строк все `54` кастомных материала (`21 WallWeatheringLit` + `18 DistrictWeatherLit` + `15 WindFoliage`) реально заработали на GPU!
- **Телеметрия `smoothedFps` в `smoke-result.json`:** честно вскрыла `11.9 FPS` на `Intel UHD Graphics 0x4628` и позволила 4-ролевому ревью-рою мгновенно найти точные причины (4 каскада 2K-теней + `MSAA 2x` + `Bloom HQ` + 12 хэшей/пиксель в `WallWeatheringLit`).
- **Read-only инспекция `.blend` на PBR-22:** на 100% вылечила вывернутые нормали конька снега `4с2` (`VIS006_4S2_SNOW_NORMALS_PASS`).

## 2. Что пошло не так (Radical Candor)
- **Сброс `mat.shader` внутри `ApplyConstant()`:** потратил один лишний цикл сборки Unity (~14 мин). Теперь закрепляем правило: в `UnifiedDistrictV41Build.cs` всегда назначать кастомный `mat.shader` **после** `ApplyConstant()`, и иметь runtime-ассерт на каждый кастомный шейдер.
- **Просадка FPS до `11.9` на `Intel UHD 0x4628`:** включение `Bloom HQ` + `ShadowCaster` на `WindFoliage` + 12 хэшей/пиксель в `WallWeatheringLit` поверх 4-каскадных 2K-теней и `MSAA 2x` перегрузило встроенный GPU.
- **2F тарелка и водостоки в `H4-010C`:** `find_safe_s` проверял только окна, но не `balcony_bays`, а тарелка ставилась без `find_safe_s`; плюс скамейка у подъезда 5 клиппила спинкой в выступающий цоколь.

## 3. План действий на Sprint 23 (`8 SP`)
1. **`PERF-003` (`3 SP` — Оптимизация `11.9 → 30+ FPS` на `Intel UHD Graphics 0x4628`):** перевести URP-профиль на `2 каскада / 1024px / Low PCF / shadowDistance 48 / MSAA Off / Bloom HQ=false`; заменить 3× `WNoise2D` (12 хэшей/пиксель) в `WallWeatheringLit` на 1 выборку тайловой RGB-карты шума (заодно убрать «шторы» на `4с2` + добавить direct specular от `AdditionalLights` на мокрый асфальт); настроить авто-старт `QualityGovernor` на `Intel UHD/Iris` с `Tier 1 (0.85)` и нижний тир `0.72`; починить `OccluderStatic` для `culledByUmbraCount > 0`.
2. **`H4-010C-FIX` (`2 SP`):** вынести спутниковую тарелку 2F из окна на простенок (`find_safe_s`), привязать 2F короба к реальным окнам, исключить водостоки внутри `balcony_bays`, сомкнуть пилоны с балконами без щелей и добавить камеру СВ-угла.
3. **`VIS-010` (`3 SP` — Полировка двора и пл. Европы):** выдвинуть скамейку у подъезда 5 на `+0.22 м` от цоколя (убрать клиппинг спинки), добавить тёплый HDR-emissive плафонов пл. Европы (`2500K`) + direct specular на мокром асфальте, `_PlinthBaseY` в `WallWeatheringLit`, 3-ю октаву зерна в `DistrictWeatherLit` и контрольный кадр читаемого пара `4с2`.
