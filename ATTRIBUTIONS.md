# Third-Party 3D Assets & Attributions

Все сторонние ассеты, подключённые в проект **DorogomilovoUnity**, являются бесплатными и распространяются по разрешённым свободным лицензиям (**CC0 1.0 Universal / Public Domain**). Платные ассеты, триалы и неофициальные варезные сайты (`unityhub.pro` и аналоги) в проекте не используются.

## Poly Haven (CC0 1.0 Universal — Public Domain)

Подключены сначала в мастер-сцену `ArtSource/Blender/District/DorogomilovoUnified.blend` (коллекция `Assets — Poly Haven CC0 courtyard & street props`), затем экспортированы в Unity 6 URP (`Assets/Game/Art/UnifiedV41/`):

| Asset ID | Название | Лицензия | Источник | Применение в сцене |
|---|---|---|---|---|
| `street_lamp_01` | Street Lamp 01 | CC0 1.0 | https://polyhaven.com/a/street_lamp_01 | Уличные фонари вдоль дворового проезда дома №4 |
| `metal_trash_can` | Metal Trash Can | CC0 1.0 | https://polyhaven.com/a/metal_trash_can | Металлические урны у подъездов 1–6 и газонов |
| `water_manhole_cover` | Water Manhole Cover | CC0 1.0 | https://polyhaven.com/a/water_manhole_cover | Канализационные люки на проезде/газоне |
| `utility_box_01` | Utility Box 01 | CC0 1.0 | https://polyhaven.com/a/utility_box_01 | Коммунальные шкафы у котельной 4с2 / южного торца |
| `covered_car` | Covered Car | CC0 1.0 | https://polyhaven.com/a/covered_car | Припаркованные автомобили вдоль дворового проезда (`YARD-006`) |
| `security_camera_01` | Security Camera 01 | CC0 1.0 | https://polyhaven.com/a/security_camera_01 | Камеры видеонаблюдения под козырьками подъездов |
| `shrub_01` | Shrub 01 | CC0 1.0 | https://polyhaven.com/a/shrub_01 | Декоративные кустарники вдоль газонной полосы дома №4 |

Локальный манифест загруженных исходников: `ArtSource/ThirdParty/PolyHavenCC0/manifest.json` (не публикуется в Git согласно `00_Admin/GIT_TRACKING_POLICY.md`).

## Kenney Assets (CC0 1.0 Universal — Public Domain)
- `Assets/ThirdParty/KenneyIndustrial/` — ранее добавленный базовый CC0-набор Kenney (https://kenney.nl/).

## Open-Source Unity Packages (MIT License)
- **`AnnulusGames/LitMotion`** (`com.annulusgames.lit-motion`, MIT, https://github.com/annulusgames/LitMotion) — zero-allocation библиотека плавных анимаций для Unity 6 (используется в `InteractiveGate.cs` для открытия/закрытия калитки собачьей площадки, пешеходной калитки и откатных въездных ворот).
- **`Whinarn/UnityMeshSimplifier`** (`com.whinarn.unitymeshsimplifier`, MIT, https://github.com/Whinarn/UnityMeshSimplifier) — автоматическая генерация `LODGroup` в `UnifiedDistrictV41Build.cs` (`PERF-001`).

## Справочные ориентиры (Киевский вокзал и мост Богдана Хмельницкого)
- Прямой поиск по публичному API Sketchfab (`downloadable=true`, запросы `kievsky station moscow` и `bohdan khmelnytsky bridge`) вернул `0` бесплатных скачиваемых моделей.
- Узнаваемые силуэты дебаркадера Киевского вокзала и пешеходного моста Богдана Хмельницкого выполнены в `DorogomilovoUnified.blend` (коллекция `Landmarks — Kievsky Station & Khmelnytsky Bridge (reference silhouette prior)`) по панорамам 2025/2026 (`References/Yandex/07-station-trainshed-2026.png`, `09-station-facade-2025.png`, `10-bridge-approach-2026.png`) исключительно как собственные экстерьерные меши без использования фототекстур.
