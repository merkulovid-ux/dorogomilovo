# PLAN_AND_RESULT_H4010E — Речной фасад 1-й этаж (дек. 2026)

- **Task ID:** `S15-09` (`H4-010E`, `3 SP`)
- **Дата:** `08.12.2026`
- **Статус:** `needs_review`
- **Источники истины:** `UserVideo20261204/182941/F0003, F0006, F0008, F0009, F0012, F0013`, `Tools/courtyard_frame.py`, `BACKLOG.md` (`H4-010E-R01..Q01`).

## Goal
Перевести 1-й этаж речного фасада дома №4 с устаревших широких белых порталов `H4-010A` на актуальный облик декабря 2026: непрерывная чёрная витражная галерея, выступающий тёмно-антрацитовый козырёк-фриз с металлическим подшивом и заворотами на торцы, объёмные белые надписи `ИНТЕРЬЕРНЫЙ САЛОН` (2 группы), 2 угловых синих адресных лайтбокса, узкие светло-серые порталы с 2-ступенчатыми гранитными крыльцами, реальный речной вход `Baxter` (`BAXTER GALLERY MOSCOW`, `трио / 10-20`, `baxter MADE IN ITALY`) и цепочка полусфер вдоль тротуара (строго экстерьер, `≤ 12 000` треуг., `UV0` 100%).

## Action Plan
1. Архивация устаревших `H4010A :: River Storefront Base` и `H4010A :: Sign Trio-Interior & Portals`.
2. Генерация чётких 2D-текстур (`H4010E_Frieze_InterierSalon.png`, `H4010E_Baxter_Signs.png`, `H4010E_Address_Lightbox_4.png`) через `Tools/generate_sprint15_wave4_textures.py`.
3. Моделирование в `Tools/build_sprint15_wave4_facades_perimeter_blender.py`:
   - тёмный цоколь (`Z=[0, 0.22]`), сплошной витраж (`Z=[0.22, 3.25]`) с частыми тонкими антрацитовыми импостами (шаг `~1.35 м`) и отражающим тёмным стеклом + закладным плоским световым задником (без 3D-интерьеров) для `SEASON-005`;
   - выступающий тёмно-антрацитовый козырёк-фриз (`Z=[3.25, 3.92]`, вынос `D=-16.05`) с подшивом, заворотами на СВ/ЮВ торцы и 2 группами 3D-плашек `ИНТЕРЬЕРНЫЙ САЛОН`;
   - 2 угловых синих адресных лайтбокса `БЕРЕЖКОВСКАЯ НАБЕРЕЖНАЯ | 4` на СВ/ЮВ углах;
   - узкие светло-серые входные порталы (север/центр) + реальный речной вход `Baxter` в южной трети (`S=[12.0, 20.5]`) с 2 гранитными ступенями и табличками;
   - цепочка бетонных полусфер вдоль речного тротуара (`D=-17.35`).
4. Экспорт в Unity 6 URP, проверка `COURTYARD_PROPORTIONS_AUDIT`, `EXPORT_UV_AUDIT`, `WALKABILITY_AUDIT_PASS` и визуальный просмотр `unity-h4010a-river-trio.png` и `unity-h4010e-river-baxter.png`.

## Expected Result (DoD)
- `≤ 12 000` треуг., `UV0` 100%, без `MeshCollider` на тонких импостах.
- Визуальное совпадение с `182941/F0008, F0012` на свежих Unity URP рендерах.
- Статус после QA: `needs_review` (`human_acceptance: pending`).

## RACI
- **Responsible:** Architect & Facades (`Blender 5.2` + `PIL`)
- **Accountable:** Scrum Master (`Antigravity`)
- **Consulted:** URP LookDev TechArtist (`SEASON-005` emissive material slots)
- **Informed:** Product Owner (Пользователь)

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** `H4010E_COMPLETE tris=2940`, `UV0` 100%; после исправления зеркальности `U` на `D-` на свежих `unity-h4010a-river-trio.png`, `unity-h4010e-river-baxter.png` и `unity-env003g-trio-drive.png` подтверждены непрерывная чёрная витражная галерея, тёмно-антрацитовый козырёк-фриз, незеркальные `ИНТЕРЬЕРНЫЙ САЛОН`, `BAXTER GALLERY MOSCOW`, `baxter MADE IN ITALY`, синий лайтбокс `| 4`, узкие серые порталы, гранитные ступени, полусферы и контур кровли.
- **Финальная сборка:** `UNITY_EXIT_CODE=0`, `WALKABILITY 15/15`.
