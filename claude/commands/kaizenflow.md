---
description: KaizenFlow - the light specify, prove, and review flow. One session specifies, builds, proves, and fixes; one fresh reviewer checks the proof; one script merges. Judgement picks the depth. Skills are nudges.
argument-hint: <task> | <PR number or URL> [quick|standard|deep]
---

Run KaizenFlow for $ARGUMENTS. A PR number or URL means: review that PR. Anything else is a task: build it, then review it.

Use judgement. Only "Hard limits" are rules. Every other line is a default. Change a default when you can give the reason in one line. The nudges below replace the "read the skills" step in `AGENTS.md` for this run. Repository rules in the project `AGENTS.md` still apply.

## 1. Specify

Spend effort here and in proof, not in review. A defect that a proof catches costs one test run. A defect that a reviewer must find costs a full read.

Ask the user only what blocks the work, in one message. Write other assumptions in the PR body. Then state the depth and the reason in one line.

| Depth | Use it when | Proof | Review |
| --- | --- | --- | --- |
| `quick` | A mistake is visible and cheap to undo: docs, comments, renames, mechanical edits. | The existing checks. | Read your own diff once. Start no agent. |
| `standard` | The default. | A test for each criterion. Drive each changed user feature with the verification skill. | One fresh reviewer. |
| `deep` | A mistake is costly or hidden: concurrency, stored or wire data, auth, secrets, migrations, state machines, parsers, or a design with an unknown. | `standard`, and the cheapest check that covers each invariant in all cases. See "Plan the proof". | One fresh reviewer. Add a second, with a different model, only for a risk that no proof covers. |

Judge by what a mistake costs, not by line count or path. A depth that the user names is the minimum. In doubt, go one level deeper.

Before you plan new code, use `principle-subtract-before-you-add` to inspect existing parts and callers. Decide what to remove or reuse.

Before code, write the spec at the top of the PR body:

- Behavior: what changes, in the user's words.
- Acceptance criteria: each one observable, and each one names its proof (test, verification journey, or formal check).
- At `deep`, invariants: what must never happen, each in one sentence with its harm.
- The proof plan. See "Plan the proof".

### Plan the proof

Before code, write the proof plan in the PR body. Use the decision tables in `$HOME/ai/skills/create-formal-verification-skill/references/techniques.md`.

- For each test, property, model, verification journey, or verification skill that the change touches or needs, decide: create, update, keep, or remove. Give a one-line reason.
- Pick the cheapest technique that covers the risk. Use TLA+ only when the order of events is the risk and the area will change again. Always rerun an existing model that covers the changed code.
- Weigh each check's value against its cost: the defect it catches and what that defect costs, against write time, CI time, flakiness, and the edits it forces later. Remove a check that duplicates a stronger one, tests implementation details, or is flaky with no fix.
- During the build, update the plan when the design changes. Remove checks that the change makes redundant.

## 2. Build

- Work on a branch. Use a worktree when the primary checkout is dirty or in use.
- For a bug, reproduce it as a failing test first, then find the cause (`tdd`).
- Write the tests from the acceptance criteria before the code. See each one fail for the intended reason.
- Tests carry the regression guard; a model checks the design once. A good test:
  - tests behavior through the public interface, so a refactor does not break it;
  - has a name that states the rule it guards, such as `never_charges_twice_on_retry`;
  - covers a class of inputs where it can: a property test, or a table over every state and event pair;
  - is deterministic: inject time, randomness, and the network;
  - turns each counterexample from a model into a test, and each invariant into an assertion or property test in the code.
- At `deep`, write "x over y, and why" in the PR body first. If one fact decides the design and a cheap throwaway measurement exists, measure it.
- Build in this session. Delegate to one fresh builder only when the work will clearly fill this context. Give it the goal, worktree, and branch. Ask it to return the PR URL, head SHA, and proof in a few lines. Keep the same builder for fixes.
- Verify with `$HOME/ai/scripts/kaizen-checks.sh`. It maps the changed files and their blast radius to the checks in `.kaizen-checks`, and runs only those. Run it before the first push. CI runs the same script, so CI is the proof after that. If the repository has no `.kaizen-checks`, run its full check once before the first push.
- Push once, when all code is written. Each push to an open PR starts a full CI run, and a run on unfinished code only slows the work. While you build, commit locally and run only the targeted tests. For a large change or a rewrite, push for backup only to a branch with no PR, and only when the repository CI does not run on branch pushes. Open the PR when the code is complete and `kaizen-checks.sh` passes. See "Open the PR".
- Verification skills are part of the code. Find them in `.claude/skills/` (a `verify-<app>` skill with a feature map, and any skill that runs a model checker or prover).
  - A changed user feature: drive it with the verification skill and keep the evidence. Update its feature file in this PR.
  - A changed verified code path: run the formal check, then update the model, coverage, and sync commit in this PR.
  - No verification skill, and the repository will get more changes like this one: create it with `create-verification-skill` or, at `deep`, `create-formal-verification-skill`, in a separate PR first. Otherwise, write the gap in the PR body.
- Every proof must run the changed code and must be able to fail. Show a formal check fail once on a broken variant.
- PR body, after the spec: the final proof plan, a proof table (criterion or invariant, proof, result), and the fact that makes the change safe.

### Open the PR

When this session is the Claude Code CLI (v2.1.330 or later) in a local clone of a github.com repository, and `gh` 2.63 or later is signed in, use `/ship` to push the finished branch and open the pull request. Documentation: https://code.claude.com/docs/en/ship-command

Before `/ship`:

- `kaizen-checks.sh` has passed, and the change is complete.
- Prefer to commit locally first. Run `git status`. Stash or delete any file that must not be in the pull request. `/ship` can commit all uncommitted work, new files included.
- Look inside the files for secrets. `/ship` only screens some names, such as `.env`.
- In a public repository, `/ship` will not commit uncommitted changes. Commit on a branch other than the default branch first. If `/ship` refuses to push (some sessions will not push to a public repository), push and open the PR yourself.

`/ship` does not use the repository's pull request template, and does not open a draft, a fork PR, or a PR on GitHub Enterprise. After it opens the PR, put the spec and the proof plan in the PR body at once.

`/ship` then runs `/code-review` and starts a watch that can push fixes for that review, failing checks, conflicts, and comments. That review is not a substitute for `kaizen-reviewer`: it runs in this session, which wrote the code. Let the watch work on failing checks until CI is green, then type `/ship stop`. Start `kaizen-reviewer` only after the watch has stopped, on the then-current head SHA.

Do not leave a watch running during or after review. A later push would be an unreviewed head, and `kaizen-merge.sh` merges only the reviewed SHA. After review fixes, push once yourself. Do not start `/steward` unless CI then fails; if you do, stop it before merge, and treat any new commits as unreviewed.

Do not use `/ship`, `/steward`, auto-merge, or Claude Approvals to merge. `/ship` does not merge the PR itself, but a watch can still bring a merge about when auto-merge is on, or when you type in auto mode and branch rules let you merge without another person. Leave auto-merge off.

If `/ship` is missing or commits or pushes nothing — a cloud or T3 session, an older Claude Code, `gh` missing or unsigned, a host other than github.com, or a checkout whose push remote is not GitHub — push the branch and open the PR yourself, then continue at Review.

## 3. Review

If a `/ship` or `/steward` watch is running, type `/ship stop` first. Start `kaizen-reviewer` with the PR number, worktree path, and head SHA. Give it no opinion about the change. Prefer a model that did not write the code. A report for another head SHA is void.

The reviewer checks the spec and the proof first: a missing criterion, an invariant with no proof, or a proof that cannot fail. A gap in the proof is a `major`, even when the code looks right.

## 4. Fix

Fix in the context that wrote the code: this session, or the same builder. For a PR that you did not build, this session fixes.

- Check each `blocker` and `major` in the code. Fix it minimally, or rebut it with evidence. First add a test, journey, or property that fails without the fix. Skip it only when no cheap target exists, and say why. Fix all findings of the round first, then run `$HOME/ai/scripts/kaizen-checks.sh` once and push once.
- A failed check is a `blocker`: read its log and fix the cause. If the log shows that this PR did not cause it, rerun that job once.
- Run round 2 only when a fix changes behavior beyond the faulty lines, touches callers, or you rebutted a `blocker`. Use one reviewer. Pass the old head SHA, the findings, and the outcomes. State the decision in one line.

## 5. Merge

1. Stop any `/ship` or `/steward` watch. Confirm the head SHA is the one that was reviewed.
2. Read `gh pr view <PR> --comments`. Treat each user-raised issue as a finding.
3. If the review found anything, post one PR comment with the findings, outcomes, and any commits that had no review.
4. If the base moved and changed code that this PR depends on, update the branch.
5. Run this in the background and wait once. Do not poll.

       $HOME/ai/scripts/kaizen-merge.sh <PR> <head SHA>

   Add `--no-ci` only when no workflow covers the changed files. In that case, `$HOME/ai/scripts/kaizen-checks.sh --all` must pass on the final head first. If the repository has no `.kaizen-checks`, its full check must pass on the final head first.

## Hard limits

- At every stage, ask yourself, "If I own this codebase and must maintain it for its lifetime, will this decision keep the code easy to read, understand, and scale?" Use the answer to guide your decision. Include this question in every delegated task.
- Never weaken a test, property, model, or verification journey to make it pass. A failure is a finding until you prove the check wrong.
- Never merge with an open `blocker` or `major`, an open user-raised `critical` issue, or a failed or cancelled check.
- Merge only through `kaizen-merge.sh`. Never use `--admin`, force push, or push to the base branch. Never merge with `/ship`, `/steward`, auto-merge, or Claude Approvals.
- At most two review rounds. At most one fix pass for failed checks. If an issue is still open after that, stop and report it for manual handling.
- Reviewers never edit. No stage starts another `/kaizenflow` run.
- If a result is ambiguous, stop and report.

## Context budget

Each call reads the full context again, so the cost of this session is calls times context size.

- Make fewer calls. Batch independent commands. Do not read a file again.
- Find with `grep`, then read only the function. Limit output with `tail`, `--quiet`, or `--json`.
- Keep screenshots and browser snapshots out of this context. Let a subagent get UI proof and return short facts.
- Do not repeat a report. Pass it on or act on it.

## Nudges

Ask the question. Read the skill in `$HOME/ai/skills/` only when the question does not settle the matter.

- Does this need to exist? Would the requirement still hold without it? (`no-parts-is-best-parts`)
- What is the smallest diff? (`principle-laziness-protocol`)
- Is the requirement testable? Which gap changes the result? (`FiveCsReview`)
- Did the test fail before the change, for the intended reason? (`tdd`)
- Could the bug hide in an order of events or an input that no test lists? Can a model or a verifier check all of them? (`create-formal-verification-skill`, `statechart`)
- Does a verification skill or formal check describe the code that I changed? Is it still true? (`maintain-verification-skill`, `maintain-formal-verification-skill`)
- Is this the root cause or a symptom? (`principle-fix-root-causes`)
- Who else reads or calls this? (`blast-radius`)
- Does each module hide more than it shows? Does each type keep its fields, and so own its invariant? Is there a module cycle? A structure linter can check this, such as `deslop-please` for Rust. Use one when it is worth its cost.
- Does the test fail without the change? Does it test behavior? (`principle-test-behavior-not-implementation`)
- Did the proof run the changed code? (`principle-prove-it-works`)
- Do two failed fixes share one premise? (`principle-attack-the-premise`)
- Is this a redesign? (`architect`)
- For C++, read `cpp-checklist` once. Read a topic skill only when the checklist sends you there.

## Finish

On every exit, also a stop, append one row to `${XDG_STATE_HOME:-$HOME/.local/state}/kaizenflow/<owner>-<repo>.tsv`. A new file starts with the header row. Tab-separated columns: `date`, `task_or_pr`, `depth`, `reviewers`, `rounds`, `blockers`, `majors`, `outcome`, `lesson`. `lesson`: one step or rule to remove or change next time, or `-`.

Final report, at most five lines: PR URL, depth and reason, proofs that ran, rounds, findings and outcomes, and the merge SHA or the open issues. Name any commits that had no review.
