# PLAN AND RESULT — `VIS-007` (`S21-03`, `2 SP`)

## 1. Goal (Цель)
Внедрить приёмы Сергея Носкова №2, №3 и №5 (*35MM*, *Hail to the Rainbow*): трёхплановую воздушную перспективу со сшивкой тумана и горизонта неба, температурный контраст холодной зимы (`6500–7500K`) и тёплых локальных световых очагов (`2400–2700K`) у подъездов 1–6 без тяжёлых теневых point-лайтов, и киноплёночный профиль *«35MM Look»* в URP `VolumeProfile` с исправлением критического бага сериализации `DistrictPostProcessProfile.asset`.

## 2. Action Plan (План действий)
1. В `Assets/Game/Editor/UnifiedDistrictV41Build.cs`: исправить сериализацию `DistrictPostProcessProfile.asset` через `AssetDatabase.AddObjectToAsset` (удалить битые `{fileID: 0}` слоты), добавить все 5 компонентов *«35MM Look»* (`Tonemapping ACES`, `ColorAdjustments`, `Vignette`, `FilmGrain Thin1`, `Bloom`), переключить `m_ColorGradingMode: 1` (HDR LUT 32) и `m_SupportsHDR: 1` (`HDRColorBufferPrecision: 0`) в URP-ассетах, добавить ассерт `VIS007_POSTPROCESS_PASS`.
2. Создать 6 нетеневых тёплых подъездных `PointLight` (`shadows = None`, `2500K`) + плоские `Fake Snow Bounce` light pools перед подъездами 1–6 (процедурная мягкая радиальная текстура, `Additive`, без коллайдеров).
3. В `Assets/Game/Runtime/SeasonController.cs` и `SeasonNightGlowController.cs`: синхронизировать `RenderSettings.fogColor` 1:1 с `_DorogomilovoFogHorizonColor` для `Winter_Day`, `Winter_Evening`, `Spring_Day`, `Summer_Day`, и реализовать единый метод `ApplyPostProcessLook(SeasonKind, bool isEvening)` (с инстансом профиля в Play Mode, чтобы не пачкать `.asset`).

## 3. Expected Result (DoD)
- `VIS007_POSTPROCESS_PASS` (`5/5` валидных sub-assets, `0` `{fileID: 0}`), сшивка горизонта без шва на 14 зимних GPU-кадрах (12 день + 2 вечер), видимый температурный контраст у подъездов, `SMOKE_QA_PASS` с `mean_luma` дня и вечера в целевом коридоре.

## 4. RACI & Роли
- **Responsible:** LookDev Artist & Colorist
- **Accountable:** Scrum Master
- **Consulted:** PBR21 Noskov LookDev & 35MM Colorist (`83747fe0`), Senior Code Reviewer
- **Informed:** Product Owner / Пользователь


## 5. Actual Result (Фактический результат — 09.12.2026)
- Починена сериализация `DistrictPostProcessProfile.asset` (`AddObjectToAsset`, `VIS007_POSTPROCESS_PASS components=5`: `Tonemapping ACES`, `ColorAdjustments`, `Vignette`, `FilmGrain Thin1`, `Bloom` + `m_ColorGradingMode: 1`), внедрена сшивка `fogColor ↔ скайбокс` днём и вечером, 6 нетеневых подъездных ламп `2500K` + `Fake Snow Bounce` light pools. Подтверждено на `unity-pbr20-13`, `unity-pbr20-14`, `05-f1-winter-evening.png` и `SMOKE_QA_PASS`. Статус: `needs_review`.
