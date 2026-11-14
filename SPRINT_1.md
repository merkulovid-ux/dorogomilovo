# Sprint 1 — надёжный обмен Blender/Unity и проверенные фасадные источники

Дата планирования: 11 ноября 2026. Плановый объём — до пяти сфокусированных рабочих дней; календарное окончание не обещается. Первый формальный спринт Game, bootstrap без фиктивной истории. Основа формы — Dogapp Sprint18.

## Цель спринта

Получить воспроизводимый перенос проверяемого фрагмента дома в Unity без потери геометрии/материалов и карту фасадных источников, по которой дальнейшие правки не будут опираться на фотографии соседних домов.

## Основание и capacity

- Пользователь поставил проверку связи Blender ↔ Unity следующей приоритетной работой после корректной сборки и переноса процесса.
- `python -X utf8 Tools/sprint_process.py check --next 1` прошёл до создания этого плана; bootstrap явно оформлен. Предыдущего Game-спринта нет.
- Rolling implementation velocity: `not_measured`. Capacity **8 SP — начальная гипотеза**, а не перенесённая скорость Dogapp. Объём/оценки включают проверку и handoff.
- Берём одно необходимое process/tooling улучшение EXPORT-060 и один продуктовый источник-ориентированный slice H4-002. Иных committed/stretched карточек нет.
- VIS-001 технически проверена, но сходство ожидает обратной связи; не получает выполненные SP задним числом. PROCESS-061 — запуск процесса до этого спринта, вне commitment.
- WIP ≤ 1. Разрешённое автономное продолжение сохраняется; спорные привязки/пользовательская приёмка не заменяются молчанием.

## Sprint Backlog

| Sprint ID | Backlog ID | SP | Ожидаемый результат | Статус |
|---|---|---:|---|---|
| `S1-01` | `EXPORT-060` | 5 | Один модуль/карты: FBX+PBR, .blend, glTF и применимость live-sync/FBX Exporter сравнены; проверен повторный импорт, выбран профиль и rollback | queued |
| `S1-02` | `H4-002` | 3 | Карта источников по сторонам/секциям; дома8/10/Экономика6 отделены от4; спорные детали и расхождения явно перечислены | done |

Committed: **8 SP**. Stretch: **0 SP**. Другие карточки остаются в product backlog. Физический мост к этой задаче не относится.

## Story Mapping и готовность

Путь: подтверждённый источник/размер → малый фрагмент Blender → выбранный экспорт → импорт/повторное обновление Unity → проверка масштаба/материалов/ссылок → прогулка с ростом1.76м → реальная обратная связь → следующая правка фасада.

- EXPORT-060: готовые критерии RC-05/10/11/12, конкретный Given/When/Then в Example Mapping. Пять подходов рассматриваются; несовместимый подход обоснованно исключается, `not_tested` не превращается в PASS. Процедурный Blender-граф не считается переносимым автоматически. Критерий выбора — качество и устойчивость, не популярность/MCP-доступность.
- H4-002: повторно открыта после подтверждённых ошибок идентичности REF-037/038/041. Привязать адрес/сторону/год и выделить наблюдение/гипотезу, не копировать чужие двери. Существующая библиотека размеров сохраняется.
- Непрояснённый контур гаражного стыка не блокирует эти истории; зависимые детальные правки гаражей в этот спринт не входят. Интерьеры исключены.

## Definition of Done

- Каждая история выполняет свои правила/примеры и имеет свежие доказательства на конкретной версии; статусы карточек и sprint row согласованы.
- Экспорт проверяет оси/метры/нормали/UV/PBR/цветовые пространства и повторное обновление ссылок. Варианты сравниваются на одном наборе, исключения/версии/лицензии сохранены.
- Изменение runtime требует build и запуска; документация/источники не запускают дорогую сборку без причины. Внешний вид проверяется просмотром изображений, а не только шейдерным именем или компиляцией.
- Дом4 имеет одну базовую кирпичную палитру; освещение фото не обосновывает разноцветные стороны. Геометрия исправляется в исходнике, затем проверяется фактический экспорт.
- Technical / AI review / human acceptance / release / measured effect раздельны. Human pending до решения; блокирующие вопросы не скрывать.
- Review содержит демонстрацию, продуктовый web-research, аналитическую панель и advisory по доступности. Затем отдельные Retro/процессное web-исследование → собственный forecast → Planning2 с gate.

## Роли и skills

Product → аналитик/художник: критерии и источники. Аналитик → tools/Unity-инженер: модуль и размеры. Инженер → QA: версии/карты/риски/повторный импорт. QA → Scrum Master/пользователь: подтверждённое и ограничения.

Lead первой истории — `game-unity-export`; supporting `game-archviz`, `game-reference-cameras`, `evidence-driven-delivery`, proportional grill-me/grilling. Ведущая рабочая роль — tools/release-инженер. Роли не являются отдельными людьми.

## Начальный срез инструментов и риски

Blender5.2.3, Unity6000.0.73f1/URP; UnityGLTF присутствует как локальный пакет. Актуальная проверенная игра `Builds/ReconstructionVerified/Berezhki.exe` оставлена открытой. Hub service не editor job; новые Blender/Unity процессы запускать после проверки конкретного процесса. Основная модель/сборка сохраняются на время изолированного экспорта.

Git/GitHub Game не настроены: `not_configured`, Dogapp Project не используется. Automation4 остаётся PAUSED. Live-sync совместимость ещё не доказана; бесплатность инструмента не предоставляет лицензию на любые данные. Ограниченная RAM/графика учитываются в объёме проверки.

## События

Planning проведено как аналитическая работа Codex по разрешённому запросу. Refinement двух историй выполнено по их источникам/Example Mapping; это не пользовательская приёмка. Daily — при начале активного исполнения: факт/риск/следующий шаг. Review, Retro и Forecast1 **queued / not_held**, ожидают результата спринта. Журнал — `00_Admin/SPRINT_EVENTS.json`.

Next Scrum event: Sprint 1 Development.


## Адаптация по прямому приоритету пользователя — 11 ноября 2026

Пользователь изменил активную цель: сначала исследовать Higgsfield и применить бесплатное, затем вернуться к backlog. TOOLS-063 — внеплановый пользовательский приоритет, пока без SP и не увеличивает commitment/velocity. EXPORT-060 временно queued после проверенного v2инкремента; следующий по возвращении. WIP1 сохранён.

11.11.2026: TOOLS-063 ждёт самостоятельного входа пользователя в Higgsfield. Публичная проверка и аудит кода продолжаются; платных действий нет. Независимая работа EXPORT-060 возобновлена с WIP1. При получении доступа бесплатность проверяется до запуска, затем приоритет Higgsfield восстанавливается.


S1-01 checkpoint: production PBR v2 /49identity preserved /Windows build0errors /fresh runtimePASS. Reference fidelity pending, live-sync isolated preflight infrastructure_error; EXPORT060 remains in_progress. TOOLS063 signin confirmed, current MCP offer excluded trial. No sprint event marked held.


S1-01 EXPORT060 needs_review (production verified, live-sync preflight infrastructure_error); S1-02 H4-002 in_progress: source-map refresh11zones/33links/14reopened images, exact entrance sections still unregistered. No SP claimed Done; Review/Retro remain not_held.

H4-006 emergent unestimated increment: confirmed missing southern enclosure independent of unresolved entry numbering; WIP1. No added SP/velocity claim.

H4-006 emergent increment delivered source/export/runtime southern enclosure+F4; whole story remains in_progress for lower windows/pipe/cable/roof. No extra SP or humanacceptance claimed.

13.11.2026 user resumed: TOOLS063 bounded garage silhouette review in Higgsfield existing real-contour project.12Google originals SHA-verified References/GooglePanoramas20261113;11uploaded excluding corporate-sidebarGP03. Capture dates2016/2019/2021, publication2022 separate. No metric measurements inferred; historical booth/fence variants not merged. Exact garage footprint remains hypothesis; production master untouched. Latest scene output/checks pending.

13.11.2026 end checkpoint: user requested wrap up Higgsfield due low credits. Agent idle afterr9; no new requests. Exact regular export r9 downloaded, ArtSource/ExternalStudies/Higgsfield/DorogomilovoGP09DetailR9.glb; independently imported Blenderfactory. Four original building/playground contoursPASS; garage1component/nonmanifold0 afterseamweld, volume1025.946m3 (model only). R8also preserved. GP09detail candidate pipe/jog/branch+valve/blackriser+basementwedge/cover, actual neutral BlenderPNG viewed. Coarse valve/cover and9roughsizepriors NOT photoaccepted or placed. ArtSource/Blender/Studies/HiggsfieldGP09DetailCandidate.blend. Tools063+H4006needs_review,WIP0. Mainmaster29413d unchanged; Unityunchanged. Next local sourceproportion check and integration onlyafterregisteredpose. Firstvalidationhouse4mismatch was LBLmesh wronglyincluded; prefixfilterfixed, failedreceiptpreserved. Dimensionvalidator nowaccepts existing ratio records;288recordsPASS. Snapshotbefore1390files669784919bytes. No purchases; UIwarned>90%creditsused, exactbalanceunverified.

13.11 H4006 local refinement and Unity transfer complete increment: GP09PipeRefinedCandidate.blend rightupturn/roundedvalve/leftstub/darkband; source44othermeshes preserved. Export GP09Pipe9mesh3materials excludesproxywall/uncertaincover. Parent-rootdeletion initiallyshiftedparts100m; sourceworldpose preservation fixed, physicallybounded checks added (notmanifestselfcomparisononly). IndependentFBXroundtripmax16micrometre; actualUnityprefab and URPLit source-facingPNG reviewed,5.6x3.28852x.19201m. Unityinitialuntitledsceneadditivefailure fixedbatchonlySinglefallback; failedreceipts preserved. Housemasterunchanged; prefab isolated Assets/Game/Art/Studies/GP09Pipe/GP09Pipe.prefab.7newprior dimensions, library295PASS. Exactpose/metric sizes/coverdirection pending; needs_review, WIP0. No newexternalAI/Higgsfieldrequests or credits. Next source-to-house registration/integration, not endless cosmetic variants.

14.11 resume Sprint1 H4006 incremental reconstruction; RC01/02/03/04/11, artist+QA perspectives. Source review established GP09SOUTH GABLE, notlongrear; X→n,Y→u,Zup. Rebuilt whole-house candidate ArtSource/Blender/District/Berezhkovskaya800SouthServicesCandidate.blend, preserved BeforeBranchReview variant/master29413d. Added44objects: along-gable slope cover, gasline/branch,2groundwindows+grilles. Previousbranch onwindowaxis corrected tobetweenwindows, cover ends beforebranch.44newobjects,346originalmeshcounts retained, newclosedmesh normals recalculated/nonmanifold0, fresh PNGopened. Actualworldpose/proportions remain priors, no productionmaster/Unityreplacement. Sourcecorner/canopy/upperbalcony alignment still needs calibratedreview. Backlogneeds_review WIP0; Review/Retro notheld, humanacceptancepending. Externalproviders userONLYOmniRoute; priorGemini3.8FlashLow CLI failedunsupportedlocation/noadvice. CurrentOmniRouteport20128notlistening; noverifiedfreeinference thisturn, no retry/spending.

14.11 цикл закрыт послеReview/Retro: implementation3/8SP, EXPORT0605SPвозвращенывbacklog, humanacceptancepending. Не утверждается полное достижение sprintgoal. См.SPRINT_1_REVIEW.md и SPRINT_1_RETROSPECTIVE.md.

14.11 subsequent carryover closure: EXPORT060auditdone after originalReview1, realTriSyncmanualtest rejected forproduction; FBXv2 retained. Historical3/8SPatReview notrewritten. See00_Admin/EXPORT_060_COMPLETION.md.
