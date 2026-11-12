# Antigravity Consultant MCP

## Назначение

`PROC-LLM-MCP-01` добавляет локального внешнего LLM-консультанта для Dogapp.

Интеграция использует официальный Google Antigravity CLI `agy` и локальную OAuth-сессию пользователя. В проект не добавляются Gemini API keys, Google GenAI SDK keys, reverse-engineered cookies, OAuth tokens, passwords или `.env` values.

## Архитектура

```text
Codex -> local MCP server -> node-pty -> agy --print -> Antigravity OAuth session
```

Реализовано:

- `scripts/antigravity-consultant-mcp.mjs` - MCP stdio server;
- `scripts/antigravity-consultant-core.mjs` - безопасный запуск `agy`;
- `scripts/smoke-antigravity-consultant.mjs` - live smoke без секретов;
- MCP tool: `ask_antigravity`;
- модель по умолчанию: `Gemini 3.5 Flash (Medium)`;
- readiness check: `npm run tools:antigravity:ready`;
- live smoke: `npm run tools:antigravity:ready -- -Smoke`.

## Почему нужен PTY fallback

На Windows `agy --print` может возвращать пустой stdout, если его запускает другой процесс, pipe или redirect. Это подтверждается открытой проблемой `google-antigravity/antigravity-cli#76`.

Поэтому проектный MCP-runner на Windows использует `node-pty`, чтобы дать Antigravity CLI настоящий terminal/ConPTY transport. Обычный stdio transport оставлен как fallback для не-Windows окружений или явного `ANTIGRAVITY_CLI_TRANSPORT=stdio`.

Дополнительно runner удаляет только устаревшие `.tmp` conversation-файлы старше 5 минут под `%USERPROFILE%\.gemini\antigravity-cli\conversations`, потому что для Windows описан отдельный upstream-риск с rename `.tmp` -> final conversation file.

## Безопасность

Перед live consultation runner временно сужает Antigravity settings на время одного вызова и затем восстанавливает исходный `settings.json`:

- `allowNonWorkspaceAccess: false`;
- `enableTerminalSandbox: true`;
- `toolPermission: strict`;
- `trustedWorkspaces`: только временная consultation-папка;
- `permissions.allow`: пустой;
- `permissions.deny`: `command(*)`, `unsandboxed(*)`, `write_file(*)`, `mcp(*)`, `execute_url(*)`;
- `permissions.ask`: `read_url(*)`.

Это нужно потому, что текущие пользовательские Antigravity settings могут быть шире, чем допустимо для консультационного MCP. Runner не читает и не печатает OAuth credentials, cookies, passwords, private keys, `.env` values или VM secrets.

## Контракт инструмента

`ask_antigravity` используется только для second opinion:

- architecture review;
- UX/UI review;
- QA strategy;
- process/tooling review;
- risk analysis.

Нельзя отправлять в tool:

- токены, пароли, cookies, private keys;
- `.env` contents;
- VM credentials;
- GitHub tokens;
- персональные данные владельцев или чувствительные данные питомцев;
- медицинские утверждения без eval/source gate.

Ответ Antigravity является advisory input, а не source of truth. Source of truth остается `BACKLOG.md`, sprint docs, tests и project verification gates.

## Проверка

```powershell
npm run tools:antigravity:ready
npm run tools:antigravity:ready -- -Smoke
```

Ожидаемый successful smoke:

```text
Antigravity Consultant readiness: ready
Smoke request through MCP runner succeeded. status=ready transport=pty
```

Дополнительно проверено через MCP client:

```text
tools=ask_antigravity
isError=false
```

## Известные ограничения

- Antigravity CLI все еще зависит от локальной OAuth-сессии пользователя. Если `agy` попросит login, нужно один раз запустить `agy` вручную и пройти browser/code OAuth flow.
- Если Google ограничит аккаунт, локацию или конкретную модель, readiness должен вернуть `account-ineligible`, а не маскировать ошибку.
- Не используем чтение внутренних SQLite/protobuf conversation stores как production fallback: формат нестабилен и может случайно подтянуть контекст других проектов.
- Если Antigravity обновит `--print` и non-TTY stdout заработает штатно, PTY fallback можно оставить как Windows-safe режим или заменить после отдельной проверки.

## Проверка доступности 24 сентября 2026

При подготовке к ретроспективе Sprint 16 консультация через `ask_antigravity`
с моделью по умолчанию `Gemini 3.5 Flash (Medium)` вернула отказ
`account/location is not eligible for this model`. Команда `agy models`
успешно показала каталог моделей, в том числе `gemini-3.8-flash-medium`, но
повторный MCP-запрос с ней вернул тот же отказ. Прямой короткий вызов CLI с
`gemini-3.8-flash-medium` также завершился `Eligibility check failed`.
Каталог моделей доступен, генерация для текущего аккаунта/локации — нет.
Советник не дал содержательного ответа; `PROC-LLM-06` остаётся blocked.
Перед следующим использованием нужен короткий реальный ответ через MCP.

## Источники

- Official Google Antigravity CLI getting started: https://www.antigravity.google/docs/cli-getting-started
- Official Google Antigravity CLI usage/settings: https://www.antigravity.google/docs/cli-using
- Official Google Antigravity permissions: https://antigravity.google/docs/cli-permissions
- Official Google Antigravity CLI reference: https://antigravity.google/docs/cli-reference
- GitHub upstream issue `agy --print / -p silently drops stdout`: https://github.com/google-antigravity/antigravity-cli/issues/76
- GitHub upstream issue Windows `.tmp` rename risk: https://github.com/google-antigravity/antigravity-cli/issues/217
- Habr OAuth/MCP proxy pattern: https://habr.com/ru/articles/1030302/
