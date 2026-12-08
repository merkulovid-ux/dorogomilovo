# Sprint 18 Retrospective (`2026-12-08`)

## 1. Что сработало отлично (Keep)
1. **4-агентный межспринтовый PBR-рой до старта разработки (`00_Admin/PBR_SWARM_BEFORE_SPRINT_18_2026-12-08.md`):**
   - Поймал 4 скрытые ловушки ДО написания кода: активный клон `YARD010B :: OSM boundary walls` (настоящий виновник видимых 1.80-м стен), отсутствие `House4 facade — Glass` за удаляемым правым 2F балконом, общее имя материала туи между `YARD017` и `YARD036`, и **8 984 инвертированных грани земли (`normal.z < 0`)** перед снятием `_Cull = 0`.
2. **Жёсткие встроенные ассерты в Blender-скриптах:**
   - Встроенный `assert total_tris <= 12000` в `H4-010D` сразу остановил сборку на `14 624` и позволил быстро оптимизировать шаг прутьев до `11 648` треуг. до запуска Unity.
   - Встроенный `verify_apertures` подтвердил `342/342` луча `V41` ещё на этапе Blender.
3. **Единый экспорт + единая сборка Unity на 7.71 GB RAM:**
   - Финальная сборка `Berezhki.exe` с запеканием Umbra (`1.12 MB`) уложилась в `2m29s` с `0` ошибок.

## 2. Что пошло не идеально (Radical Candor — честный разбор)
1. **Особенность Unity 6 `-batchmode` для `StaticOcclusionCulling.umbraDataSize`:**
   - В первой сборке `StaticOcclusionCulling.Compute()` вернул `ok=True` и реально создал `Assets/Game/Scenes/DistrictUnifiedV41/OcclusionCullingData.asset` (`1 124 184` байт, `470` рендереров), но свойство `StaticOcclusionCulling.umbraDataSize` в batchmode без перезагрузки сцены вернуло `0`, из-за чего наш assert потребовал второй запуск Unity (+2.5 мин).
   - **Исправлено в коде:** `UnifiedDistrictV41Build.cs` теперь проверяет `Math.Max(StaticOcclusionCulling.umbraDataSize, new FileInfo(occAssetPath).Length) > 0`.
2. **Путь к `Unity.exe` после сжатия контекста:**
   - После сжатия контекста потратили 2 короткие попытки на поиск фактического пути `Unity.exe` (`AppData\Local\Packages\OpenAI.Codex_...\UnityEditors\6000.0.73f1\Editor\Unity.exe`).
   - **Действие:** зафиксировать каноническую команду запуска через `Tools/Unity.ps1` / `activeContext.md`, чтобы не тратить время на поиск пути в будущих спринтах.
3. **Внешний AI Horde через локальный OmniRoute:**
   - Остаётся заблокирован хостовым TLS-прокси (`UNABLE_TO_VERIFY_LEAF_SIGNATURE`). Обход SSL не применялся, статус честно зафиксирован `not_run`.

## 3. Улучшения на Sprint 19 (Action Items)
1. Сохранить строгий 4-агентный PBR-рой перед Sprint 19 (`REF-068` + `ENV-003C` + `ENV-003E` + `QA-005` = `8 SP`).
2. Использовать прямое чтение `Unity.exe` из `Tools/Unity.ps1` или известного пути `LocalCache\Local\UnityEditors\6000.0.73f1\Editor\Unity.exe` с первого вызова.
3. В `QA-005` (Sprint 19) прогнать реальный рантайм-запуск `Berezhki.exe` с проверкой `0` ошибок `Player.log` и валидности кадров с включённым Umbra Occlusion Culling.
