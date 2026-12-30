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
   and walks. Read the goal and the rules of the repository, not its whole design document.
2. **Numbers.** Run `scripts/change-numbers.py <repo> --since <date>`, and again with
   `--since` and `--until` for the window of the last run. `--list` gives one row for each
   change. Check the classes of the files on two or three rows, and correct them with
   `--test` and `--generated`. Numbers point at places to read. They are not verdicts.
3. **Who analyses.** The script prints the co-authors. When another model than the main
   author is available, it does the analysis. Say which model did what.
4. **Sample.** Choose 8 to 15 changes and say why: at least one each of add, change,
   remove, and fix (two when there are enough), from the start and the end of the window,
   good and bad ones. Read and answer the questions in [the method](references/method.md).
5. **Walks.** On the code of today, walk through 3 or 4 typical next changes without
   building them. Repeat the walks of the last run, so that they can be compared.
6. **Lessons that came back.** Read the lesson column of
   `~/.local/state/kaizenflow/<owner>-<repo>.tsv`, the review findings, and the fixes that
   were found after a merge. Group them by the missing concept, not by the words.
7. **Root causes.** Put each cause in one group: a wrong decision with what was known then,
   a need that came later, a missing rule, or a fault of the process. Write your draft.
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

In short and plain words, at most two pages. Put the long evidence below it in the same file.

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
