# PLAN_AND_RESULT_AUDIO001 — Живой процедурный звуковой слой прогулки (`M` mute)

- **Task ID:** `S17-04` (`AUDIO-001`, `2 SP`)
- **Дата:** `08.12.2026`
- **Статус:** `needs_review`
- **Источники истины:** `00_Admin/PBR_SWARM_BEFORE_SPRINT_17_2026-12-08.md`, `Assets/Game/Runtime/ReconstructionWalk.cs`, `InteractiveGate.cs`, `SeasonController.cs`.

## Goal
Оживить прогулку по Дорогомилово в `Berezhki.exe` без платных ассетов и раздувания билда (`0` тяжёлых бинарников): создать `DistrictAudioController.cs` на базе процедурного PCM-синтеза (`AudioClip.Create`) с 2-зонным кроссфейд-эмбиентом (тихий двор ↔ набережная + вечернее приглушение по `F10`), сезонными шагами игрока (хруст снега зимой vs асфальт/трава/дерево летом), 3D-звуком откатных ворот и калиток (`InteractiveGate.Toggle()`), и клавишей `M` (mute/unmute + статус в HUD).

## Action Plan
1. Создать `Assets/Game/Runtime/DistrictAudioController.cs`:
   - процедурно генерирует мягкие бесшовные `AudioClip` в памяти (`Awake`/`Start`, с защитой от `SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null` / batchmode): зимний/летний ветер двора, далёкий гул набережной, 4 вариации шагов (хруст снега, асфальт/плитка, трава, дерево), металлическое качение ворот и щелчок калитки;
   - плавный кроссфейд эмбиента по расстоянию до набережной + снижение громкости вечером (`SeasonNightGlowController.IsEvening`);
   - ритмичные шаги при ходьбе/беге (`CharacterController.isGrounded && horizontalSpeed > 0.4f`) с определением поверхности по `Physics.Raycast` + текущему сезону (`SeasonController.CurrentSeason`);
   - клавиша `M` (mute/unmute) и свойство `IsMuted` для компактного индикатора в HUD; комфортный старт на `28%` громкости.
2. В `InteractiveGate.cs` добавить лёгкий event/вызов `DistrictAudioController.PlayGateSfx(transform.position, motionKind, isOpen)` при `Toggle()`.
3. Подключить `DistrictAudioController` на игрока в `UnifiedDistrictV41Build.cs`.

## Expected Result (DoD)
- `UNITY_EXIT_CODE=0`, `0` ошибок в batchmode, прирост размера билда `< 0.1 MB`, все 3 слоя звука (эмбиент, сезонные шаги, 3D-ворота) + `M` работают чисто.
- Статус после QA: `needs_review`.

## RACI
- **Responsible:** Gameplay Audio Engineer (`C#`)
- **Accountable:** Scrum Master (`Antigravity`)
- **Informed:** Product Owner (Пользователь)

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** `DistrictAudioController.cs` (процедурный PCM-синтез `AudioClip.Create`, 100% batchmode-safe, 0 платных файлов): 2-зонный кроссфейд эмбиент (двор <-> набережная + вечер), сезонные шаги (хруст снега зимой vs асфальт/трава/дерево), 3D-звук ворот и калиток (`InteractiveGate.Toggle()`), `M` mute/unmute.
