# Evidence-Driven Delivery Standard

Updated: 2026-09-08

## Purpose

Define a reusable delivery contract for substantial code, UI, data, AI,
parser, dashboard, integration, and process changes. This standard extends
project-local rules; it does not replace them.

Source of the newly adopted practices:

- `C:/Users/U_M16X2/Documents/Vibecoding/AGENTS.md`
- `C:/Users/U_M16X2/Documents/Vibecoding/00_Admin/practices/`
- `C:/Users/U_M16X2/Documents/Vibecoding/00_Admin/templates/`
- `C:/Users/U_M16X2/Documents/Vibecoding/05_Prototype/tests/`
- `C:/Users/U_M16X2/Documents/Vibecoding/07_QA/`

## Precedence

Apply in this order:

1. System instructions.
2. Developer instructions and runtime constraints.
3. User instructions and authorized task scope.
4. Applicable project-local `AGENTS.md` and team rules.
5. This cross-project standard.
6. Role and domain skills.

Use `PRECEDENCE_AND_ROUTING.md` as the canonical hierarchy. Source-of-truth files establish
facts in their domain; historical notes and examples do not independently authorize actions.

Do not copy project-specific runtime, Android, legal, Git remote, or sprint
rules into another project without an explicit scope decision.

## Delivery Contract

### Autonomy Within The Task

Apply the instruction hierarchy above before using these defaults.

- Complete the result authorized by the request. A request to analyze and recommend does not
  authorize editing its sources; a request to fix a specified file authorizes the necessary
  in-scope edit and applicable checks without a separate question about starting.
- Preserve authorization already provided in the conversation. Do not request it again for
  the same action and scope. Reassess when the user changes the scope or applicable constraints.
- Resolve routine implementation choices independently. If missing information materially
  changes correctness, scope, or an external effect, ask a focused question. Continue independent
  authorized work while awaiting the answer; elapsed time is not an answer or permission.
- Before requesting an additional decision, prepare the concrete result that is already
  authorized. A local fix does not by itself authorize publication or a message to another person.
  Check the actual conversation and runtime permissions instead of inventing a blanket approval gate.
- Explain a necessary stop with the specific action, applicable rule, and source. If a skill
  causes the stop, identify its file and relevant instruction. Do not treat a suggestion as a prohibition.
- On an explicit pause, stop initiating work. After the current tool returns, report any pending
  process if known; do not start checks or cleanup merely to finish a planned step. Resume only
  on user instruction, after checking the last confirmed state and any outstanding process.
- Treat corrections during work as updates to the active objective unless the user replaces it.
  Preserve completed valid work; reconsider dependent actions before continuing.
- Run required checks appropriate to the change. After they pass, repeat or broaden them only
  for a new change, failure, or unresolved concern. Do not add tests that only restate a trivial edit.
- Report the result, supporting checks and material limits in the amount of detail requested.
  Never label unexecuted behavioral examples as passed model evaluations.

### 1. Start With Recall And Scope

Before substantial work, state:

- active project and artifact boundary;
- current objective and user decision supported;
- source of truth;
- active agreements and exclusions;
- one lead skill and only necessary supporting skills.

Use the compact skill-lock format:

```text
Lead skill: ...
Supporting skills: ...
Why these skills: ...
Backlog ID: ...
Source of truth: ...
```

`Backlog ID` and `Source of truth` are required for substantial product,
data, parser, dashboard, and integration work. They bind the selected roles
to an approved change and prevent implementation from drifting away from the
methodology, dataset, or decision record that governs the result.

Tiny, isolated fixes may use a lightweight version. Do not turn skill routing
into ceremony that obscures the work.

### 2. Use A Backlog Item As A Delivery Contract

For a non-trivial implementation, identify one primary backlog ID or explain
why a batch audit does not need one. The item should contain:

- user story or decision objective;
- scope in and scope out;
- owner role and selected skills;
- data sources and source-of-truth rule;
- dependencies, assumptions, and risks;
- acceptance criteria;
- Definition of Done;
- validation commands and evidence artifacts.

Prefer one coherent change objective per pass. Split work when unrelated
layers, products, or decisions are mixed.

### 3. Slice Vertically

A product or analytical slice should include the complete path:

```text
input/data -> business rule -> user-visible output -> validation -> evidence
```

Do not mark a behavior change complete when it changes only UI, only fixtures,
only calculations, or only documentation unless that is explicitly the whole
scope.

For data and dashboard slices, also record:

- grain;
- formula/filter/exclusion contract;
- join strategy and confidence;
- expected row counts;
- empty, partial, warning, and error behavior.

### 4. Plan Observable Success

Before editing, identify:

- affected source and generated files;
- data-model and downstream impact;
- likely side effects;
- smallest gate that proves the change;
- broader regression gates required by blast radius;
- rollback or recovery note for risky changes.

Acceptance criteria should map to an automated assertion or an explicit manual
check. Use Example Mapping for non-trivial product, AI, parser, filtering, or
calculation behavior:

```text
Rule | Example | Decision/Question | Owner | Test
```

### 5. Implement Surgically

- Read current implementation before editing.
- Change the source generator rather than only generated output.
- Reuse existing project patterns before adding abstractions or dependencies.
- Keep UI, data, integration, infrastructure, and platform concerns separate.
- Preserve existing copy and behavior unless the task changes them.
- Keep functions focused and names aligned with domain intent.
- Model user-visible states explicitly: `loading`, `empty`, `partial`,
  `warning`, `error`, `ready`, and `success` as applicable.
- Treat errors as user scenarios with visible and testable feedback.
- Split a change that grows beyond roughly 20-25 files or spans several
  independent decisions, unless a generated change explains the size.

### 6. Verify By Change Type

| Change type | Minimum evidence |
|---|---|
| Any code | Build, generation, lint, or equivalent executable check |
| Formula/filter/parser | Methodology assertions, row counts, exclusions, anomalies |
| Join/integration | Cardinality, matched/unmatched counts, confidence, contract check |
| Route/form/lifecycle | Smoke test of the critical path |
| UI/layout/style | Desktop and mobile screenshots plus manual inspection |
| Responsive UI | Multi-viewport checks and no unintended overflow |
| Copy/localization | Terminology, encoding, and mojibake check |
| AI/LLM | Golden cases, structured output, fallback, privacy, evidence/source check |
| Dependency | Need, license, size, runtime/offline impact, fallback |
| Release/runtime | Build/package, launch/health evidence, known limitations |

Start with the smallest sufficient gate, then expand according to blast radius.
Do not claim production readiness from build success alone.

### 7. Make Visual And AI Tests Deterministic

Freeze or control, as applicable:

- input fixture or JSON snapshot;
- date and time;
- random seed;
- local/session state;
- viewport and device profile;
- sort and filter state;
- external network responses;
- AI response fixtures and failure modes.

For visual regression, maintain reviewed baselines and inspect expected,
actual, and diff artifacts. Do not refresh baselines merely to make tests pass.

Network mocks must represent explicit success and error contracts. Returning a
generic `200 {}` for every external request can hide integration failures and
is not an acceptable default.

### 8. Gate AI Behavior

AI output is advisory unless the product contract explicitly says otherwise.
Require:

- structured input and output contracts;
- approved source policy;
- golden cases and quality metrics;
- safe fallback and visible failure state;
- evidence or source traceability;
- separation of computed facts, interpretations, assumptions, and AI advice;
- no silent mutation of source data or production state.

Do not send secrets, credentials, cookies, `.env` contents, private user data,
or unapproved sensitive documents to external models.

### 9. Apply The Failure Rule

If a required gate fails:

- fix it when the issue is small and in scope;
- otherwise record a backlog item, risk, or blocker;
- report skipped checks and why;
- do not silently downgrade or omit the gate;
- do not label the item complete while its acceptance evidence is missing.

### 10. Handoff With Evidence

A substantial handoff should state:

- backlog ID or reason none was required;
- delivered value and behavior;
- files changed;
- checks run and exact outcome;
- evidence paths;
- constraints and assumptions;
- exclusions, residual risks, and blockers;
- next backlog item;
- lead and supporting skills;
- local version-control status without unapproved push or deployment.

## Memory And Provenance

Maintain a compact memory file for long-running work with:

- active artifact and source of truth;
- current methodology/version;
- accepted decisions and exclusions;
- completed work and evidence;
- risks and blockers;
- known commands;
- next step.

After context compression or project switching, reconstruct context from
approved source files and evidence rather than from memory alone.

## Intentionally Not Generalized

The following Vibecoding rules remain project-specific:

- Android/JBR/APK build rules;
- corporate mobile repository constraints;
- local-only GitHub policy;
- fixed sprint cadence and story-point scale;
- banking confirmation and RF legal gates outside relevant domains;
- mobile-only screenshot baselines.
