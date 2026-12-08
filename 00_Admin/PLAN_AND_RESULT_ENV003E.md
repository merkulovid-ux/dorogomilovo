# PLAN_AND_RESULT — `ENV-003E` (Sprint 19, `S19-03`, `2 SP`)

## Цель
Привести поперечный профиль проезжей части и придорожной полосы Бережковской набережной к реальным 2025–2026 панорамам: закрыть провалы грунта/тротуара/ПЧ, проложить 6-полосную разметку с полосой «А» и 2 «зебрами», буферный газон с вентшахтой и люками, 2 Г-светофора со знаками и делиниаторами, а также 2 реальных OSM-павильона автобусной остановки «Московский транспорт» с прозрачным стеклом и сезонной снежной шапкой.

## RACI и роли
- **Responsible (R):** Urban Roadway 3D Artist
- **Accountable (A):** Scrum Master / QA Lead
- **Consulted (C):** PBR19 Roadway Engineer (`ENV-003E`), Senior Code Reviewer
- **Informed (I):** Пользователь (`human_acceptance: pending`)

## План действий
1. Создать `Tools/build_sprint19_env003e_roadway_blender.py` (`≤ 6 000` треуг., `100% UV0`, **запрещено слово `curb`** в именах мешей, защита радиуса `≥ 2.5 м` вокруг `F7_RiverBaxter (18.0, -21.5)`):
   - сгенерировать карты знаков и гранитной плитки (`ENV003E_Sign_519.png`, `ENV003E_Sign_RoadAtlas.png`, `ENV003E_BusStop_Sign.png`, `ENV003E_Bridge_GranitePaving*.png`);
   - очистить legacy `District Markings` в коридоре `S ∈ [-25, 165], D ∈ [-68, -41]`;
   - построить 4 чистых меша с жёстким Z-стеком (`0.068` плитка/тротуар-инфилл, `0.070` 6-полосная ПЧ, `0.072` буферный газон, `0.088` разметка):
     * `ENV003E :: Roadway, Markings & Bridge Paving` (6 полос, двойная сплошная, пунктир, полосы «А» с 4 3D-литерами, 2 бело-жёлтые «зебры`, гранитная плитка подхода к мосту);
     * `ENV003E :: Buffer Lawn, Borders & Utilities` (2 секции газона с проездом `S=90.5..97.1`, гранитные борта, зелёная вентшахта, 4 зелёных люка, инфилл тротуара);
     * `ENV003E :: Traffic Signals, Signs & Delineators` (2 Г-светофора + 2 пеш. стойки + 3-знаковая опора моста + 2 знака `5.14`/`3.27` + 10 делиниаторов);
     * `ENV003E :: Bus Stop Pavilions` + `ENV003E :: Bus Stop Glass` (`Alpha = 0.28`) + `Season_Winter_Snow :: ENV003E :: Bus Stop Roof Snow Cap` (2 реальных OSM-павильона на `S=157.1, D=-67.22` и `S=-71.4, D=-37.22`).

## Критерии готовности (DoD)
- Бюджет `ENV003E ≤ 6 000` треуг., `100% UV0`, 0 Z-fighting, 0 лишних `MeshCollider`.
- `COURTYARD_PROPORTIONS_AUDIT_PASS 16/16`, `SEASON_GUARD_AUDIT_PASS batched=0 colliders=0`, `WALKABILITY_AUDIT_PASS checked=24 blocked=0` (включая `F7_RiverBaxter` и `F8_EuropeSq`).

## Фактический результат
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Сделано:** `Tools/build_sprint19_env003e_roadway_blender.py` (`2 138` треуг. `≤ 6 000`, `0` слова `curb`). Удалены `59` старых граней `District Markings`; построены единая 6-полосная ПЧ (`Z=0.070`), разметка (`Z=0.088`, двойная сплошная, пунктир, полосы «А» с 4 3D-литерами, 2 бело-жёлтые «зебры»), гранитная плитка подхода к мосту и тротуар-инфилл (`Z=0.068`), буферный газон (`Z=0.072`) с вентшахтой и 4 люками (защищён радиус `F7_RiverBaxter`), 2 Г-светофора + 2 пеш. стойки + 3-знаковая опора + 2 знака `5.14` + 10 делиниаторов и 2 реальных OSM-павильона «Московский транспорт» (`S=157.1` и `S=-71.4`) с прозрачным стеклом и `Season_Winter_Snow` шапкой.
- **Верификация:** `COURTYARD_PROPORTIONS_AUDIT_PASS 16/16`, `WALKABILITY 24/24`, `unity-s19-roadway-winter.png` осмотрен глазами.
