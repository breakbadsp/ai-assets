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

- Check the requirement with `FiveCsReview` and each design decision with `no-parts-is-best-parts`. For a new product or a major component, use `brainstorm` first. Record only the gaps, choices, and rejected options that changed a decision.
- Write the spec in the PR body: the behavior, the acceptance criteria with the proof of each one, and at `deep` the invariants with the harm of each one.
- Decide which existing checks to update or remove. Use TLA+ only when the order of events is the risk and the area will change again; always rerun an existing model that covers the changed code. `create-formal-verification-skill` has the technique tables. `npx everystate` checks a model with no Java, but confirm its result with TLC once.

Ask the user only what blocks the work, in one message. Spend effort here and in proof, not in review.

## 2. Build

- Work on a branch, in a worktree when the primary checkout is dirty or in use.
- Write tests from the criteria before the code, and see each one fail for the intended reason. Every proof must run the changed code and be able to fail.
- Opus 5.6 writes code. Sonnet 5.6 or haiku can coordinate and do `quick` edits. Repository or owner model rules win.
- Use one builder for one PR. Give a delegated builder its worktree as the working directory. Let it finish the code and the fast checks; run slow checks (mutation tests, long simulations, model sweeps) once from the coordinator, and pass back only the failures.
- Run `$HOME/ai/scripts/kaizen-checks.sh` before the push. There is no GitHub CI, because it costs money. Commit locally while you build and push once: each push to an open PR needs a fresh review.
- Update a verification skill (`.claude/skills/`) or a formal model in the same PR as the code that it covers. If there is none and more changes like this one will come, create it first in a separate PR.
- The PR body also has a proof table (criterion or invariant, proof, result), the one fact that makes the change safe, and for a check with exemptions, the exact condition of each one.

## 3. Review

Start `kaizen-reviewer` with the PR number, worktree path, and head SHA, and no opinion about the change. Use Neon at medium effort if it is available, else Opus 5.6, Sonnet 5.6, or haiku; prefer a model that did not write the code. Do not use Codex. A project can name another reviewer. A report for another head SHA is void. A gap in the proof is a `major`, even when the code looks right.

## 4. Fix

The context that wrote the code fixes it. If that context compacted, start a fresh fixer with the worktree path, the diff, and the findings. For a PR that you did not build, this session fixes.

- Fix each `blocker` and `major`, or rebut it with evidence. First add a test that fails without the fix; if there is no cheap one, say why. Fix the whole round, then check and push once.
- If a second fix for the same problem fails, test the premise that the fixes share. A problem that survives a fix can use `xhigh` effort.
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
