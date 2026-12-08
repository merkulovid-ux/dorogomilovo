# Sprint 14 — ретроспектива

Статус: проведена `08.12.2026` строго по шаблону `00_Admin/SPRINT_RETROSPECTIVE_TEMPLATE.md` (с Process Recall, разбором опыта лёгкой нарезки 4K HDR видео, измерением эффекта Blender-QA до экспорта, честной фиксацией z-fighting люка и upstream-недоступности AI Horde, и конкретными Action Items на Sprint 15).

## Process Recall — проверенные правила

Перед анализом восстановлены и сверены:
- `AGENTS.md` (проекта и плагина `dorogomilovo-project`), `00_Admin/TEAM_RULES.md`, `00_Admin/ADR/ADR-0001-github-ssot-and-visual-atlas.md`, `00_Admin/ADR/ADR-0002-seasonal-architecture-winter-spring-summer.md`
- `.ai-workspace/RECONSTRUCTION_WORKFLOW.md` (`RC-01..RC-12`), `00_Admin/VISUAL_REFERENCE_ATLAS.md` (`Зона U`), `00_Admin/REF066_VIDEO_INTAKE_2026-12-04.md`
- `SPRINT_14.md`, `SPRINT_14_REVIEW.md`, `00_Admin/HUMAN_ACCEPTANCE_PACKAGE_V2.md`, `00_Admin/ESTIMATION_AND_FORECASTING.md`, `00_Admin/EXTERNAL_AI_CURRENT_POLICY.md`
- Договорённости пользователя (`04.12.2026`): бережный режим для ПК (без тяжёлого полного перекодирования 4K HDR и без параллельных тяжёлых процессов), решения `grill-me` `1A + 2A + 3A` (Зима по умолчанию + `F9`/`F10` переключение на Весну/Лето; кошачий домик, велонавес и ограда спортплощадки `3.9–4.0 м`).

## Что сработало

- **Бережный 2-шаговый разбор 4K HDR видео (`--timeline-step` → `--timestamps`, `-threads 2`) + 4-агентный рой разбора:** позволил без нагрузки на ПК вытащить 82 кристальных кадра из 3.25 GB 4K-видео и с первой попытки 100% точно посадить мурал `A07`, зелёный гараж, консольные ворота и собачью площадку.
- **Промежуточный eye-level осмотр 5 Blender-рендеров ДО экспорта в Unity (`PROCESS-081`):** поймал 3 визуальных дефекта (закрытую боковину кошачьего домика, касание кодового замка с табличкой, вертикальные проволоки калитки >0.86 м) за 2 минуты и сэкономил целую лишнюю пересборку Unity!
- **Готовая инфраструктура `courtyard_alpha_clip` в `export_unified_v41_to_unity.py` + `UnifiedDistrictV41Build.cs`:** позволила за 1 проход получить кристально прозрачную `0.80 м` сетку собачьей площадки без эффекта наслоения.
- **`SEASON-001` (`SEASON_GUARD_AUDIT_PASS seasonal_nodes=60 batched=0 colliders=0`) + `COURTYARD_PROPORTIONS_AUDIT 14/14` + `WALKABILITY 15/15`:** фундамент `ADR-0002` внедрился без единой регрессии и с нулевой мутацией `.blend`. Десятый спринт подряд `carryover = 0 SP`!

## Что не сработало

- **Сборка Unity в batchmode на холодном старте заняла ~43 минуты** (из-за переимпорта 508-мешевого FBX и 9 новых текстур + полной сборки Windows x64 плеера после паузы/перезапуска ПК). При этом процесс отработал стабильно и без ошибок (`UNITY_EXIT_CODE=0`), но промежуточные проверки статуса стоило делать реже.
- **Микро-z-fighting круглого люка перед СВ-калиткой (`Z=0.035..0.062` поверх розовой плитки `Z=0.060`):** на `eye-level-yard031_dogpark_wicket.png` люк уходил чуть ниже нижнего края кадра, поэтому дефект проявился уже на `unity-yard031-dogpark-wicket.png`.
- **Upstream AI Horde в OmniRoute (`gemma-4-E4B-it` и `Qwen3.8-Flash-Next`) вернул `All selected models failed`** — живого внешнего совета на этот раз не получили (честно зафиксировано как `not_run` без платного fallback).

## Причины / повторяющиеся закономерности

- **Коренная причина z-fighting на мелких горизонтальных накладках (люки, разметка, коврики):** при разметке по координате `Z=0.06` без запаса `≥ 0.015 м` над верхним слоем плитки/асфальта (`YARD015 :: Palisadnik Base Lawn & Wicket Path` имеет верх `Z=0.060`) в Unity URP с `nearClipPlane=0.08` и `farClipPlane=2000` возникает z-fighting. *Гипотеза:* вводить правило зазора **`Z_top ≥ Z_surface + 0.015 м`** для всех накладных горизонтальных элементов (люки, крышки, таблички на земле, снежные настилы в `SEASON-003`!).
- **Прямой запуск `Unity.exe` в PowerShell без `Start-Process -Wait`:** асинхронно возвращает управление, поэтому всегда использовать паттерн `Start-Process -FilePath $unity -ArgumentList ... -WindowStyle Hidden -PassThru -Wait` (как в `Tools/Unity.ps1`).

## Действия следующего спринта (Sprint 15)

| Действие | Ответственная роль | Срок / триггер | Критерий и проверка эффекта |
|---|---|---|---|
| Поднять круглый люк перед СВ-калиткой собачьей площадки до `Z=0.062..0.080` (+`0.018 м` над плиткой) в рамках `YARD-030` | 3D Artist | Sprint 15 | На `unity-yard031-dogpark-wicket.png` ноль z-fighting полосок |
| Соблюсти зазор `≥ 0.02 м` над поверхностями и `MeshCollider=0` / `BatchingStatic=0` при моделировании 3D-шапок и сугробов `Season_Winter_Snow` (`SEASON-003`) | 3D/Tech Artist | Sprint 15 | `SEASON_GUARD_AUDIT_PASS`, `WALKABILITY_AUDIT_PASS 15/15`, ноль z-fighting в зимнем режиме |
| В `SEASON-002` проверить отсутствие «грязных» `.mat` в `git status` после переключения `F9` (`Winter/Spring/Summer`) и прогнать парный QA-рендер `Winter` vs `Summer` | Tech Artist / QA | Sprint 15 | `git status` чист по `UnifiedV41Materials/*.mat`, парные рендеры подтверждают мгновенный возврат листвы и травы |
