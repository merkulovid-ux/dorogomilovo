# Sprint 12 — Инструмент нарезки видео, исправление 3 замечаний пользователя, фасад дома №6, `PROCESS-085` и живой OmniRoute (`TOOLS-064`, `PROCESS-085`, `YARD-021`, `ENV-003A`, `PROCESS-086`)

Статус: **ЗАКРЫТ** (`8 / 8 SP` реализовано и проверено технически, `carryover = 0 SP` — восьмой спринт подряд) `02.12.2026`. Planning завершён после `sprint_process.py check --next 12` (`passed`) и сквозного аудита 6-агентного роя (Геодезист, Архитектор, Строитель, 3D/Tech Artist, QA/Фотограмметрист, PO — `00_Admin/SWARM_AUDIT_SPRINT12_2026-12-02.md`). Review, Retrospective, Forecast и PBR перед Спринтом 13 завершены.

## Зачем — Sprint Goal
**Устранить все 3 живых замечания пользователя по двору (полный въезд откатных ворот в полый короб, чистый забор собачьей площадки без наслоения решёток, снятие ошибочного мурала `A07` с южного гаража + постановка `REF-066` в бэклог до видео) и скрытые дефекты `4с2`/3-го гаража (`YARD-021`), подготовить протестированное локальное решение нарезки завтрашнего видео двора на резкие скриншоты (`TOOLS-064`), внедрить единый координатный модуль и `COURTYARD_PROPORTIONS_AUDIT 10/10` (`PROCESS-085`), закрыть серый южный фон двора фасадом дома №6 «Экономика» (`ENV-003A`) и восстановить живой бесплатный советнический review OmniRoute (`PROCESS-086`).**

## Таймбокс и capacity
- **Период:** `02.12.2026 – 16.12.2026` (`Europe/Moscow`).
- **Capacity:** `8 SP` (`TOOLS-064` `2 SP` + `PROCESS-085` `1 SP` + `YARD-021` `2 SP` + `ENV-003A` `2 SP` + `PROCESS-086` `1 SP`, stretch `0`; все карточки ≤ `2 SP`, rolling velocity Sprint 9–11 = `8.00 SP/цикл`).
- **Дисциплина:** `WIP ≤ 1`, GitHub Issues + Project #5 — единый источник задач (`ADR-0001`), `IID`, `grill-me`, `PROCESS-075..086`, `COURTYARD_PROPORTIONS_AUDIT 10/10`.

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S12-01 | TOOLS-064 | 2 | Бесплатное локальное решение нарезки видео двора `Tools/extract_video_keyframes.py` (`ffmpeg` + `OpenCV` Laplacian sharpness + HSV/SSIM dedup + `--mode colmap` + `manifest.json` + `contact_sheet.html`), памятка съёмки `00_Admin/VIDEO_FRAME_EXTRACTION_GUIDE.md` и реальный smoke-test `Tools/test_extract_video_keyframes.py` (`PASS`) | done |
| S12-02 | PROCESS-085 | 1 | Единый координатный/PNG helper `Tools/courtyard_frame.py` + `Tools/test_courtyard_frame.py`, перевод `export_unified_v41_to_unity.py` на `courtyard_frame.py` и расширение `COURTYARD_PROPORTIONS_AUDIT` до `10/10` (#9 `no_duplicate_dogpark_fences`, #10 `sliding_gate_box_aligned`), точное центрирование таблички «ПОДЪЕЗД 2» (`-0.690 м` по трансому) | done |
| S12-03 | YARD-021 | 2 | Все 3 замечания пользователя + конструктивные правки Строителя: полый П-образный короб ворот (`S = -11.072`, `D = [9.18, 13.43]`, удлинённый рельс `13.385 м`, в Unity `gateSlideDir = AXIS_OUT * 4.18f`), чистый одинарный забор собачьей площадки и внутренняя сетка без наслоений + архивация 7 дублей + коллайдер, снятие ошибочного `A07` с `FACE 2` (`REF-066` в `waiting_source`), выравнивание цоколя/парапета `4с2` по 4 реальным рёбрам (с разрывом у `PH-006`) и продление 3-го гаража под реальный угол `2.97°` | needs_review |
| S12-04 | ENV-003A | 2 | Видимый со двора 5-этажный фасад дома №6 «Экономика» (`A13`: архивация дубля-призрака, бежевая кассетная плитка с Normal Map, 2 коричневых пояса, 10 осей окон на восточном фасаде + северный торец, белый арочный входной портик с витражами, фризом и синей табличкой `БЕРЕЖКОВСКАЯ 6`, `≤ 15 000` треуг., `UV0` 100%) | needs_review |
| S12-05 | PROCESS-086 | 1 | Актуализация allowlist бесплатных текстовых моделей AI Horde в `00_Admin/OMNI_ROUTE_POLICY.json` и `Tools/consultant.mjs` (`models` по `discovery_url`, guard `aihorde/` и `≤ 480` токенов, `9/9` unit-тестов), реальный живой прогон OmniRoute и валидация `check_consultant_receipts.mjs` | done |

## Definition of Done
- `TOOLS-064`: `python -X utf8 -m unittest Tools/test_extract_video_keyframes.py` → `PASS`, гайд `VIDEO_FRAME_EXTRACTION_GUIDE.md` создан.
- `PROCESS-085`: `Tools/courtyard_frame.py` + `test_courtyard_frame.py` `PASS`, `COURTYARD_PROPORTIONS_AUDIT_PASS checks=10 errors=[]`, табличка «ПОДЪЕЗД 2» строго по центру трансома.
- `YARD-021` & `ENV-003A`: Blender-first (`DorogomilovoUnified.blend`, все блоки `≤ 15 000` треуг., `EXPORT_UV_AUDIT yard_missing_uv=[]`), eye-level Blender QA + свежие Unity 6 URP рендеры проверены глазами, `Berezhki.exe` (`UNITY_EXIT_CODE=0`, `WALKABILITY_AUDIT_PASS checked=11 blocked=0`).
- `PROCESS-086`: `node --test Tools/consultant.test.mjs` `PASS`, `Tools/consultant.ps1 models` показывает `≥ 2` модели `advertised: true`, живая квитанция проверена `check_consultant_receipts.mjs`.
- `Tools/sprint_process.py current` → `passed`, `check --next 13` → `passed`, GitHub Issues + Project #5 синхронизированы (`0` дрейфа), `git push origin master`.
