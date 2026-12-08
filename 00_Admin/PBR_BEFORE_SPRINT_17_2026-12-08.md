# PBR перед Sprint 17 — Example Mapping (`08.12.2026`)

Основан на сводном отчёте 4-агентного роя `00_Admin/PBR_SWARM_BEFORE_SPRINT_17_2026-12-08.md`. Capacity: **`8 SP`** (консервативная медиана, `4` карточки по `2 SP`, stretch `0`).

| Приоритет | ID | SP | Суть и Example Mapping | DoR |
|---|---|---:|---|---|
| 1 | `YARD-030` | 2 | Доводка котельной `4с2` (`094208/F0001–0004`, `202434/F0007–0009, F0014`: светлая охра, цоколь `0.60 м`, стеклоблоки + решётка `9×5`, двускатный козырёк, электрошкаф, многоствольное деревце + приямок + кровельные дефлекторы выше `Z=3.61 м`) + барабан-подкупольник под купол Radisson (`S=137, D=28, Z=[7.0, 21.65]`) | **Ready** |
| 2 | `VIS-002` | 2 | Выравнивание `DistrictURP.asset` / `DistrictRenderer.asset` (`2048px` тени, `4` каскада, `ShadowDistance=80`, `SoftShadows`, `DepthTexture=1`, `4x MSAA`, `ScreenSpaceAmbientOcclusion`) + падающий зимний снег (`ParticleSystem`, автоматически вкл только в `Winter` через `SeasonController`) | **Ready** |
| 3 | `PLAY-073` | 2 | 8 маршрутных телепортов `F1–F8` (`WALKABILITY_AUDIT` PASS), фикс наложения HUD (`SeasonController` vs `ReconstructionWalk`), компактная шпаргалка клавиш по `Tab`, удаление мёртвых `F3–F6` (`Q01/F9` закрыт отказом) | **Ready** |
| 4 | `AUDIO-001` | 2 | Процедурный PCM-звук (`AudioClip.Create`): 2-зонный эмбиент (двор ↔ набережная + вечернее приглушение), сезонные шаги (хруст снега зимой vs асфальт/трава/дерево летом), 3D-звук ворот и калиток (`InteractiveGate`), клавиша `M` (mute/unmute + статус в HUD) | **Ready** |
