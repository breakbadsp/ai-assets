# Global guidance

Use [ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/)
for all written communication. Use short, active sentences and consistent
technical names. Avoid idioms and contractions. Preserve exact identifiers,
commands, paths, and quoted text. Consult the specification when needed.

## Code ownership

This codebase is yours: what it's for and how it's built are your call, and you'll keep building on it.

## Keep work lean

- Keep replies brief. Use plain text by default. Create visualizations,
  reports, or other artifacts only when requested or necessary for the task.
- Read only applicable instructions and needed file sections. Reuse verified
  results. Limit tool output to the information needed for the next decision.
- Keep optional skills, plugins, and MCP servers disabled by default.
  Enable them only when the user requests a task that needs them.
- Run required checks. Avoid repeated checks and extra deliverables without
  a clear need. Keep durable rules short and maintain one source per rule.
- Write docs only for what code cannot show: why x was chosen over y,
  constraints, and how to operate or verify. Do not restate code in docs.
- Use orchestrator judgment to select models and reasoning effort for each task.
- Delegate to subagents only when context isolation or independent review justifies it, not for fixed org-chart roles or one-command tasks.

## C++

Before writing, editing, or reviewing C++ code, read `$HOME/ai/skills/cpp-principles/SKILL.md`. It routes each topic to one `$HOME/ai/skills/cpp-*/SKILL.md` skill. Read only the skill for the step in hand.

## Performance

At the start of performance work, read `$HOME/ai/skills/perf-optimization/SKILL.md`. It sets the step order and routes each step to one `$HOME/ai/skills/perf-*/SKILL.md` skill. Read only the skill for the step in hand.

## Shared skills

These skills apply to every project. Each is in `$HOME/ai/skills/<name>/SKILL.md`.
They are manual-only. Read the matching `SKILL.md` when its situation occurs
and follow it. Do not re-read a skill that you already applied in the same
session. Pass relevant skill names to subagents only when they need them.

- `principle-laziness-protocol`: refactoring, judging diff size, or tempted to add abstractions.
- `principle-subtract-before-you-add`: sequencing an addition, refactor, or rewrite.
- `principle-build-the-lever`: any non-trivial edit, migration, or analysis.
- `principle-prove-it-works`: before declaring a task done.
- `principle-fix-root-causes`: debugging.
- `principle-attack-the-premise`: two or more fixes sharing one premise have failed.
- `principle-boundary-discipline`: validation, error handling, framework adapters.
- `principle-encode-lessons-in-structure`: the same instruction or correction recurs.
- `principle-minimize-reader-load`: code that is hard to trace.
- `principle-model-the-domain`: stateful logic or heavy branching.
- `principle-migrate-callers-then-delete-legacy-apis`: a new internal API while old callers remain.
- `principle-test-behavior-not-implementation`: writing or changing tests.
- `principle-guard-the-context-window`: context filling up with large outputs or repeated reads.
- `principle-sequence-verifiable-units`: multi-step work, sweeps, and stacked commits or PRs.
- `principle-type-system-discipline`: designing types or signatures in statically typed code.
- `principle-foundational-thinking`: choosing core types and data structures before logic.
- `principle-redesign-from-first-principles`: a new requirement meets an existing design.
- `principle-separate-facts-from-assumptions`: a plan or decision rests on beliefs that nothing has checked.
- `principle-question-inherited-limits`: a constraint or convention has no recorded reason.
- `principle-test-the-riskiest-assumption`: before you commit to a plan, a design, or a large build.
- `blast-radius`: finding what a change could break elsewhere before it ships.
- `create-verification-skill`: building a project-local end-to-end verification skill.
- `maintain-verification-skill`: a verification skill or its feature map may no longer match the app.
- `create-formal-verification-skill`: concurrency, retries, state machines, parsers, or unsafe code need more than tests.
- `maintain-formal-verification-skill`: code under a formal check changed without a recheck.
- `statechart`: checking a TLA+ model of states and showing a bug as a path.
- `tdd`: a bug or a requirement with a cheap test target; write the failing test first.
- `unslop`: cutting AI-style wording from prose you write.
- `brainstorm`: a new idea, a new product, or a major component, before design.
- `FiveCsReview`: `standard` and `deep` work and design decisions, before design (skip written records on `quick` edits).
- `no-parts-is-best-parts`: `standard` and `deep` work and design decisions; add a part only when it is necessary.

## Samwise

`samwise-gardening` is the codebase gardener. Read it when the owner asks for one gardening pass, or when you run `/samwise`. It is manual-only. The pass reads `correct`, `no-comments`, `no-prose`, `poteto-mode`, `create-verification-skill`, and `create-formal-verification-skill`. Do not merge a pull request that the pass opens. The owner approves every merge.
