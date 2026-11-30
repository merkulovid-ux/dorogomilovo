# Execution Principles For Data And Analytics 2026-04-15

## Purpose

Этот документ фиксирует кросс-проектные принципы исполнения для задач, связанных с:
- аналитикой данных
- импортом выгрузок
- traceability и matching
- dashboard/output слоями
- parser/schema/API изменениями

Он не заменяет project-local rules, а задает стандарт по умолчанию.

## Core Principles

### 1. Think Before Coding

Перед любым изменением parser, schema, API или dashboard logic сначала фиксируются:
- бизнес-вопрос
- grain данных
- success criteria
- способ проверки

Нельзя начинать с кода, если не определено:
- что является строкой истины
- какой join допустим
- что будет считаться завершенным результатом

### 2. Simplicity First

- Разные source layers сохраняются отдельно, пока надежный join не доказан.
- Простая и проверяемая модель важнее преждевременной универсальности.
- Нельзя схлопывать `signals`, `issues`, `epics`, `cases` и `events` в одну сущность только потому, что у них есть похожие поля.

### 3. Surgical Changes

- Изменения должны быть минимальными и обратимыми.
- Новая интеграция не должна тянуть за собой случайный рефакторинг соседних слоев.
- Parser, schema, export и UI меняются отдельно, если нет жесткой причины менять их вместе.

### 4. Goal-Driven Execution

Каждая задача должна заканчиваться проверяемым output:
- новая таблица
- новый export
- новый API endpoint
- audit с цифрами
- doc с зафиксированным решением

Недостаточно "добавить поддержку" без явного output и verification.

## Integration Standard

Для любой новой data-интеграции или traceability-связи обязательно фиксировать:
- `grain`
- `join_strategy`
- `confidence`
- `verification`

Минимальный operational output:
- `Source`
- `Rule`
- `Example`
- `Question`
- `Output`
- `Check`

## Matching Semantics

Обязательное различие:
- `hard_key_match`
- `soft_name_match`
- `no_match`

Правило доверия:
- `soft_name_match` не должен трактоваться как эквивалент `hard_key_match`
- confidence должен быть явно виден в downstream output
- executive layer не должен молча поднимать soft link до статуса факта

## Backlog Standard

Для data-slice задач `Example Mapping` не отменяется, а дополняется.

Минимальный шаблон data-story:
- `User Story`
- `Source`
- `Rule`
- `Example`
- `Question`
- `Output`
- `Check`

## Verification Standard

После реализации нужно явно проверить:
- сколько строк импортировано
- сколько связалось
- сколько связалось надежно
- сколько осталось спорным
- совпадают ли snapshot, live API и exports

## Practical Use

Этот документ особенно применять для:
- Excel/Jira export ingest
- epic traceability
- quality/anomaly layers
- dashboard summary contracts
- data validation audits
