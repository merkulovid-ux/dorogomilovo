# EXPORT-060 — закрытие перенесённого аудита,14.11.2026

**Решение:** аудит завершён, основной профиль остаётся явный FBX+PBR manifest v2. GLB — независимый контрольный/дополнительный формат. Испытанный TriSync Python-only/manual режим не допущен к переносу основного района из-за наблюдаемых потерь. Закрыт аудит выбора, а не исправлены все сторонние плагины или сходство дома. Human acceptance pending.

## Что было незавершено и что выполнено теперь

Спринт1 был закрыт с переносом EXPORT0605SP; Sprint2 отдельно выполнил guard069A и гаражную проверку. По новому прямому поручению пользователя14.11 фактически закрыт прежний остаток: PROCESS069 clean baseline и применимый live-sync. История Review1/Review2 и их velocity не переписывается задним числом. Это последующее завершение переноса, не скрытый Sprint3 и не дополнительные3SP Sprint2.

1. **Чистый baseline:** отдельный `../ExportBridgeBaseline20261114`, только URP/settings/probe. Unity6000.0.73f1 успешно скомпилировал его, выполнил `ExportBaselineProbe.Run`, exit0. В процессе Codex отсутствовала ALLUSERSPROFILE; передача стандартного PROGRAMDATA как её значения только дочернему Unity устранила прежний UPM500 в проверенных запусках. Системные значения не менялись. [Документация Unity](https://docs.unity.com/en-us/engine/6000.0/manual/packages-list/upm-config/files) подтверждает этот путь конфигурации, но не устанавливает универсальную причину всех ошибок UPM.
2. **Guard:** проверяет хэши входов/редактора/лога, срок и UPM environment contract.16/16 поведенческих проб; реальная положительная ветка допустила plugin preflight, затем настоящий обмен. Не использован-noUpm.
3. **Plugin preflight:** shaderExists=true, shaderError=false, pipelineAssigned=true, exit0, sessionStarted=false.
4. **Обмен:** Blender5.2.3→Unity6000.0.73f1, закреплённый TriSync source63e4885, без нативных модулей. Реальные два процесса/localhost19765, общий immutable fixture v1,11объектов; после импорта отправлены geometry/transform/material изменения v2. Источник .blend не сохранён и SHA не изменился.

## Результат сравнения

| Метод | Доказательство и итог | Решение |
|---|---|---|
| FBX+явныйPBRv2 | Ранее проверены общий fixture, повторное обновление/оси/метры/экземпляры/материалы и стабильность GUID/localFileID/prefab. Текущий production contract49материалов/20мешей подтверждён отдельным свежим14.11 receipt | Основной воспроизводимый путь |
| GLB/UnityGLTF | Общий fixture и обновление проходят; независимый metallic-roughness контроль | Дополнительный; полный GLB Player migration не выполнялся |
| Прямой.blend | Общий fixture и обновление проходят через DCC→FBX-конвертацию; зависимость от Blender на машине | Не основной |
| TriSync manual Python-only | geometryUpdated=true, transformUpdated=true, materialUpdated=true; но stableMeshGuids=false, sharedFrameMesh=false; PBR brick maps отсутствуют | Проверен и отклонён для production в этом режиме |
| MeshSync | Официальная опубликованная матрица перечисляет Blender до3.4, доказанной5.2 связки нет | Исключён по неподтверждённой версии, не объявлен несовместимым |
| Unity FBX Exporter | Официальная автоматическая DCC-интеграция описана для Maya/MayaLT/3dsMax; это Unity→FBX инструмент | Не готовый Blender livebridge; не заменяет наш импорт |

Основания: прежний `References/ToolResearch/BLENDER_UNITY_BRIDGE_AUDIT.md`, `serialized-fixture-review.json`, `v2-checkpoint.json`, свежий `Evidence/Sprint1Close20261114/current-export-verification.json`; [MeshSync matrix](https://github.com/Unity-Technologies/MeshSyncDCCPlugins), [FBX Exporter](https://github.com/Unity-Technologies/com.unity.formats.fbx/blob/main/com.unity.formats.fbx/Documentation~/index.md). Применимость TriSync к нашим линиям подтверждается [матрицей закреплённого автора](https://github.com/zedtiga/TriSync-Blender-to-Unity/blob/63e4885decfaf3edd357863622682764fec28805/docs/COMPATIBILITY.md); наш отказ основан на локальных результатах, не на одной версии.

## Наблюдения TriSync — scope и ошибки

`LiveRun1` — handshake/11мешей, отказ verifier из-за отсутствия пустого AuditRoot. В выбранной отправке ресурсов empty root не перенесён. Не приписывать это всей функциональности плагина. Для `LiveRun2` источник независимо проверил identity root; оси проверены по известному нулевому origin и трём пространственным маркерам. BlenderX→UnityX, BlenderY→UnityZ, BlenderZ→UnityY; длины1м, ортогональность и determinant-1 соответствуют зафиксированной смене осей/ориентации.

В `LiveRun2`: Brick_Right.24→.30; Frame_B+.100000024м вдольsourceX, поперечный сдвиг0; AuditMetalroughness.3→.6. stableMaterialGuids=true. После update Brick_Right и Frame_A получили meshGuid=""; Frame_A/B не сохранили общий mesh. Unity-result=`technical_smoke_partial`, exit2; sender exit0. Orchestrator старой версии записалfailed при этом частичном результате; первичный Unity JSON сохранён без переименования в PASS. Последующий orchestrator различает completed/rejected candidate и инфраструктурный отказ.

132треугольника,11мешей: отсутствующих UV/нормалей0, ненормированных/противоположных нормалей0, shaderErrors0. На кирпичном материале base/normal/roughness map paths пусты; кадр реально просмотрен и показывает красный default вместо исходного brick graph. Alpha.28 и surface1 для стекла сохранены; это не доказывает точный визуальный PBR. Камера техническая/новая, сравнение pixel-to-pixel с прежними FBX камерами не выполнялось. AutoSync/native/Undo/production Player не проверялись у TriSync; нет оснований продвигать его в master.

## Сохранность и воспроизведение

Оба движка закрыты, listener19765 освобождён. Главный blend29413d… и savedscene915ac8c… не изменены. Текущая игровая сборка Sprint2Garage остаётся прежней; повторная сборка без изменений продукта не требовалась. Размерная библиотека не менялась: fixture не является обмером района. Trials обратимы/отдельны, производственных изменений не было. Media snapshot/manifest и финальные hashes — completion-audit.json.

Сохранены `Tools/TriSyncSmoke.cs`, `TriSyncFixtureReview.cs`, `trisync_blender_smoke.py`, `run_trisync_trial.py`. C#harness/review копировать только в изолированный trial Assets/Editor до preflight. Затем baseline receipt → guarded preflight → run_trisync_trial с новым output. Не запускать второй Blender/Unity поверх существующего; сначала проверить PID/endpoint. Профиль Python-only и ручные обновления обозначать явно.

Роли: tools engineer→QA — baseline/обмен/артефакты; QA→Product — выявленные потери и отказ внедрения; Product→ScrumMaster — сравнение и выбранныйFBX; пользовательская приёмка сходства не запрашивается для технического выбора и не выдумывается. OmniRoute20128 не слушает; внешнего советнического ответа нет. Antigravity/Higgsfield не вызывались, платных действий/новых моделей/передачи фото не было.
