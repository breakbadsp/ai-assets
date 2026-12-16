# KaizenFlow

The KaizenFlow operating instructions are in [the command](../claude/commands/kaizenflow.md) and [the reviewer](../claude/agents/kaizen-reviewer.md). This file records the reasons for the workflow and how to verify it.

![Detailed KaizenFlow workflow](kaizenflow.svg)

Regenerate the diagram with `python3 scripts/generate-kaizenflow-diagram.py`. Use `--check` to detect a stale SVG. The operating instructions remain the source of truth.

## Baseline

Source: 51 Claude Code sessions with LoomFlow roles, and 88 retro rows, up to 2026-11-05. Codex runs are not included. Some sessions also hold other chat. Tokens are weighted by the formula in `scripts/flow-cost.py`, which ignores the price of each model.

Median run: 2.10M weighted tokens, 58 active minutes, 55 orchestrator calls.

| Role | Share of tokens | Median active minutes per run |
| --- | --- | --- |
| Orchestrator | 41% | not separated |
| Builders | 36% | 47 (`pr-builder`), 20 (generic builder) |
| Reviewers | 14% | 2.7 and 2.4, in parallel |
| Analyzer | 7% | 11.5 |
| Merge gate | 2% | 6.1 |

## What the data changed

- The orchestrator is the largest cost, and it is not thin: its median peak context is 120K tokens. Of its cost, 66% is cache reads, which is calls times context size. Cache rewrites after long waits are only 8%. So KaizenFlow removes steps and handoffs, and has a context budget.
- Prompt length is a small cost. The LoomFlow command and spec are about 7K tokens of a 120K context. Reviewers read the spec in only 16 of 193 starts, so most of its rules did not act on them.
- Review is cheap and accurate, so it stays. Of 91 findings with a parsed outcome, 83 were fixed. The review is not the place to save.
- The second reviewer rarely adds a result. In 48 paired rounds, 35 were clean, and reviewer B alone found something in 2. Two reviewers remain for `deep` only.
- Round 2 is 35% of review starts and 16% of outcomes. It runs only when a fix has reach.
- Size stopped carrying information: 64 of 88 retro rows were Major, because path rules raise the size. Depth is now a judgement of what a mistake costs.
- The analyzer starts cold and waits on full checks. The analyzer and gate spent over 5 hours in `make check`. The context that wrote the code now fixes the findings, runs only the affected tests, and leaves full proof to the merge gate.
- The gate is mechanical, so it is a script. It runs the checks on this machine at the exact head SHA, records the result on the PR, and merges only that SHA with `--match-head-commit`.
- No GitHub CI. Hosted runners cost money (on 30 November 2026 an account billing limit stopped every run), and the checks already ran here. The gate refuses a dirty checkout, a different HEAD, or a PR head that moves during the checks. When the base has moved past the branch point, it checks a local merge of the base into the head, as `actions/checkout` did for a pull request, and refuses to merge if the base moves again during the checks. So the checked tree is the tree that the merge produces.
- Multi-PR session profile (OMS, 2026-12-03 to 2026-12-10): one coordinator session plus 33 subagents processed 784.4M tokens (125.9M weighted tokens, 4,140 API calls, 21 compactions, peak context 369K). Four drivers caused most of the waste:
  - One reused builder stayed alive across multiple PRs and 12 compactions (386.7M tokens, 49% of the total); single-PR builders that kept running across compactions hit 74M to 88M tokens each; the coordinator reached 365K context and ran 48% of its calls at or above 200K. Now a builder owns one PR, stops after compaction (a fresh fixer takes over if needed), and a coordinator resets across a series of PRs.
  - Driving `oms` from a `fixsim` workspace pushed subagents to shell `cat`, `sed`, and inline `python3` scripts (3,452 `Bash` calls vs 36 `Read` and 16 `Edit`, dumping 11.7M characters of stdout). Sessions now run in the target repository's workspace and use native file tools (`Read`, `Edit`, `Grep`).
  - 97.5% of API calls ran on Opus, including coordination, merges, and small mechanical PRs. Build now matches model weight to task depth.
  - Slow on-demand checks (`cargo-mutants` 216 calls, TLC 115 calls) ran repeatedly inside high-context build loops. Build now defers slow on-demand checks until the code and targeted tests are complete.
- Harness unhobbling (2026-12-10, after the OMS audit and Anthropic's *Unhobbling agent harnesses*): removed verification and paperwork rituals that add cost without catching defects on frontier models. `FiveCsReview` and `no-parts` records apply to `standard` and `deep` (not `quick`), reviewers judge code and unnecessary parts rather than missing PR-body prose, manual break-on-purpose code edits are skipped when a mutation tool already covers the changed lines, and delegation follows context isolation rather than fixed org-chart roles (no subagent just to run `kaizen-merge.sh`).
- Follow-up OMS 5-hour profile (2026-12-10, 4.5 PRs shipped in 97.4M tokens, coordinator down to 5.4M / 0 compactions): one core PR still consumed 46.2M tokens because a shared-CWD builder fell back to `Bash` `cat`/`sed`/`python3` edits (97 + 30 calls) and polled `cargo-mutants` 15 times inside a 300K context. Builders now get their worktree as working directory (or explicit absolute paths for native tools) and slow mutation/sweep checks run once synchronously in the low-context coordinator instead of polling inside a high-context builder.

## Proof over review

Review costs a full read for each round, and finds only what a reader notices. A test, a verification journey, or a formal check costs one run, and catches the same defect on every later change. So KaizenFlow moves effort to the start and the proof:

- Specify first. Before the spec, apply `FiveCsReview` and `no-parts-is-best-parts` (see the command). For a new idea, product, or major component, `brainstorm` comes first: copying a known design is right for most work, but it also copies that design's unchecked assumptions. The reviewer does not check for the brainstorm record, because the 2026-12-10 unhobbling removed reviewer checks for PR-body paperwork. Each acceptance criterion names its proof. At `deep`, each invariant names its formal check.
- A proof plan before code. Each check that the change touches is created, updated, kept, or removed, by its value against its cost. The decision tables live in `create-formal-verification-skill/references/techniques.md`, one source for the command and the skill.
- TLA+ by judgement, not by default. Writing a model is the cost, and each rerun is cheap, so a model pays when the bug can hide in an order of events and the area will change again. Then it guards against regressions on every later change. Other risks get a cheaper check: a property test, a code verifier, or a table test. The PR body records the choice and the reason in one line, so the retro can show when the choice was wrong.
- Tests come before code and must fail without the change (`tdd`).
- Verification skills are code. A PR that changes a covered feature or verified code updates the skill in the same PR. Create one in a separate PR when a repository will get more changes of that kind.
- `deep` uses one reviewer and formal checks, not two reviewers. In the baseline, reviewer B alone found something in only 2 of 48 paired rounds. A second reviewer remains for a risk that no proof covers.
- The reviewer reads the spec and the proof first. A gap in the proof is a `major`.

Per-PR updates keep the skills in step with the changes that KaizenFlow makes. Changes made outside KaizenFlow still cause drift. Run `maintain-verification-skill` and `maintain-formal-verification-skill` after large merges, or on a schedule.

## TODO

Gaps from the review of 2026-11-23. Each one needs a script or a rule before it can replace judgement.

- Link models to code in the checks: map each model to the globs of its covered code in `.kaizen-checks`, so a code change reruns the model.
- Keep the spec in the repository: invariants, models, and property tests next to the code, with the PR body linking to them. Add a check that fails when an invariant has no linked test or model.
- Design for proof: one state type and a pure transition function, idempotent operations, and injected time. Consider `principle-make-operations-idempotent` and `principle-separate-before-serializing-shared-state` from pstack.
- Mutation testing at `deep`: run a mutation tool on the changed lines through `.kaizen-checks`. A surviving mutant is a finding. The OMS project trials `cargo-mutants` on demand on changed lines. Its results decide if it goes into `.kaizen-checks`.
- Measure the formal choice: add `formal` and `escaped` columns to the retro TSV with a header migration, and report them in `scripts/flow-cost.py`.
- At `standard`, name in one line the existing invariants that the change touches.

## Trade-offs

- Audit comments from each role. One comment remains, and only when the review found something.
- A separate analyzer. The author now judges findings on its own code, so a wrong rebuttal is more likely. A rebutted `blocker` therefore triggers round 2.
- A second opinion on most changes. By the baseline, about 2 of 13 rounds with findings would lose those findings.
- A second reviewer at `deep`. A formal check replaces it. The check covers only its stated model and bounds, so a risk outside them still gets a second reviewer.
- More time before the first push. Specs, failing tests, and models cost time that review used to take. The trial must show fewer weighted tokens and no rise in defects after merge.
- `quick` has no independent review. The 5 Small rows in the retro were all clean, but that sample is small.
- KaizenFlow has no workflow for a series of PRs or separate design rounds.

## Structure checks

Deep modules with narrow interfaces make proof cheaper: a type that keeps its fields owns its invariant, so one check at one boundary guards it. KaizenFlow keeps this as a nudge and a reviewer question, not a rule, because the tools are language-specific and new. When a repository adopts a structure linter such as [`deslop-please`](https://github.com/deterministic-machines/deslop-please), start from a baseline allow file and let it only shrink. A new error then fails `.kaizen-checks`.

## Selective checks

`$HOME/ai/scripts/kaizen-checks.sh` is the one place that decides which checks a change needs. The builder, the fixer, and the merge gate all call it, so every result comes from the same selection. It reads `.kaizen-checks` in the repository root. Each check lists the globs that trigger it, and the dependents of its inputs belong in those globs: that is the blast radius.

- Safe by default. A changed file that no rule names runs every check. A rule file entry `@all` (build config, shared headers, the rules file itself) also runs every check. Only `@skip` globs, such as docs, run nothing.
- Quality gate. `--all` runs every check. Use it as a scheduled run or with `kaizen-merge.sh --all`, so a wrong glob cannot hide a defect for long.
- Cost. Glob matching is the only logic, so the script needs no build graph. A glob that is too narrow is the failure mode: review the rules file as code.

Use `--list` to see the selection without running it, and `--base REF` to change the comparison point. The merge gate fetches the PR base and passes it as `--base`.


## Why KaizenFlow does not use `/ship`

[`/ship`](https://code.claude.com/docs/en/ship-command) commits, pushes, opens a GitHub PR, runs `/code-review`, and starts a watch that pushes fixes. It does not merge. KaizenFlow opens the PR with `gh pr create` instead, for these reasons:

- A run cannot start it. `/ship` starts only from a line that you type, not from a command, a skill, or `claude -p`. A watch does not start in `bypassPermissions` mode or in a cloud session.
- Its review runs in the session that wrote the code, so it does not replace `kaizen-reviewer`.
- The watch has no round limit and can push after review. `kaizen-merge.sh` merges only the reviewed SHA, so a later push stops the merge.
- It ignores the PR template, so the spec and the proof plan need a separate body edit. It saves only one `gh pr create` call.

Do not turn on Claude Approvals, auto-merge, or repository-wide PR Steward for KaizenFlow work. Each can approve or merge outside this flow. You can still type `/steward` on a PR that KaizenFlow stopped for manual handling. Treat its commits as unreviewed.

## Verify

The expected gain is a target, not a result: at least 40% fewer weighted tokens per median run, with no rise in defects after merge.

1. Run KaizenFlow on about 10 real changes. Include at least 2 at `deep`, with one formal check.
2. Run `python3 scripts/flow-cost.py --since <trial start>` and compare the median with the baseline above. Add `--detail` to inspect per-session weighted tokens, peak context, compactions, and the heaviest subagent.
3. Read the `lesson` column. Apply one subtraction.

To test `kaizen-checks.sh`, change one file per rule in a scratch clone and run `$HOME/ai/scripts/kaizen-checks.sh --base main --list`. Check a mapped file, a skipped file, a shared file, and an unmapped file.

To test `kaizen-merge.sh` safely, put a stub `gh` on `PATH` that passes reads to the real `gh` and only prints `pr merge`. Run it on PRs with failed, cancelled, and passing checks.
