# PLAN_AND_RESULT_VIS002 — URP 4-каскадные тени 2048px, 4x MSAA, SSAO и падающий зимний снег

- **Task ID:** `S17-02` (`VIS-002`, `2 SP`)
- **Дата:** `08.12.2026`
- **Статус:** `needs_review`
- **Источники истины:** `00_Admin/PBR_SWARM_BEFORE_SPRINT_17_2026-12-08.md`, `Assets/Game/Settings/DistrictURP.asset`, `DistrictRenderer.asset`.

## Goal
Поднять визуальное качество игрового рендера `Berezhki.exe` до уровня QA-пресета (`2048px` тени, `4` каскада, `ShadowDistance = 80`, `SoftShadows`, `RequireDepthTexture = 1`, `4x MSAA`, встроенный `ScreenSpaceAmbientOcclusion`) и добавить лёгкий падающий зимний снег (`ParticleSystem` вокруг камеры игрока), автоматически включаемый `SeasonController` строго в режиме `SeasonKind.Winter`.

## Action Plan
1. Обновить `Assets/Game/Settings/DistrictURP.asset`: `m_MainLightShadowmapResolution: 2048`, `m_ShadowDistance: 80`, `m_ShadowCascadeCount: 4`, `m_SoftShadowsSupported: 1`, `m_RequireDepthTexture: 1`, `m_MSAA: 4`.
2. В `UnifiedDistrictV41Build.cs` добавить программную проверку/добавление `ScreenSpaceAmbientOcclusion` RendererFeature на `DistrictRenderer.asset` (если ещё не добавлен) и создать лёгкий `WinterSnowfall` (`ParticleSystem`, дочерний к игроку, `maxParticles = 450`, мягкие белые снежинки без сторонних текстур — стандартный URP Particles/Unlit) и привязать его к `SeasonController.winterSnowfallParticles`.
3. Проверить визуально контактные тени SSAO и падающий снег на свежих рендерах `Winter_Day` и его отсутствие в `Summer_Day`.

## Expected Result (DoD)
- `UNITY_EXIT_CODE=0`, чёткие мягкие тени 4 каскадов + SSAO, падающий снег работает только в `Winter`.
- Статус после QA: `needs_review`.

## RACI
- **Responsible:** URP LookDev TechArtist (`Unity 6 URP`)
- **Accountable:** Scrum Master (`Antigravity`)
- **Informed:** Product Owner (Пользователь)

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** `DistrictURP.asset` (`2048px`, `4` cascades, `ShadowDistance=80`, `SoftShadows=1`, `RequireDepthTexture=1`, `4x MSAA`), `VIS002_SSAO_ADDED` на `DistrictRenderer.asset`, `WinterSnowfall` (`ParticleSystem`, `maxParticles=450`, авто-переключение в `SeasonController` строго в `Winter`).
