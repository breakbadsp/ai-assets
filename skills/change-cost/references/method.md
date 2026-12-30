# Method

Read this at steps 2, 4, 5, and 8.

## What each number decides

| Number | What it decides |
| --- | --- |
| Source files and areas for each kind of change | A high spread for one kind: walk that kind, and look for a missing owner or a copy that is kept equal by hand. Test and generated files are counted apart, because a wide change can be cheap. |
| Source lines replaced within 14 days | Read the pairs that the script lists. They are the first candidates for the sample: was it a sound first step or a wrong assumption? |
| Part of the changes that are fixes | When it grows, read what the reviews and the tests did not see. |
| Blockers and majors, and second rounds | High values with few fixes: faults are found late but before the merge. Move the check before the review. |
| Files in different areas that change together | Look for the link in the code. A pair with no link is a copy, or one job in two places. |
| Test lines for each source line, and long files that change often | Decides if the tests or a file must be split or cut. An agent does not read a file of more than 800 lines as a whole. |

The time of the full check is not in git. Take it from a merge comment or a log, and do not
run the check for it. Drop a number that changed no decision in two runs.

A small window has few changes: under about ten of one kind, name the changes and not the
percentages. The script sees a change as one merge, so rework inside one pull request is in
its commits and its review only. Moved code counts as replaced. A kind comes from the prefix
of the title or the branch, and the class of a file from its path. Look at two or three rows
of `--list`, correct a wrong kind by hand, and add `--test` or `--generated` for a wrong class.
Write the options that you used in part 10, so that the next run uses the same.

## Questions for each change of the sample

Read the body, the review comments, and the diff of the changed interfaces. Do not read all
of a large diff.

1. What was the problem, and who had it?
2. Was the design made again from the need, or was code put on top? A sign of the second:
   a new flag, a second copy of a state, a special case in a caller, a rule in two places.
3. What did it cost: files that were necessary, files that were a copy by hand, rounds, later fixes?
4. What was known on that day? Judge the decision with that, and not with what came later.
5. What would the same change cost today?

For the removals, look at what stayed behind: options, columns, tests, and documents that nobody uses.

## Walks

Choose changes that this project will really get: a new field that the user edits, a new rule,
a new view, and the removal of one feature. For each one, list from the code:

- each place that must change, and which ones are necessary and which are a copy;
- the files, and about how many lines, that an agent must read before it can do this safely;
- what tells a person that they missed a place: the compiler, a test, a review, or nothing;
- if the reason for a rule is next to the code, or only in a far document.

## The second model

Use a model from another provider when one is available. Otherwise use a fresh context, and
say so. A request for this skill is a request for this one agent. It gets the same limits
and starts no agents.

1. **Own view.** Give it the repository path, the window, the numbers, and the questions
   of the owner. Do not give it your draft or your leads. Ask for its root causes, with
   evidence, and the patterns that would have helped.
2. **Attack.** Give it your draft. Which claim has weak evidence? Which cause is only a symptom?
   Which advice is too much for the size of this project? What is missing?

Two rounds are enough. A finding that both reached independently is the strongest one.
