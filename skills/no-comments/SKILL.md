---
name: no-comments
description: "Audit comments in scope, delete narration and workarounds, fix accepted refactor findings, and offer encodings for claimed constraints. Use for /no-comments."
disable-model-invocation: true
license: MIT
metadata:
  upstream: https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/no-comments/SKILL.md
  adaptation: Removed unavailable /why skill link and added standalone comment-audit rules when no comment-sicko subagent is installed.
---

# No comments

Run a strict comment audit. Act on accepted findings.

Defer to the audit's fresh perspective.

## Scope

Use the caller's files or diff. Otherwise use the current diff against the base branch, default `main`, including the working tree.

## Audit rules

Only these exceptions survive:

- Legal or license headers.
- Non-obvious behavior forced by an external dependency, platform, vendor, or protocol that we cannot reshape. Surprises in our own code are deleted and marked `MUST KILL` on the exact symbol for rename, extract, type, or rearchitecture that makes the behavior obvious without prose.
- `// prettier-ignore`. Lint suppressions survive only when their rule is faulty, pedantic, or style-only. Correctness or safety suppressions (`eslint-disable`, `@ts-ignore`, `@ts-expect-error`, and similar) are deleted and the guilty symbol is marked `MUST KILL`.
- Doc comments that define a public API contract.
- Issue or RFC links that explain a constraint code cannot express.

Delete narration, banners, commented-out code, and workaround justifications without a proven keep-list exception. Never polish a dead comment into a shorter alibi.

## Steps

1. Run an isolated comment audit over the scope. If a `comment-sicko` subagent is available, spawn it with the scope and follow the Subagents section of the **poteto-mode** skill without restating its rules. Otherwise run a separate read-only audit pass using the Audit rules above: touch only comments, never edit application code, and report touched files, deletion count, `MUST KILL` flags (one line each), and skips.
2. Inspect the audit report and diff. Reject application-code edits, scope escapes, exception-protected deletions, misstated `MUST KILL` reasons, and flags that treat kept intentional code as guilty. Reshape flags on our-code surprises stay actionable. Do not restore those comments. A keep survives only with proof it is about something we cannot change. Audit missed scoped lint and TypeScript suppressions. Correctness or safety suppressions stay actionable `MUST KILL`s. Restore deletions only with exact exceptions and scoped proof. Before accepting thin `IMPORTANT` or `do not remove` kills or keeps, trace their symbol and check git history for it. If a kill is ambiguous, do not restore. If a keep is refuted or still ambiguous, delete it. Revert and rerun one rejected report with the failure named. Reject a second, report it open, and fail `/no-comments`.
3. Fix trivial accepted flags directly by deleting a dead path, dropping a parameter, or using the real API. If any fix needs a shape, run `/architect` once for the accepted set and surrounding code. Stop at the sketch. Architect shapes. Step 4 implements.
4. Implement the smallest root-cause fix in scope. Remove every named workaround. If the root cause is out of scope, land the smallest in-scope fix and report the rest open. The **principle-fix-root-causes** and **principle-redesign-from-first-principles** skills guide intent only. Neither authorizes widening the fence nor fixing instances outside it. Never bolt on symptom guards.
5. Constraint comments say `do not remove`, `do not change wording`, or `talk to X before changing`. Leave keeps about things we cannot change. Offer the cheapest in-scope type, runtime, test, or CI lint. Wait for interactive approval. Unattended and eval require caller pre-approval. If approved, encode then delete. Otherwise delete, report the constraint open, and sketch out-of-scope work.
6. Report the deletion count, restored comments, reruns, architect sketch, fixes, encoding offers, encodings, unenforced constraints, and other open work.
