# Живой фидбэк пользователя по `Berezhki.exe` · 10.12.2026

**Статус пользовательской приёмки (`human_acceptance`):** **`rejected_changes_requested`** (по итогам живого осмотра `Builds/DistrictUnifiedV41/Berezhki.exe` после Sprints 20–22).
**Релизное решение (`release_decision`):** **`blocked_for_p0_fixes`**.

## 7 конкретных замечаний пользователя (P0 для Sprint 23)
| ID | Замечание пользователя | Область |
|---|---|---|
| `DEF-23-01` | Некорректные окна со стороны двора, особенно где пожарная лестница | Дворовой фасад дома №4 (`DorogomilovoUnified.blend`: `H4010D`, `V41`, `House4 facade`) |
| `DEF-23-02` | В 5-м подъезде ночью не горит свет; не горит свет в подъездах, в светильниках у входа в подъезд и за подъездными дверьми; не горят фонари | Вечернее освещение (`SeasonNightGlowController.cs`, `UnifiedDistrictV41Build.cs`, `DorogomilovoWindowNightEmission.shader`, материалы плафонов/дверей/фрамуг/лестничных окон/фонарей) |
| `DEF-23-03` | Нет забора между собачьей площадкой и гаражами | Двор (`DogPark` ↔ `Garages` в `DorogomilovoUnified.blend`) |
| `DEF-23-04` | Неверное расположение баскетбольной площадки | Двор (спортплощадка в `DorogomilovoUnified.blend` vs спутник/фото `References/`) |
| `DEF-23-05` | Зелени во дворе не хватает | Двор (деревья, кусты, палисадник, аллея вдоль подъездов и зон двора) |
| `DEF-23-06` | Стёкла в балконах и окнах чёрные | Материалы стёкол (`Glass*`, `Balcony Cold Glass`, `DorogomilovoWindowNightEmission.shader`, `UnifiedDistrictV41Build.cs`) |
| `DEF-23-07` | Какие-то артефакты в гаражах, лишние стены | Гаражные ряды (`YARD010B`, `YARD013`, `YARD016`, `YARD029`, `Garage*` в `DorogomilovoUnified.blend`) |
