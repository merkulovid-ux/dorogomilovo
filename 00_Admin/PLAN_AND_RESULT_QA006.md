# PLAN AND RESULT — `QA-006` (`S21-01`, `1 SP`)

## 1. Goal (Цель)
Закрыть все 4 минорные полировки из Sprint 20 Review (1-кадровый прогрев RenderTexture перед `unity-pbr20-01` + 2 вечерних зимних GPU-кадра, чистка сиротского полигона `poly[270]` у лавки E4 + ремонт электрощитка и конька снега `4с2` в Blender, приглушение зимней зелени туи `YARD036`, отступ HUD-тоста `82f → 96f`) и добавить автоматические ассерты `VIS-005/007/008` в `run_berezhki_smoke_qa.py`.

## 2. Action Plan (План действий)
1. В `Tools/build_sprint20_p0_remediation_blender.py` (или `Tools/build_sprint21_qa006_polish_blender.py`): удалить сиротский `poly[270]` (`S≈38.77, D≈2.12, Z≈0.95`) и микро-осколки над лавками E4/E5; перекрасить монтажную коробку справа от двери `4с2` в серый электрощиток (`mat_idx=4`) с тёмной рамкой; опустить базу снега `4с2` до `Z=2.235/2.595` и выровнять конёк.
2. В `Assets/Game/Runtime/SeasonController.cs`: приглушить зимний цвет `EvergreenThuja` (десатурация + холодный хвойный оттенок).
3. В `Assets/Game/Runtime/ReconstructionWalk.cs`: сдвинуть `toastMessage` `y = 82f → 96f` и добавить блок `QaSmokeAtmosphereReport atmosphere` в `smoke-result.json`.
4. В `Assets/Game/Editor/UnifiedDistrictV41Build.cs`: добавить `WarmupRenderTarget` перед `unity-pbr20-01` и 2 вечерних кадра (`unity-pbr20-13`, `unity-pbr20-14`).
5. В `Tools/run_berezhki_smoke_qa.py` и `Tools/test_run_berezhki_smoke_qa.py`: добавить проверки и unit-тесты для `atmosphere` (`VIS-005/007/008`).

## 3. Expected Result (DoD)
- `unity-pbr20-01` чистый с первого кадра, сняты и осмотрены 14 зимних GPU-кадров (12 день + 2 вечер), `test_run_berezhki_smoke_qa.py` PASS, `SMOKE_QA_PASS` с зелёной секцией `atmosphere`.

## 4. RACI & Роли
- **Responsible:** QA Automation Engineer & Environment Artist
- **Accountable:** Scrum Master
- **Consulted:** PBR21 QA Auditor (`a7e90980`), Senior Code Reviewer
- **Informed:** Product Owner / Пользователь


## 5. Actual Result (Фактический результат — 09.12.2026)
- Внедрён 1-кадровый прогрев RenderTexture (`unity-pbr20-01` чистый с первого кадра) + 2 вечерних GPU-кадра (`unity-pbr20-13`, `unity-pbr20-14`, `PBR20_WINTER_QA_CAPTURE_PASS count=14`); HUD-тост `F1` сдвинут `82f → 96f`; зимняя хвоя туи приглушена в `SeasonController.cs`; конёк снега `4с2` посажен на крышу; секция `atmosphere` добавлена в `smoke-result.json`, `run_berezhki_smoke_qa.py` и `test_run_berezhki_smoke_qa.py` (`4/4 OK`). Замечания ревью (повторяющийся микро-осколок в меше скамейки E4/E5 и серый клин над коньком `4с2`) вынесены в Sprint 22. Статус: `needs_review`.
