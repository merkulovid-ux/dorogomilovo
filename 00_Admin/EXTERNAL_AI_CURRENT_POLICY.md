# External AI selection — user update13.11.2026

Use only OmniRoute for future external-AI requests. Do not call Antigravity or Higgsfield. This direct user update overrides the earlier AI_CONSULTANTS.md recommendation to use both. Local reconstruction and internal review can continue.

OmniRoute requests still require a permitted free route, sanitized minimal context and actual response evidence. A model catalogue is not inference proof. Do not purchase credits, start trials, bypass regional/auth/terms restrictions or route automatically to an unknown-price provider.

The last explicit Antigravity invocation used the requested concrete model Gemini3.8FlashLow via CLI (agy--print through MCP), not a separate API key. It failed with unsupported-location upstreamAPI error and supplied no advice. No retry through another Antigravity model is authorized by this current policy.

## Уточнение пользователя16.11.2026
Пользователь явно разрешил передачу материалов текущего проекта через OmniRoute («передавай все данные без ограничений»,«разрешаю»). Референсы и необходимый контекст можно передавать для проектных заданий. Ключи/cookies и не относящиеся к задаче корпоративные материалы не нужны. Это не отменяет бесплатность, условия провайдеров и запрет обхода доступа. РеальныйQAзапросAIHordeвернул404; успешного ответа нет.

## Явное подтверждение получателя —17.11.2026
Пользователь ответил «Да, разрешаю AI Horde» на запрос о передаче краткого проектного QA-текста через OmniRoute. Согласованные границы: без фото, физического адреса, ключей и cookies. Параметр project_data_consent в OMNI_ROUTE_POLICY.json теперь explicit_AI_Horde_approved. Новые согласования того же получателя/объёма не требуются; модельный ответ остаётся консультативным, бесплатность обязательна.

17.11 PROJECT_QA_LIVE: после подтверждения реально выполнен проектный QA-запрос через OmniRoute/AIHorde/Qwen3-14B (run f1a35325-c0a1-43eb-9ca6-e0f67434f6b4,616токенов,HTTP200,finish=stop). Предыдущие404 и ожидание согласия — история, не текущее состояние маршрута. Фото/адрес/ключи/cookies не отправлялись.

## Распределение задач через OmniRoute — 18.11.2026
Пользователь попросил по максимуму поручать задачи OmniRoute. В каждом рабочем инкременте выделять пригодные независимые поручения через разрешённый бесплатный маршрут: сверка гипотез, критерии QA, разбор ошибок и небольшие черновики. Вести фактический журнал модели, результата и решения по нему. Учитывать границы согласия на передачу данных. При недоступности маршрута фиксировать причину и продолжать локальную работу.

23.11. Для короткой проверки формулировок перед Review задавай точный формат и предел объёма ответа в самом поручении. На том же лимите 600 запрос с четырьмя короткими пунктами дал два ответа с finishReason=stop, тогда как предыдущая свободная формулировка дала два length. При length сверяй только завершённые наблюдения. Результат проверен на V26, сходство моделей фасада оценивается по фото. Запуск e7e4c6f3-05dd-45dc-b606-b90f2f7ae939 в Evidence/OmniDebug20261117/consultations.

25.11. При недоступности локального OmniRoute проверить слушателя 127.0.0.1:20128. Если слушателя и процесса запуска нет, запустить установленный экземпляр из Documents/OmniRoute командой node scripts/dev/run-next.mjs start с PORT=20128 и HOSTNAME=127.0.0.1. Дождаться HTTP 200 на /api/health. Если preflight сообщает, что Qwen3-14B отсутствует в живом каталоге, для одиночной консультации указать --model aihorde/koboldcpp/gemma-4-E4B-it. Парная проверка возможна, когда доступны две разные разрешённые модели. Gemma ответила штатно в запуске 5c4d48d9-640a-499e-bb2f-9702b4597210. Доступность обеих моделей проверяется перед каждым вызовом.

30.11. Диагностика 403 на бесплатных воркерах AI Horde (`noauth` без kudos) показала жёсткий лимит `512` выходных токенов на воркерах (`gemma-4-E4B-it`). В `Tools/consultant.mjs` параметр `maxOutputTokens` снижен с `600` до `480`, чтобы бесплатные консультации проходили штатно без kudos и без платного fallback.

Уточнение пользователя 01.12.2026. Antigravity больше не использовать в этом проекте. По внешним консультациям действует ранее согласованное правило OmniRoute.

02.12.2026 (`PROCESS-086`, Спринт 12). Устранён баг команды `Tools/consultant.ps1 models` (ранее запрашивала локальный список image-моделей `127.0.0.1:20128/api/v1/models`, из-за чего все текстовые модели помечались `advertised: false`). Теперь `models` проверяет готовность локального роутера `/api/health` и живой текстовый каталог `policy.discovery_url` (`https://oai.aihorde.net/v1/models`), а `guard()` жёстко проверяет `no_paid_fallback: true`, префикс `aihorde/` и лимит `max_output_tokens <= 480`. Обновлён allowlist живых бесплатных моделей (`primary: aihorde/Qwen/Qwen3.8-Flash-Next`, `verifier: aihorde/koboldcpp/gemma-4-E4B-it`, резерв: `Llama-3.2-3B-Instruct-Q4_K_M`, `Qwen3.8-27B`, `Ministral-3-3B-Instruct-2512-Q4_K_M`). Живой тест `runId=e8434c3b-831b-41a1-9270-d2ff29cf8c1e` (`Qwen/Qwen3.8-Flash-Next`, `finishReason=stop`, `236` токенов, `cost=0 USD`, `13.5 с`) прошёл штатно. Примечание по качеству: на русском тексте `Qwen3.8-Flash-Next` в конце 3-го пункта сгенерировала мелкий словесный артефакт, поэтому для ответственных формулировок на русском предпочтительно сверять или вызывать `gemma-4-E4B-it` / англоязычный QA-запрос.
