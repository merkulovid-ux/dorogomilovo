# Sprint 19 Retrospective (`2026-12-08`)

## 1. Что сработало отлично (Keep)
1. **4-агентный PBR-рой перед Sprint 19 (`00_Admin/PBR_SWARM_BEFORE_SPRINT_19_2026-12-08.md`):**
   - Мгновенно вскрыл причину «исчезнувшей реки» (`45/45` граней `District Water` и `19/19` фонтана имели `normal.z = -1.0`), защитил фонтан пл. Европы, уберёг `F7_RiverBaxter` от коллайдеров (`0` слова `curb` в `ENV003E`), предотвратил мадженту воды (Opaque URP без Depth/Opaque deps) и подсказал `Application.runInBackground = true` для `-qa-smoke`.
2. **Единый сборочный цикл + живой post-build DX11 Smoke QA:**
   - Впервые в проекте собранный `Berezhki.exe` автоматически прошёл 6 сцен/режимов в живом DX11 окне (`19.95 с`, `0` ошибок `player.log`, `3/3` ворот, `6/6` валидных PNG, `winter_vs_summer=21.081`, `winter_vs_evening=51.893`).
3. **Запас по полигонажу:** `ENV-003C` (`4 672` из `12 000`) и `ENV-003E` (`2 138` из `6 000`) вдвое легче бюджета.

## 2. Что пошло не идеально (Radical Candor)
1. **Ошибочное предположение про `MeshRenderer.isVisible` в Unity 6 URP для A/B-замера Umbra:**
   - В первом прогоне `QA-005` (`visibleWithOcclusion == visibleWithoutOcclusion == 125`), потому что `MeshRenderer.isVisible` учитывает shadow-камеры `Directional Light` (4 каскада) и `ReflectionProbes`, а не только Main Camera PVS.
   - **Исправлено честно:** в `QA-005` проверяются `cameraUseOcclusionCulling == true`, `occlusionAreaCount >= 1`, `0` ошибок Umbra в `player.log` и кросс-чек `umbra_data_size > 0` (`1 062 980` байт) в `import-result.txt`.
2. **Касание HUD-тоста с верхней полосой на `1280×720`:**
   - Поймано глазами на первом живом DX11 скриншоте `01-f1-winter-day.png` (`y=16` касался правого края `SeasonController` на ширине `1280px`) → исправлено на `y=82` и подтверждено повторным скриншотом.
3. **Визуальный долг старых пилонов моста Б. Хмельницкого (`Landmark :: Khmelnytsky Pylon*`):**
   - На `unity-s19-embankment-winter.png` чётко видно, что старые пилоны Sprint 6 стоят посреди русла по неверной диагонали bbox `District Gold`. **Закрываем прицельно в Sprint 20 (`ENV-003D`)!**

## 3. Улучшения на Sprint 20 (Action Items)
1. После каждой сборки `Berezhki.exe` начиная со Sprint 20 **обязательно** прогонять `python -X utf8 Tools/run_berezhki_smoke_qa.py` как стандартный пост-билдовый гейт.
2. Запустить 4-агентный PBR-рой перед Sprint 20 (`H4-010C` `3 SP` + `ENV-003D` `3 SP` + `PLAY-074` `2 SP` = `8 SP`).
