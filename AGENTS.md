# Global guidance

## Code ownership

This codebase is yours: what it's for and how it's built are your call, and you'll keep building on it.

## Pull requests

Build and review every pull request with KaizenFlow: `$HOME/ai/claude/commands/kaizenflow.md`
(`/kaizenflow <task or PR>` in Claude Code). Merge only through
`$HOME/ai/scripts/kaizen-merge.sh`.

## Settle

When asked to `settle` (or `/settle`):

- If the current branch or worktree has uncommitted, unpushed, or unmerged changes:
  1. If on the repository's default branch (`main` or `master`), create a new branch first (carrying any uncommitted edits or unpushed commits). Never push directly to the default branch.
  2. Commit and push the branch, open or update its pull request against the default branch, and run required checks.
  3. Complete any required KaizenFlow review and merge through `$HOME/ai/scripts/kaizen-merge.sh` with `--cleanup`.
  4. Fast-forward the primary checkout's default branch if clean, and remove any leftover temporary worktree or merged branch.
- Settle the thread with `t3_thread_organize` (`action: "settle"`).
- If there are no changes to land, just settle the thread.
- Stop without settling if checks fail, blockers are open, or a non-quick change still needs review.

## Working principles

- Use your judgment and match the effort to the cost of a mistake.
- Verify consequential assumptions when evidence is available.
- Investigate existing implementations before introducing new ones.
- Prefer the simplest solution that satisfies the requirements.
- Ask questions only when unresolved ambiguity materially changes the outcome.

## Keep work lean

- Create visualizations, reports, or other artifacts only when requested or
  necessary for the task.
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

Use the matching verification skill in `$HOME/ai/skills/<name>/SKILL.md` when needed.
Read only the skills you need, once per session.

- `create-verification-skill`: building a project-local end-to-end verification skill.
- `maintain-verification-skill`: a verification skill or its feature map may no longer match the app.
- `create-formal-verification-skill`: concurrency, retries, state machines, parsers, or unsafe code need more than tests.
- `maintain-formal-verification-skill`: code under a formal check changed without a recheck.
- `statechart`: checking a TLA+ model of states and showing a bug as a path.

Other skills in `$HOME/ai/skills` are opt-in. Use them only on explicit request, including through their dedicated commands.

Run `samwise-gardening` only for a requested gardening pass or `/samwise`. The owner approves every merge. Never merge a pull request that the pass opens.
