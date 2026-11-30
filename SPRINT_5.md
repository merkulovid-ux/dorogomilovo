# Sprint 5 — GitHub-процесс по Dogapp, обновление Unity (Unified V41) и аудит 3D-материалов

Статус: Planning проведён `30.11.2026` после прохождения `Tools/sprint_process.py check --next 5` (`passed`) и прямого поручения пользователя по трём направлениям спринта.

## Зачем — Sprint Goal
**Перенести проект в [merkulovid-ux/dorogomilovo](https://github.com/merkulovid-ux/dorogomilovo) по правилам GitHub из Dogapp, подготовить обновлённый экспорт единой сцены `DorogomilovoUnified.blend` (с врезанной секцией `V41`) для Unity 6 URP и сформировать проверенную матрицу применимости предложенных 3D-материалов.**

## Таймбокс и capacity
- **Период:** `30.11.2026 – 14.12.2026` (`Europe/Moscow`).
- **Capacity:** `6 SP` (прямой выбор пользователя из 3 задач: `GITHUB-001` `2 SP` + `UNITY-011` `3 SP` + `RES-001` `1 SP`, stretch `0`). Каждая карточка укладывается в правило декомпозиции `PROCESS-076` (`≤ 3 SP`).
- **Среда Unity:** локальный редактор `Unity 6000.0.73f1` обнаружен в Windows AppContainer (`LocalCache\Local\UnityEditors\6000.0.73f1\Editor\Unity.exe`); в `Tools/Unity.ps1` и `Tools/Workflow.ps1` добавлен автоматический fallback-поиск. Выполнены реальный batch-импорт `DorogomilovoUnifiedV41.fbx`, сборка сцены `Assets/Game/Scenes/DistrictUnifiedV41.unity`, QA-рендеры (`unity-v41-oblique.png`, `unity-v41-entry5.png`) и сборка Windows-плеера `Builds/DistrictUnifiedV41/Berezhki.exe` (`0` ошибок).

## Что — Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| S5-01 | GITHUB-001 | 2 | Перенос правил GitHub из Dogapp (`GIT_TRACKING_POLICY.md`, `SPRINT_CLOSE_GIT_HYGIENE.md`), очистка `.gitignore`, `Tools/sync_github_project.mjs` + тест, push в `merkulovid-ux/dorogomilovo` и синхронизация GitHub Project #5 | done |
| S5-02 | UNITY-011 | 3 | Экспорт актуального `DorogomilovoUnified.blend` (с секцией `V41`) в `FBX + PBR v2`, roundtrip-проверка, C# сборщик `UnifiedDistrictV41Build.cs`, реальная сборка сцены `DistrictUnifiedV41.unity`, QA-кадры и `Builds/DistrictUnifiedV41/Berezhki.exe` | needs_review |
| S5-03 | RES-001 | 1 | Исследование 8 предложенных источников 3D-моделей (Asset Store, Sketchfab, CGTrader, TurboSquid, UNITYHUB.PRO) с матрицей «цена / лицензия / URP / экстерьер / применимость» | done |

## Definition of Done
- `GITHUB-001`: правила Dogapp адаптированы и подключены; fake-API тест `Tools/test_github_project_sync.mjs` пройден; в публичном репозитории `merkulovid-ux/dorogomilovo` нет секретов, личных фото (`References/`) и тяжёлых бинарников; GitHub Project #5 (`Dorogomilovo`) создан и идемпотентно синхронизирован с `BACKLOG.md` и `BACKLOG_ESTIMATES.json`.
- `UNITY-011`: экспортирован `DorogomilovoUnifiedV41.fbx` + `manifest.json` (`fbx_urp_explicit_pbr_v2`, `1335` мешей, `92` материала), пройдена независимая roundtrip-проверка в Blender 5.2.3 (высота дома №4 `30.35 м`, `District Ground/Asphalt/Paving` на месте), выполнен реальный прогон `Unity 6000.0.73f1` (`IMPORT_PASS`, `1332` меша, `896` V41, `1173` коллайдера, `Berezhki.exe` `360 893 760` байт, `0` ошибок) и визуальный осмотр QA-рендеров; ожидает человеческой приёмки (`needs_review`).
- `RES-001`: сохранён отчёт `00_Admin/ASSET_SOURCES_RESEARCH_2026-11-30.md` с проверкой цен, лицензий, совместимости с URP и юридико-безопасным вердиктом по каждому источнику.
- `Tools/sprint_process.py current` → `passed`.
