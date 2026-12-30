---
name: change-cost
description: "On explicit request only. Analyse how hard a repository is to change, find the root causes in its history, and compare with the run before. Changes nothing."
disable-model-invocation: true
---

# Change cost

Find out if the code of a repository is getting harder to change, why, and the
smallest thing that prevents it. The reader is the owner, who decides what to do.
Judge the code for a person who was not here and an agent that sees only a few files.

Input: a repository, and optionally a time. Default time: since the last run. With
no last run: the whole history, or the last 8 weeks when that is more than about 150 changes.

## Limits

- Read only. Do not build, run tests, or edit the repository. Open no issue and no pull
  request. The owner decides on each action after the report.
- Keep the result in `${XDG_STATE_HOME:-$HOME/.local/state}/change-cost/<owner>-<repo>/<YYYY-MM-DD>.md`.
  It is private to this machine. Do not put it in the repository unless the owner asks.
- Rules of evidence: give a pull request, a commit, or `file:line` for each claim. Mark
  what you measured, what you read, and what you think. Say when you do not know.
- A change that comes later is not a fault by itself. A sound first version that a new
  need replaced is a good result.

## Order of the work

1. **Last run.** Read the newest report in the folder above. List its actions, lessons,
   and walks. Without one, this run is the baseline. Read `AGENTS.md` and `README.md` of the
   repository for its goal and rules, not its whole design document. Write down the limits
   that the owner gave at the start (users, volume, restart, who upgrades it) and the first
   version that stored data or gave others an interface. Later steps judge with these.
2. **Numbers.** Run
   `$HOME/ai/skills/change-cost/scripts/change-numbers.py <repo> --since <date>`. When there
   is a last run, run it also for that window with `--since` and `--until`. It reads the default branch
   of `origin` as it was last fetched. `--list` gives one row for each change. Numbers point
   at places to read. They are not verdicts.
3. **Who analyses.** The script prints the co-authors. If you are the model that wrote most
   of the code and a model from another provider is available, change the roles: it does
   steps 4 to 7 and writes the draft, and you do step 8 with your own view written before you
   read the draft. Say which model did what.
4. **Sample.** First trace one fault that reached the default branch and one change that was
   cheap. Then choose the rest, 8 to 15 changes in total, and say why: add, change, remove,
   and fix, as far as the window has them, good and bad ones. Take a change together with
   the later one that replaced or repaired it: these pairs show the most. Read them with
   `gh pr view <n> --comments` and `git show`, and answer the questions in
   [the method](references/method.md).
5. **Walks.** On the code of today, walk through 3 or 4 typical next changes without
   building them. Repeat the walks of the last run, so that they can be compared.
6. **Lessons that came back.** Read the last column (lessons) of
   `${XDG_STATE_HOME:-$HOME/.local/state}/kaizenflow/<owner>-<repo>.tsv`, the review findings
   of the sample, and the faults that reached the default branch (rows of kind `fix`, and
   `gh issue list --state all`). Group them by the missing concept, not by the words. For a
   fault that was merged: did a review see it before, and it was merged anyway?
7. **Root causes.** Put each cause in one group: a wrong decision with what was known then,
   a need that came later, a missing rule, or a fault of the process. "The structure makes
   it expensive" is a symptom: name the decision or the need that made the structure. For a
   late need, name the question that would have brought it out at the start, and the work
   that was done two times. Write your draft.
8. **Second view.** Follow "The second model" in the method: its own view first, then an
   attack on your draft. Check each objection against the code. You decide.
9. **Report** in the form below, and save it.

## Advice

- At most five actions for the code, in order of value for the effort. Each one fits in one
  pull request. "Do nothing" is a valid result.
- Each pattern or abstraction names the real changes that it would have made smaller, its
  cost on day one, and when it is the wrong choice. Without a real change, leave it out.
  Prefer to remove a part: `no-parts-is-best-parts`. Test a limit that nobody questions with
  `principle-question-inherited-limits`.
- A lesson that came back a second time becomes a type, a check, or a lint. Use the levels
  in `correct`. One more sentence in a document is not an answer.
- Name at most three lessons for the shared guidance of new projects, and only those that
  are true without the facts of this project. For each one, name the file that would change.

## Report

In short and plain words. Parts 1 to 3 and 7 to 9 together fit on two pages. Put tables and
long evidence below the ten parts, in the same file.

1. The answer in at most ten lines: is a change easier or harder than at the last run, how
   hard is it, and the two or three root causes that matter most.
2. The numbers, next to the numbers of the last window, with one line on what they mean.
3. The last run: each action (done, not done, wrong), and each lesson that came back.
4. The sample: change, verdict, reason.
5. Good patterns to keep, and bad patterns with evidence, cause, and cost.
6. The walks: places to change, files and lines to read first, what tells you that you missed one.
7. Root causes, with their group and the smallest thing that would have prevented each one.
8. Actions, the lessons for new projects, and what to leave alone.
9. Where the two models did not agree, and what both found independently.
10. For the next run: the window, the commit, the walks, and which steps gave nothing.

Give the owner parts 1 and 8 in the reply, and the path of the file.
