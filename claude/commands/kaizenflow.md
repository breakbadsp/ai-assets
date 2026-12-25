---
description: KaizenFlow - the light specify, prove, and review flow. One session specifies, builds, proves, and fixes; one fresh reviewer checks the proof; one script merges. Judgement picks the depth.
argument-hint: <task> | <PR number or URL> [quick|standard|deep]
---

Run KaizenFlow for $ARGUMENTS. A PR number or URL means: review that PR. Anything else is a task: build it, then review it.

Only "Hard limits" are rules. Every other line is a default: change it when you have a reason. Repository rules in the project `AGENTS.md` still apply.

## 1. Specify

Pick the depth by what a mistake costs, not by line count. A depth that the user names is the minimum. In doubt, go one level deeper.

| Depth | Use it when | Proof | Review |
| --- | --- | --- | --- |
| `quick` | A mistake is visible and cheap to undo: docs, comments, renames, mechanical edits. | The checks that `kaizen-checks.sh` selects. | Read your own diff. No agent. |
| `standard` | The default. | A test for each criterion. Drive each changed user feature. | One fresh reviewer. |
| `deep` | A mistake is costly or hidden: concurrency, stored or wire data, auth, secrets, migrations, state machines, parsers, or a design with an unknown. | `standard`, and the cheapest check that covers each invariant in all cases. | One fresh reviewer. Add a second, on a different model, only for a risk that no proof covers. |

A change to a gate, a merge script, a test, a check, or security code is never `quick`.

For `standard` and `deep`, before code:

- Write the spec in the PR body: the behavior, the acceptance criteria with the proof of each one, and at `deep` the invariants with the harm of each one.
- Decide which existing checks to update or remove. Use TLA+ only when the order of events is the risk and the area will change again; always rerun an existing model that covers the changed code. `create-formal-verification-skill` has the technique tables. `npx everystate` checks a model with no Java, but confirm its result with TLC once.

Record assumptions and design trade-offs only when they affect the outcome.

## 2. Build

- Work on a branch, in a worktree when the primary checkout is dirty or in use.
- Choose the order of implementation and tests. Each proof must exercise the changed behavior and detect a failure.
- Choose models and reasoning effort for the task, subject to owner and repository instructions.
- Use one builder for one PR. Give a delegated builder its worktree as the working directory. Let it finish the code and the fast checks; run slow checks (mutation tests, long simulations, model sweeps) once from the coordinator, and pass back only the failures.
- Run `$HOME/ai/scripts/kaizen-checks.sh` before the push. There is no GitHub CI, because it costs money. Commit locally while you build and push once: each push to an open PR needs a fresh review.
- Update affected verification skills and formal models in the same PR. Add a new one when recurring checks justify the cost. It can ship with the change.
- The PR body also has a proof table (criterion or invariant, proof, result), the one fact that makes the change safe, and for a check with exemptions, the exact condition of each one.

## 3. Review

Start `kaizen-reviewer` with the PR number, worktree path, and head SHA. Give no opinion about the change. Use a fresh context and prefer a different model when practical. A project can name another reviewer. A report for another head SHA is void. A gap in the proof is a `major`, even when the code looks right.

## 4. Fix

The context that wrote the code fixes it. If that context compacted, start a fresh fixer with the worktree path, the diff, and the findings. For a PR that you did not build, this session fixes.

- Fix each `blocker` and `major`, or rebut it with evidence. Include a regression test that fails without the fix when practical. Otherwise explain why. Fix the whole round, then check and push once.
- If a second fix for the same problem fails, test the premise that the fixes share.
- Run round 2 only when a fix changes behavior beyond the faulty lines, touches callers, or you rebutted a `blocker`. Give the reviewer the old head SHA, the findings, and the outcomes.

## 5. Merge

1. Read `gh pr view <PR> --comments`. A user-raised issue is a finding.
2. If the review found anything, post one comment with the findings, the outcomes, and any commits that had no review.
3. If the base changed code that this PR depends on, update the branch.
4. Run this in the background from a clean checkout of the head SHA:

       $HOME/ai/scripts/kaizen-merge.sh <PR> <head SHA> --log "<depth>|<reviewers>|<rounds>|<blockers>|<majors>|<lesson>" --cleanup

   It runs the selected checks, posts the result, merges only that SHA, and writes the log row. `--cleanup` removes the worktree and its build directory. `--all` runs every check; use it for a change to shared build or check files. A repository needs a `.kaizen-checks` file.

## Hard limits

- Never weaken a test, property, model, or verification journey to make it pass. A failure is a finding until you prove the check wrong.
- Never merge with an open `blocker`, an open user-raised `critical` issue, or a failed or cancelled check.
- Merge only through `kaizen-merge.sh`. Never use `--admin`, force push, push to the base branch, auto-merge, `/ship`, or `/steward`. Add no paid CI.
- At most two review rounds and one fix pass for failed checks. After round 2, file each open `major` that is a narrow edge case as an issue and merge. Stop and report a crash, data loss, or wrong behavior on the common path.
- Reviewers never edit. No stage starts another `/kaizenflow` run.
- If a result is ambiguous, stop and report.

## Cost

Each call reads the full context again. Work in the target repository's workspace, batch independent commands, keep large files, logs, and screenshots out of the context, do not poll, and use a fresh session for a new series of PRs. `scripts/flow-cost.py --detail` shows the cost.

## Finish

On an exit with no merge, append a row by hand to `${XDG_STATE_HOME:-$HOME/.local/state}/kaizenflow/<owner>-<repo>.tsv`: `date`, `task_or_pr`, `depth`, `reviewers`, `rounds`, `blockers`, `majors`, `outcome`, `lesson` (one step or rule to change next time, or `-`).

The final report gives the PR URL, the depth, the proofs that ran, the findings and outcomes, the merge SHA, the open issues, and anything that had no review.
