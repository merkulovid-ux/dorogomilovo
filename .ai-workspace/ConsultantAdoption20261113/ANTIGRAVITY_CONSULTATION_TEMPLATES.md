# Antigravity Consultation Templates

Дата: 2026-06-09

## Назначение

`PROC-LLM-02` превращает Antigravity из ad hoc советчика в воспроизводимый advisory-review инструмент для Dogapp.

Antigravity не является source of truth. Решение остаётся за Codex + пользователем, а источниками истины остаются `BACKLOG.md`, sprint docs, tests, screenshots, release gates и проектные правила.

## Общие правила

Перед консультацией:

1. Определить backlog ID, sprint context и конкретный вопрос.
2. Убрать секреты и чувствительные данные.
3. Передавать только нужные выдержки: acceptance criteria, affected files, non-secret snippets, test output summary.
4. Запрашивать критичный second opinion, а не генерацию кода.

После консультации:

1. Показать ответ Antigravity в чате дословно.
2. Отделить advisory feedback от решения Codex.
3. Разложить каждое полезное предложение в одно из состояний:
   - `accepted`: добавлено в backlog, sprint scope, code/doc change или checklist;
   - `rejected`: явно отклонено с причиной;
   - `deferred`: добавлено в backlog как будущая задача;
   - `not-applicable`: не относится к текущему MVP/scope.
4. Не действовать молча по совету Antigravity.
5. Если Antigravity вернул timeout/CLI/OAuth/temp-cleanup error, записать fallback и продолжить Codex workflow.

## Что нельзя отправлять

- GitHub tokens, OAuth tokens, cookies, passwords, private keys.
- `.env` contents.
- VM credentials, SSH private keys, database credentials.
- Реальные персональные данные владельцев или чувствительные данные питомцев.
- Медицинские/ветеринарные claims без source/eval gate.
- Полные большие файлы, если достаточно короткой выдержки.

## Prompt Template: Sprint Planning

```text
Role: advisory second-opinion reviewer.
Language: Russian.
Context:
- Project: Dogapp, MVP1 = digital dog passport, reminders, pet CRUD, health record CRUD, Android APK.
- Sprint: [number]
- Latest velocity/capacity: [summary]
- Candidate backlog items: [IDs + short acceptance criteria + SP]
- Constraints: one item at a time, local BACKLOG is source of truth, GitHub Project mirrors statuses.

Question:
Review the sprint candidate scope. Identify overcommitment, missing dependency, sequencing risk, and one process improvement that should not crowd out product work.

Do not request secrets or write code.
Return:
1. Scope risks
2. Recommended committed scope
3. Stretch / defer
4. Backlog/process additions
```

## Prompt Template: Architecture / Data Model

```text
Role: advisory architecture reviewer.
Context:
- Backlog ID: [ID]
- Goal: [goal]
- Current model/types/repository boundary excerpt: [short snippet]
- Affected files: [paths]
- Known constraints: Supabase-ready, no direct storage calls from screens, privacy first.

Question:
Review the proposed architecture/data boundary. What can break, what should be simplified, and what tests or example mappings are needed?

Return:
1. Risks
2. Recommended boundary
3. Tests/checks
4. Accepted/deferred backlog implications
```

## Prompt Template: UX/UI Review

```text
Role: advisory UX/UI reviewer.
Context:
- Backlog ID: [ID]
- Screen(s): [routes/screens]
- User segment: [new dog owner / experienced dog owner]
- Screenshot observations: [brief]
- Design constraints: Calm Care brand, Material/current Google components where relevant, Russian copy preserved unless task says otherwise.

Question:
Review visual hierarchy, spacing, touch targets, wording risk, empty/error states, and mobile WebView usability.

Return:
1. Highest-risk UX issues
2. Concrete fixes
3. What to verify in screenshots
4. What to add to backlog if out of scope
```

## Prompt Template: QA Triage

```text
Role: advisory QA triage reviewer.
Context:
- Backlog ID: [ID]
- Changed areas: [files/components]
- Failed/passed checks: [summary]
- Relevant logs: [short non-secret excerpts]
- Known device/browser state: [emulator/device/preflight if relevant]

Question:
Classify failures as app bug, test instability, environment issue, or expected snapshot drift. Recommend the smallest verification path.

Return:
1. Failure classification
2. Repro / isolation steps
3. Fix priority
4. Evidence needed before closing
```

## Prompt Template: Sprint Review

```text
Role: advisory sprint review critic.
Context:
- Sprint goal: [goal]
- Done items: [IDs + result]
- Not done/moved: [IDs + reason]
- Product evidence: [screenshots/APK/tests summary]
- Known risks: [risk list]

Question:
Review the increment as a product stakeholder panel input. What should be demonstrated, what product backlog adaptations are justified, and what should not be overclaimed?

Return:
1. Product demo feedback
2. Product risks
3. Backlog additions
4. Explicit exclusions
```

## Prompt Template: Retrospective

```text
Role: advisory retrospective/process reviewer.
Context:
- Sprint: [number]
- What worked: [facts]
- What did not work: [facts]
- Git/GitHub sync status: [summary]
- Verification friction: [summary]
- Process rules: one backlog item at a time, role handoffs, GitHub Project sync, estimates/forecast update.

Question:
Suggest process improvements that are small, testable, and do not crowd out MVP1 product work.

Return:
1. Process issue
2. Proposed improvement
3. Observable acceptance criteria
4. Suggested backlog ID/tag
```

## Decision Log Format

Use this block in sprint docs, PBR docs, review/retro docs, or a task handoff when Antigravity is used.

```md
## Antigravity Advisory Log

- Backlog ID:
- Prompt focus:
- Context sent: non-secret summary only
- Tool status: answered / timeout / CLI failure / OAuth failure / temp cleanup failure

### Verbatim Answer

```text
[paste exact answer or exact failure text]
```

### Decision Mapping

| Suggestion | Decision | Reason | Backlog / doc impact |
|---|---|---|---|
|  | accepted / rejected / deferred / not-applicable |  |  |
```

## When To Use

Use Antigravity for:

- Sprint Planning and PBR scope sanity checks.
- Architecture and data-boundary review.
- UX/UI review after screenshots.
- QA triage after concrete test output.
- Sprint Review advisory panel.
- Retrospective process critique.
- High-risk tradeoffs involving privacy, release, APK, auth, notifications, or AI/evals.

Do not use it for:

- Tiny copy/status edits.
- Direct secret handling.
- Running commands or writing files.
- Replacing tests, screenshots, source-of-truth docs, or GitHub sync.

## Real-Time Communication Research

Пользовательский запрос Sprint 11: улучшить общение Codex с Antigravity в этом чате и оценить real-time режим.

### Sources

- Google Antigravity CLI GitHub: CLI работает как terminal-first агент, использует локальную OAuth-сессию и shared agent engine with Antigravity UI.
- Google Antigravity CLI docs: CLI/TUI поддерживает интерактивный terminal workflow; текущий проектный wrapper использует `agy --print`.
- Model Context Protocol progress specification: MCP поддерживает `notifications/progress` для long-running requests.
- Model Context Protocol transports specification: стандартные transports — `stdio` и Streamable HTTP; HTTP/SSE требует localhost security controls.
- Habr OAuth proxy pattern: OAuth proxy useful, but adds architecture and token-boundary responsibility.

### Options

| Option | Value | Risk / Cost | Dogapp decision |
|---|---|---|---|
| Final-answer-only wrapper | Stable, simple, low moving parts | User waits without progress | Keep as fallback |
| MCP progress notifications | Shows live stages without changing transport | Client may or may not display every progress event | Implement first |
| Chunked final text streaming | More "chat-like" output | Low value if CLI only exposes final marked answer | Defer |
| Persistent Antigravity session | Less repeated startup/context cost | Lifecycle, stale context, zombie process, cross-project leakage | Defer |
| Streamable HTTP/SSE proxy | Real streaming and multiple clients | Local port, auth, DNS rebinding, more maintenance | Defer until proven need |
| Async advisory queue | Stable, non-blocking | Not real-time | Consider later for long reviews |

### Implemented Minimal Step

Current MCP wrapper sends `notifications/progress` when the caller provides a progress token:

1. preparing advisory request;
2. preparing isolated consultation workspace;
3. checking CLI/session and temporary safe settings;
4. launching Antigravity CLI via selected transport;
5. validating response / cleanup.

This does not expose tokens, does not open a local HTTP port, and does not keep a persistent Antigravity process.

### Future Backlog Candidate

If Codex UI exposes progress notifications reliably, the next useful improvement is `PROC-LLM-04`: add a visible Antigravity advisory progress/evidence harness with a local MCP client test that verifies progress events are emitted and logged without secrets.
