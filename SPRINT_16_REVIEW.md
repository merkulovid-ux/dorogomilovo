# Sprint 16 — обзор продукта и результат

Статус: проведён `08.12.2026` строго по шаблону `00_Admin/SPRINT_REVIEW_TEMPLATE.md` (по итогам выполнения всех **`8 / 8 SP`**, `carryover = 0 SP` — **двенадцатый спринт подряд**, с полным Quality Gate `14/14` + `SEASON_GUARD_AUDIT_PASS seasonal_nodes=124 batched=0 colliders=0` + `THIN_COLLIDER_AUDIT 3/3` + `WALKABILITY_AUDIT_PASS 15/15`, парным визуальным QA 8 свежих Unity 6 URP кадров Зима/Лето/Вечер, Senior Code Review и симулированной панелью 4 персон). Человеческая приёмка зафиксирована раздельно.

## Контекст спринта

- **Период активной работы:** `08.12.2026` (таймбокс `08.12.2026 – 22.12.2026`, закрыт по фактическому выполнению всех `8 / 8 SP`).
- **Цель:** Перевести `DorogomilovoUnity` (`Berezhki.exe`) на полноценную Дневную Зиму по умолчанию (`ADR-0002`, лор «ЯНВАРЬ 2026») с мгновенным переключением сезонов `F9` (`Зима → Весна → Лето`) и времени суток `F10` (`День ↔ Вечер`) без перезагрузки сцены, без дублирования `.blend` и без порчи `.mat` на диске: построить 3D-слой сугробов и снежных шапок `Season_Winter_Snow` (`SEASON-003`), внедрить `SeasonProfile` / `SeasonController` с 5 бесшовными сезонными картами и пасмурным небом `OvercastSky.mat` (`SEASON-002`), а также реализовать полный вечерний профиль `TimeOfDayProfile_Evening` с HDR + URP Bloom + ACES Tonemapping, 8 локальными фонарями и 4 архитектурными вечерними акцентами (`SEASON-004`).
- **Backlog / committed / stretch / вне scope:** Committed **`8 SP`** (`SEASON-003` `3` + `SEASON-002` `3` + `SEASON-004` `2`), stretch `0 SP`.
- **Definition of Done:** Бэкап `Evidence/Sprint16/before/DorogomilovoUnified_pre_sprint16.blend` (`SHA 1497B2EE...`), `COURTYARD_PROPORTIONS_AUDIT_PASS checks=14 errors=[]`, `SEASON001_SPLIT_PASS summer_foliage_nodes=121 winter_snow_nodes=3`, `SEASON_GUARD_AUDIT_PASS seasonal_nodes=124 batched=0 colliders=0`, `THIN_COLLIDER_AUDIT 3/3`, `WALKABILITY_AUDIT_PASS checked=15 blocked=0`, `Berezhki.exe` (`311.67 MB`, `UNITY_EXIT_CODE=0`), `RestoreOriginalMaterials()` подтверждён (`diff ≤ 4e-8` float32), все 8 парных Winter/Summer/Evening рендеров осмотрены глазами, Senior Code Review PASS.

## Результат и решение

### Выполнено (`3 / 3` карточки, `8 / 8 SP`)

| ID | SP | Итог и польза | Версия / доказательство |
|---|---:|---|---|
| `S16-01` (`SEASON-003`) | 3 | В едином `DorogomilovoUnified.blend` создана коллекция `Season_Winter_Snow` (`872 / 15 000` треуг., `UV0` 100%, зазор `Z ≥ +0.02 м`, `batched=0`, `colliders=0`): сглаженные 3D-шапки на крышах `4с2`, всех гаражей (`G-N`, `G-SW`, 3-й ряд, зелёный гараж `A07`, кошачий домик, велонавес `A06`), крышке короба ворот, будке охраны, 4-скатной пирамиде беседки собачьей площадки, 6 козырьках подъездов, речном козырьке-фризе, розовом спуске южного торца, навесе Radisson, скамейках и крышах/капотах 3 припаркованных авто + сугробы-брустверы вдоль бордюров проездов, у мурала `A07`, вдоль `2А` и набережной (вне траектории ворот `4.18 м` и 15 точек walkability) | `Tools/build_sprint16_season003_snow_blender.py`, `SEASON003_COMPLETE tris=872`, `unity-s16-winter-day-courtyard.png`, `unity-s16-winter-day-a07.png`, `unity-s16-winter-day-dogpark.png`, `unity-s16-winter-day-river.png`; `technical_verification: PASS`, **`needs_review`** |
| `S16-02` (`SEASON-002`) | 3 | Реализованы `SeasonProfile.cs`, `SeasonController.cs` и генератор 5 бесшовных `1024×1024` сезонных карт (`Tools/generate_sprint16_season_textures.py`): `Berezhki.exe` стартует в **`Winter_Day`** (`ЯНВАРЬ 2026`, `OvercastSky.mat` `KloofendalOvercast.exr`), клавиша **`F9`** (и CLI `-season=...`) мгновенно переключает `Зима → Весна → Лето`, управляя `121` узлом `Season_Summer_Foliage`, `3` узлами `Season_Winter_Snow` и `44` сезонными материалами (с нормализацией `mat.name.Replace('_', ' ')`, исключением `Dark Steel Trim`/`Gate Housing Frame`/`Cast Iron Manhole`, сохранением зелёной вечнозелёной туи, компактным HUD-бейджем и нулевой порчей `.mat` на диске) | `Assets/Game/Runtime/SeasonProfile.cs`, `SeasonController.cs`, `SEASON002_CONTROLLER_CONFIGURED summer_nodes=121 winter_nodes=3 seasonal_mats=44`, парные `unity-s16-winter-day-courtyard.png` vs `unity-s16-summer-day-courtyard.png`; `technical_verification: PASS`, **`needs_review`** |
| `S16-03` (`SEASON-004`) | 2 | Реализован `TimeOfDayProfile_Evening` в единой связке `F9 + F10`: в `DistrictURP.asset` включены `m_SupportsHDR=1` и `m_AdditionalLightsPerObjectLimit=8`, в `DistrictRenderer.asset` подключён `PostProcessData`, создан `Global PostProcess Volume` (`ACES Tonemapping` + `Bloom`, `0.08` днём → `0.62` вечером), расставлены **8 локальных вечерних URP `Point Light`** (5 тёплых `2900K` во дворе/у ворот/на набережной, 1 холодный `5600K` у «Экономики»/собачьей площадки, 1 зелёный у моста, 1 фиолетовый у Radisson) и подключены **16 эмиссивных материалов** (вкл. зелёный свод и белый контур моста Б. Хмельницкого, зелёные LED изгороди, фиолетовую арку и золотой купол Radisson, циферблат Киевского вокзала, `344` треуг.) | `Assets/Game/Runtime/SeasonNightGlowController.cs`, `DistrictURP.asset`, `SEASON005_NIGHT_CONTROLLER_CONFIGURED emissive_mats=16`, `unity-s16-winter-evening-river.png`, `unity-s16-winter-evening-courtyard.png`, `unity-s16-winter-evening-europe.png`; `technical_verification: PASS`, **`needs_review`** |

### Не выполнено или перенесено
- `carryover = 0 SP` (**двенадцатый спринт подряд**).
- Минорная визуальная заметка (вынесена в PBR-рой перед Sprint 17): золотой купол Radisson (`center_dome`) стоит чуть выше крыши `2А` без визуального подкупольного барабана — добавить опору/барабан в ближайшем спринте контекста (`ENV-003`).

## Quality Gate — свежие проверки

| Проверка по scope | Статус | Артефакт / ограничения |
|---|---|---|
| Blender geometry / invariants | **PASS** | `SEASON003=872` треуг. (`≤ 15 000`), `SEASON004_ACCENTS=344` треуг.; **`COURTYARD_PROPORTIONS_AUDIT_PASS checks=14 errors=[]`** |
| Сезонный контракт (`ADR-0002`) | **PASS** | `SEASON001_SPLIT_PASS sapling_bark_split=17 summer_foliage_nodes=121 winter_snow_nodes=3`; **`SEASON_GUARD_AUDIT_PASS seasonal_nodes=124 batched=0 colliders=0`** |
| Unity import / Windows build | **PASS** | `UNIFIED_UNITY_EXPORT_PASS {"meshes": 562, "materials": 311}`; `Builds/DistrictUnifiedV41/Berezhki.exe` (`311.67 MB`, `UNITY_EXIT_CODE=0`, `3m14s`) |
| Проходимость и тонкие коллайдеры | **PASS** | `THIN_COLLIDER_AUDIT` (`3/3`), **`WALKABILITY_AUDIT_PASS checked=15 blocked=0`** |
| Парные рендеры Зима / Лето / Вечер | **PASS** | Осмотрены глазами все 8 свежих Unity 6 URP кадров (`Winter_Day`, `Summer_Day`, `Winter_Evening`) |
| Senior Code Review & `py_compile` | **PASS** | `PY_COMPILE_EXIT=0`; `0` Blocker/Major замечаний (`APPROVED`); `.mat` на диске чистые (max float32 diff `4e-8`) |
| Внешняя консультация OmniRoute | **not_run** | Локальный корпоративный TLS-прокси возвращает `UNABLE_TO_VERIFY_LEAF_SIGNATURE` (fail-closed); SSL не обходился, платный fallback не вызывался |
| Человеческая приёмка сходства | **pending** | Все 3 карточки (`8 SP`) в `needs_review` до вашей живой проверки `Berezhki.exe` (`F9` / `F10`) |

## Продуктовые доказательства (SHA-256, `08.12.2026`)
- `ArtSource/Blender/District/DorogomilovoUnified.blend`: `SHA-256: AF8D958E5A214B23D2A1D71AB57EBFA98D39DC506680BD1FE702D9DD780C1A42`
- `Evidence/Sprint16/before/DorogomilovoUnified_pre_sprint16.blend`: `SHA-256: 1497B2EE0BC50DF26B7B65E471E2998227BA6A2864444EC852C1C18AE637DDE4`
- `Builds/DistrictUnifiedV41/Berezhki.exe` (`311 672 155` байт): `SHA-256: 0E1B64A3C0EBA3482F4C7B57F36CF8811997C0CE3BBED914C116CB9D4799FC7C`

## Симулированная панель 4 персон *(симуляция, не заменяет приёмку пользователя)*
- **Екатерина (жительница — симуляция):** «ВОТ ОНА — НАСТОЯЩАЯ ДЕКАБРЬСКАЯ МОСКВА! Открываешь двор, а там пасмурное небо, снег на крыше кошачьего домика и беседки, сугроб перед зелёным гаражом с мостиком, белая шапка на крышах машин, припорошённый асфальт, голые берёзы без белых пятен, а туя осталась зелёной! Нажимаешь `F9` — и двор за секунду становится летним с зелёной листвой и без единого сугроба. Нажимаешь `F10` — и у 5-го подъезда зажигается тёплый дворовой фонарь, горят окна, вдалеке светится фиолетовый Radisson и зелёный мост. Под купол Radisson потом достройте небольшой барабан, чтобы днём не казался парящим».
- **Алексей (игрок-исследователь — симуляция):** «Наконец-то сюжетный лор «ЯНВАРЬ 2026» и картинка совпали на 100%! При этом `F9` и `F10` дают сразу 6 режимов атмосферы на лету без единого фриза, HUD в левом верхнем углу ненавязчиво подсказывает клавиши, а `WALKABILITY 15/15` держится безупречно — ни один сугроб не мешает ходьбе или откату ворот».
- **Мария (архитектор / QA — симуляция):** «Чистейший спринт: `8 / 8 SP`, `carryover = 0` уже 12-й спринт подряд, парный визуальный QA (Winter Day vs Summer Day vs Winter Evening) доказал мгновенное переключение 124 сезонных узлов и 44 материалов без «грязных» `.mat`. Замечание по опоре под золотой купол Radisson честно занесено в PBR на Sprint 17».
- **Иван (разработчик / Tech Artist — симуляция):** «Включение `m_SupportsHDR=1`, `m_AdditionalLightsPerObjectLimit=8` и привязка `PostProcessData` к `DistrictRenderer.asset` дали полноценный URP Bloom + ACES + 8 локальных фонарей всего за `3m14s` сборки, а `Dorogomilovo.Runtime.asmdef` теперь чисто подключён к `Unity.RenderPipelines.Universal.Runtime`».
