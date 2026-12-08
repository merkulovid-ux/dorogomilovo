# PLAN_AND_RESULT_SEASON004 — Вечерний пресет `TimeOfDayProfile_Evening`, локальные фонари, подсветка моста/Radisson и URP Bloom

- **Task ID:** `S16-03` (`SEASON-004`, `2 SP`)
- **Дата:** `08.12.2026`
- **Статус:** `needs_review`
- **Источники истины:** `ADR-0002`, `UserVideo20261204/202922/F0001–F0005`, `202434/F0016–F0017`, `182941/F0001–F0014`, `BACKLOG.md` (`SEASON-004-R01..Q01`).

## Goal
Реализовать полный вечерний пресет `TimeOfDayProfile_Evening` в связке с `SeasonController` (`F9`) и `SeasonNightGlowController` (`F10`): включить HDR + URP Post-Processing **Bloom** и ACES Tonemapping, поднять лимит дополнительных источников света до `8`, расставить `8` локальных URP `Point Light` (тёплые во дворе/у ворот/вдоль дома №4 + холодный LED у «Экономики»/собачьей площадки), и подключить 4 подтверждённых вечерних архитектурных акцента (зелёно-салатовый свод и белый контур моста Б. Хмельницкого, зелёные LED кустарника, фиолетово-сиреневая арка и золотой купол Radisson, светящийся навес Radisson и циферблат Киевского вокзала).

## Action Plan
1. В `Assets/Game/Settings/DistrictURP.asset` / `UnifiedDistrictV41Build.cs` включить `m_SupportsHDR: 1`, `m_AdditionalLightsPerObjectLimit: 8` и настроить `Global Volume` (`Bloom` + `Tonemapping`) + `renderPostProcessing = true` на Main Camera и QA-камере.
2. Расставить в `UnifiedDistrictV41Build.cs` `8` локальных вечерних URP `Point Light` под корнем `EveningLightsRoot` (выключены днём, включаются по `F10`):
   - 5 тёплых `2900K` (подъезд №5, въездные ворота, центральный проезд, проезд у «ТРИО», речной фасад `ИНТЕРЬЕРНЫЙ САЛОН`/`Baxter`);
   - 1 холодный LED `5600K` у «Экономики» / собачьей площадки;
   - 2 городских акцента (зелёный у эспланады/моста, фиолетовый у Radisson).
3. Подключить в `SeasonNightGlowController.cs` управление `EveningLightsRoot`, интенсивностью `Bloom` (`0.10` днём → `0.55` вечером) и 4 новыми эмиссивными материалами вечерних акцентов (мост Б. Хмельницкого, фиолетовая арка + золотой купол Radisson, циферблат Киевского вокзала), и связать его с `SeasonController` (`F9` + `F10`).
4. Снять и осмотреть свежие вечерние Unity 6 URP рендеры (`unity-season004-winter-evening-river.png`, `unity-season004-winter-evening-courtyard.png`, `unity-season004-winter-evening-europe.png`).

## Expected Result (DoD)
- `UNITY_EXIT_CODE=0`, живое вечернее свечение окон, вывесок с мягким Bloom-ореолом, локальных фонарей, зелёного моста и фиолетового Radisson; плавное переключение `F9` × `F10` без артефактов и без порчи `.mat`.
- Статус после QA: `needs_review`.

## RACI
- **Responsible:** URP LookDev TechArtist (`Unity 6 URP` + `C#`)
- **Accountable:** Scrum Master (`Antigravity`)
- **Informed:** Product Owner (Пользователь)

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** `DistrictURP.asset` (`HDR=1`, `AdditionalLights=8`), `PostProcessData` + `Global PostProcess Volume` (`ACES` + `Bloom 0.08->0.62`), `8` локальных вечерних `Point Light`, `16` эмиссивных материалов (`Bridge Green Vault/Roofline`, `Radisson Purple Arch/Gold Dome`, `Kievsky Clock Face`). Проверено глазами на 3 вечерних рендерах (`river`, `courtyard`, `europe`).
