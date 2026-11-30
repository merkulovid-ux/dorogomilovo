---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

## AI Workspace adoption (takes priority over upstream defaults)

- User standing instruction (2026-10-14): always apply the goal/assumption/decision check.
  This is continuing authorization to use the skill, not authorization to expand task scope.
  For a clear or already-approved task, keep the check brief and proceed without asking
  the same question again. Use a full interview only for material unresolved decisions.
- An installation, coding or review request remains that task; do not replace execution
  with an unrelated interview. Ask only when the answer materially changes the work.
- Higher-priority instructions and applicable project rules govern tools and edit scope.
- Ask in the user's language, respectfully. Stop or pause on request; do not force exhaustive questioning.
- Use at most three actionable questions per round. Honor a request for one question at a time.
  Split a larger frontier into manageable rounds without treating missing answers as consent.
- Recommendations are proposals, not facts or decisions. Do not treat silence or an ambiguous answer
  as acceptance. Fact-finding is read-only unless a separate edit is authorized.
- Use available tools; lack of a Skill tool or subagents is not a blocker. Investigate locally when needed.
- Before implementation, summarize decisions, unresolved questions and scope, and ask for confirmation.
- If the user requests a saved interview, use the project's existing knowledge system; do not write
  to Codex internal memories or personal vaults automatically. Preserve evidence and source references.
- Source: mattpocock/skills, commit 49dd158d1076134a641b33efb035946536778336, MIT.

Interview the user until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Format a round like so:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Word each question so "yes" accepts your recommended answer.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent to find it; don't ask the user for anything you could look up yourself. Don't block on it: a running exploration is an unsettled prerequisite, so only the questions downstream of it wait for the sub-agent to report; ask the rest of the frontier now. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.
