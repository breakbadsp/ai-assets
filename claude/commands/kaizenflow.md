---
description: KaizenFlow - the light specify, prove, and review flow. One session specifies, builds, proves, and fixes; one fresh reviewer checks the proof; one script merges. Judgement picks the depth. Skills are nudges.
argument-hint: <task> | <PR number or URL> [quick|standard|deep]
---

Run KaizenFlow for $ARGUMENTS. A PR number or URL means: review that PR. Anything else is a task: build it, then review it.

Use judgement. Only "Hard limits" are rules. Every other line is a default. Change a default when you can give the reason in one line. The nudges below replace the "read the skills" step in `AGENTS.md` for this run. Repository rules in the project `AGENTS.md` still apply.

## 1. Specify

For `standard` and `deep` tasks and for design decisions, do this before code (skip the written record for `quick` and simple changes):

- For a new idea, a new product, or a major component, apply `brainstorm` first. Its record goes in the PR body.
- Apply `FiveCsReview`. Settle each gap it finds, or ask the user about it. Record the gaps and how each was settled.
- Apply `no-parts-is-best-parts` to each design decision. For each added part, record what fails without it and the smaller option that you considered. Omit a part whose requirement still holds without it.

The PR body records both results at `standard` and `deep`.

Spend effort here and in proof, not in review. A defect that a proof catches costs one test run. A defect that a reviewer must find costs a full read.

Ask the user only what blocks the work, in one message. Write other assumptions in the PR body. State the depth, pacing, and reason in one line: finish quickly at `quick` and `standard`, and spend full verification depth at `deep`.

| Depth | Use it when | Proof | Review |
| --- | --- | --- | --- |
| `quick` | A mistake is visible and cheap to undo: docs, comments, renames, mechanical edits. | The existing checks. | Read your own diff once. Start no agent. |
| `standard` | The default. | A test for each criterion. Drive each changed user feature with the verification skill. | One fresh reviewer. |
| `deep` | A mistake is costly or hidden: concurrency, stored or wire data, auth, secrets, migrations, state machines, parsers, or a design with an unknown. | `standard`, and the cheapest check that covers each invariant in all cases. See "Plan the proof". | One fresh reviewer. Add a second, on a different model from the same list, only for a risk that no proof covers. |

Judge by what a mistake costs, not by line count or path. A depth that the user names is the minimum. In doubt, go one level deeper.

### Simple change

A simple change cannot change the behavior of code that runs. Its blast radius is a document, a comment, or rule text, or a change that `.kaizen-checks` maps to no check or to one fast check. A change to a gate, a merge script, a test, a check, security code, or a sensitive path in a project `AGENTS.md` is never simple.

For a simple change:

- Depth: `quick`, unless the table in this section requires more. Start no agent.
- Basic checks: the checks that `kaizen-checks.sh` selects (none, when it selects none), `git diff --check`, and a parse check of each changed config or frontmatter file. Run no full test suite.
- Expedite: open the PR, run `kaizen-merge.sh` when the basic checks pass, and do not wait for remote CI or a second round. The hard limits still apply.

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
- To check a TLA+ model with no Java, run `npx everystate <Model>.tla` ([everystate](https://github.com/mattzcarey/everystate), a model checker in Rust). It aims at full TLC compatibility but does not have it yet. Before you rely on its result, run the same model and config with TLC once. If the two disagree, stop and report. The `statechart` skill reads TLC output, so use TLC there.
- Weigh each check's value against its cost: the defect it catches and what that defect costs, against write time, check time, flakiness, and the edits it forces later. Remove a check that duplicates a stronger one, tests implementation details, or is flaky with no fix.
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
- Delegate only by context isolation (work that will fill this context, or an independent review), never by fixed org-chart roles. Run small PRs, mechanical edits, and `kaizen-merge.sh` directly in this session.
- Build in this session, in the target repository's workspace. Delegate to one fresh builder only when the work will clearly fill this context. Give it the goal, worktree (with the worktree as its working directory, or explicit absolute paths for native `Read`/`Edit`/`Grep` — never shell `cat`/`sed` or inline scripts), and branch. Ask it to return the PR URL, head SHA, and proof in a few lines. Use one builder for one PR: never reuse a builder for a second PR. Keep the same builder for fixes only while its context has not compacted.
- Match the model to the depth and task. Respect repository or owner model rules for code authors; use Opus 5.6 for code and a lighter model (Sonnet 5.6 or haiku) for coordination and `quick` doc/config edits. Commit clean checkpoints on long runs.
- Verify with `$HOME/ai/scripts/kaizen-checks.sh`. It maps the changed files and their blast radius to the checks in `.kaizen-checks`, and runs only those. Run it before the first push. There is no GitHub CI, because it costs money: every check runs on this machine. `kaizen-merge.sh` runs the same script again on the exact head before it merges. If the repository has no `.kaizen-checks`, run its full check once before the first push.
- Push once, when all code is written. Each push to an open PR needs a fresh review, and the merge gate runs the checks again on the new head. While you build, commit locally and run only targeted unit or property tests, with quiet or truncated output. Keep slow on-demand checks (mutation tests, long simulations, full model sweeps) out of high-context builder sessions: let the builder finish code, tests, and fast checks, then run slow checks once synchronously in the low-context coordinator (never poll them in a loop inside a high-context session) and pass back only failures or missed mutants. For a large change or a rewrite, push for backup only to a branch with no PR. Open the PR with `gh pr create` when the code is complete and `kaizen-checks.sh` passes.
- Do not start `/ship` or `/steward` in a KaizenFlow run. The reasons are in `docs/kaizenflow.md`. If a watch runs on the PR, type `/ship stop` before review and before merge.
- Verification skills are part of the code. Find them in `.claude/skills/` (a `verify-<app>` skill with a feature map, and any skill that runs a model checker or prover).
  - A changed user feature: drive it with the verification skill and keep the evidence. Update its feature file in this PR.
  - A changed verified code path: run the formal check, then update the model, coverage, and sync commit in this PR.
  - No verification skill, and the repository will get more changes like this one: create it with `create-verification-skill` or, at `deep`, `create-formal-verification-skill`, in a separate PR first. Otherwise, write the gap in the PR body.
- Every proof must run the changed code and must be able to fail. Show a formal check fail once on a broken variant; skip manual break-on-purpose code edits when a mutation tool already covers the changed lines.
- PR body, after the spec: the final proof plan, a proof table (criterion or invariant, proof, result), and the fact that makes the change safe.

## 3. Review

Start `kaizen-reviewer` with the PR number, worktree path, and head SHA. Give it no opinion about the change. Do not use Codex. Run the reviewer on Neon at medium effort if available. Otherwise use Opus 5.6, Sonnet 5.6, or haiku, and prefer one that did not write the code. A report for another head SHA is void.

The reviewer checks the spec and the proof first: a missing criterion, an invariant with no proof, or a proof that cannot fail. A gap in the proof is a `major`, even when the code looks right.

## 4. Fix

Fix in the context that wrote the code (this session, or the same builder) while that context has not compacted. If the builder has compacted, start one fresh fixer with the worktree path, PR diff, and findings. For a PR that you did not build, this session fixes.

- Check each `blocker` and `major` in the code. Fix it minimally, or rebut it with evidence. First add a test, journey, or property that fails without the fix. Skip it only when no cheap target exists, and say why. Fix all findings of the round first, then run `$HOME/ai/scripts/kaizen-checks.sh` once and push once.
- A failed check is a `blocker`: read its log and fix the cause. If the log shows that this PR did not cause it, rerun that job once.
- Run round 2 only when a fix changes behavior beyond the faulty lines, touches callers, or you rebutted a `blocker`. Use one reviewer. Pass the old head SHA, the findings, and the outcomes. State the decision in one line.

## 5. Merge

1. Read `gh pr view <PR> --comments`. Treat each user-raised issue as a finding.
2. If the review found anything, post one PR comment with the findings, outcomes, and any commits that had no review.
3. If the base moved and changed code that this PR depends on, update the branch.
4. Run this in the background and wait once. Do not poll.

       $HOME/ai/scripts/kaizen-merge.sh <PR> <head SHA> --log "<depth>|<reviewers>|<rounds>|<blockers>|<majors>|<lesson>" --cleanup

   Run it in a clean checkout of the head SHA, with the tools the checks need. It runs the selected checks on this machine, posts the result on the PR, and merges only that SHA. Do not add GitHub Actions or any other paid CI. `--log` takes the fields of the "Finish" row (the values are checked before the merge) and the script writes the row after the merge. `--cleanup` removes the linked worktree and its `/var/tmp/*-build/<worktree name>` directory after the merge, only when the tree is clean and its branch is the merged head. Add `--all` to run every check, as the quality gate for a change to shared build or check files. The gate needs a `.kaizen-checks` file; add one to a repository that has none.

## Hard limits

- Before you choose or change a system design, read `$HOME/ai/skills/system-design-in-five-pages/SKILL.md`. Use it to find the relevant child skills, then read their original pages before you decide.
- Keep long-term maintainability in view: prefer decisions that keep the codebase easy to read, understand, and scale over its lifetime.
- Never weaken a test, property, model, or verification journey to make it pass. A failure is a finding until you prove the check wrong.
- Never merge with an open `blocker` or `major`, an open user-raised `critical` issue, or a failed or cancelled check.
- Merge only through `kaizen-merge.sh`. Never use `--admin`, force push, or push to the base branch. Never merge with `/ship`, `/steward`, auto-merge, or Claude Approvals.
- At most two review rounds. At most one fix pass for failed checks. If an issue is still open after that, stop and report it for manual handling.
- Reviewers never edit. No stage starts another `/kaizenflow` run.
- If a result is ambiguous, stop and report.

## Context budget

Each call reads the full context again, so the cost of this session is calls times context size.

- Run in the target repository's workspace. Do not drive one repository from another repository's session.
- Use native file tools (`Read` with line ranges, `Edit`, `Grep`) rather than shell `cat`, `sed`, or inline scripts to read and edit files.
- Make fewer calls. Batch independent commands. Do not read a file again.
- Find with `Grep`, then read only the function. Limit shell output with `tail`, `--quiet`, or `--json`.
- Do not keep one session or builder alive across multiple PRs. Start a fresh session across a series of PRs, and do not continue a compacted builder.
- Keep screenshots and browser snapshots out of this context. Let a subagent get UI proof and return short facts.
- Do not repeat a report. Pass it on or act on it.

## Nudges

Ask the question. Read the skill in `$HOME/ai/skills/` only when the question does not settle the matter.

- What is the smallest diff? (`principle-laziness-protocol`)
- Did the test fail before the change, for the intended reason? (`tdd`)
- Could the bug hide in an order of events or an input that no test lists? Can a model or a verifier check all of them? (`create-formal-verification-skill`, `statechart`)
- Does a verification skill or formal check describe the code that I changed? Is it still true? (`maintain-verification-skill`, `maintain-formal-verification-skill`)
- Is this the root cause or a symptom? (`principle-fix-root-causes`)
- Who else reads or calls this? (`blast-radius`)
- Does each module hide more than it shows? Does each type keep its fields, and so own its invariant? Is there a module cycle? A structure linter can check this, such as `deslop-please` for Rust. Use one when it is worth its cost.
- Does the test fail without the change? Does it test behavior? (`principle-test-behavior-not-implementation`)
- Did the proof run the changed code? (`principle-prove-it-works`)
- Do two failed fixes share one premise? (`principle-attack-the-premise`)
- Which unchecked belief does the plan need most? Did a cheap test check it before the build? (`principle-separate-facts-from-assumptions`, `principle-test-the-riskiest-assumption`)
- Does each constraint have a reason that still holds? (`principle-question-inherited-limits`)
- Is this a redesign? (`architect`)
- For C++, read `cpp-checklist` once. Read a topic skill only when the checklist sends you there.

## Finish

On a merge, `kaizen-merge.sh --log` writes the row. On every other exit, also a stop, append one row by hand to `${XDG_STATE_HOME:-$HOME/.local/state}/kaizenflow/<owner>-<repo>.tsv`. A new file starts with the header row. Tab-separated columns: `date`, `task_or_pr`, `depth`, `reviewers`, `rounds`, `blockers`, `majors`, `outcome`, `lesson`. `lesson`: one step or rule to remove or change next time, or `-`.

Final report, at most five lines: PR URL, depth and reason, proofs that ran, rounds, findings and outcomes, and the merge SHA or the open issues. Name any commits that had no review.
