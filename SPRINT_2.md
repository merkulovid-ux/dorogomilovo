# Sprint2 — проверяемая сборка гаражей в Unity

Planning14.11.2026 после фактическихReview/Retro/Forecast1; preflightcheck--next2PASS. Прямое разрешение пользователя: запланировать и провести следующийспринт. Новых платных/внешнихсервисов нет. Роли — аналитические перспективы Codex; человеческаяприёмкаpending.

## Цель и capacity

Проверить существующую детализированную черновую гаражнуюсборку в игровомконтексте, не заменяя её примитивами и не объявляя точной скрытуюформу. Capacity3SP — осторожнаягипотеза по одномуциклу с3SPimplementation; не обещание календарногосрока. WIP1, stretch0.

|Sprint ID|Backlog ID|SP|Ожидаемый результат|Статус|
|---|---|---:|---|---|
|S2-01|YARD-002A|2|Текущая Unityгаражнаясборка: проверены связность/стык/коллизии/F3, свежий кадр, сохранены детали и явная неопределённость|done|
|S2-02|PROCESS-069A|1|Автоматический guard допускаpluginbenchmark после успешного baseline; отказ оформляет infrastructure_error и не считается несовместимостью|done|

## Ready / Example Mapping / границы

YARD002A — новый дочерний проверочныйсрез YARD002; прежний родитель не закрывается и не получаетSPзаднимчислом. Основные источники: существующий GarageCandidates.blend, фактический manifest/Unityscene и подтверждениепользователя физическойсвязности. Измерения скрытогостыка, число/типвсехворот, точнаяпривязка и полнаяфотоприёмка остаютсявYARD002. Уже выполненное построениесетки не оцениваетсяповторно;2SP относятся только к новому сквозномутесту/инструментированию в Unity.

PROCESS069A — новыйдочерний1SPсрез автоматическогоguard, не ремонтсамогоUPM. РодительPROCESS069 и EXPORT060 остаются открыты: исправлениесреды и полноценноеприменимоесравнениеlive-sync не объявляютсясостоявшимися. Отказbaseline — ожидаемаяветкаguard, неуспехплагина.

## DoD / проверки

Существующаяархитектура/гаражныедетали сохранены; sourcehashиrollback. Unitytestнаактуальнойсцене, геометрическаясвязностьпослеweldшвов, лучи/коллизиистыка, фактическаявидимостьF3 и свежийPNG. Ошибкификсируютсяиисправляются; pendinghumanacceptance отдельно. Дляguard: реальныеbaselinelog+негативныепробы с запретомpluginстарта; успехветки неимитируетUnityruntime. Productиprocessdoneраздельно, parent/childSPнедублировать.

LeadS2-01:Unity/tools engineer; supportingQA/sourceanalyst. LeadS2-02:tools engineer→QA. Передача результатаScrumMaster→пользователь с limitations. RC01/02/08/11/12 сохраняются. Review2с продуктовымисследованием/панелью/доступностьюOmniRoute, затемотдельныеRetro2с процесснымисследованием/forecast2. Не создаватьSprint3безпорученияпользователя.

## CarryoverизSprint1

EXPORT0605SPunfinishedвproductbacklog, не спрятано и не переоценено какDone. Вэтот3SPcommitment не входит полнаяпочинкаUPM. Решениеобусловлено неготовойсредой и приоритетом продуктового результата; подробныйscopeEXPORT060сохранён.

14.11 subsequent completion by user request: carryoverEXPORT060andPROCESS069 nowdone; original3SP commitmentunchanged. See00_Admin/EXPORT_060_COMPLETION.md and supplementalReview/Retro/Forecast. NoSprint3committed.
