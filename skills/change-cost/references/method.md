# Method

Read this at steps 2, 4, 5, and 8.

## What each number decides

| Number | What it decides |
| --- | --- |
| Source files and areas for each kind of change | A high spread for one kind: walk that kind, and look for a missing owner or a copy that is kept equal by hand. Test and generated files are counted apart, because a wide change can be cheap. |
| Removed source lines that were less than 14 days old | In a young repository the part is high by nature: compare the count with the added lines. Read the pairs that the script lists. They are the first candidates for the sample: was it a sound first step or a wrong assumption? |
| Part of the changes that are fixes | When it grows, read what the reviews and the tests did not see. |
| Blockers and majors, and second rounds | High values with few fixes: faults are found late but before the merge. Move the check before the review. |
| Files in different areas that change together | Look for the link in the code. A pair with no link is a copy, or an agreement that only people know. Two languages come first, because no compiler checks them. |
| Test lines for each source line | When it grows, count the lines that one new field adds to the tests. Repeated setup goes to a helper. Independent checks stay. |

The time of the full check is not in git. Take it from a merge comment or a log, and do not
run the check for it. Drop a number that changed no decision in two runs.
A ranking of large or often changed files, and the time from opening to merge, are not here:
in the first run they pointed at no cause. Numbers do not show that speed or an author caused
a fault, because large changes also get deeper reviews.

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
3. What did it cost: files that were necessary, files that were a copy by hand, rounds, later
   fixes? A wide change is not a fault: a case that the compiler demands is cheap. For a
   copy, count it (`git grep -c`). When a second round had findings, read that fix first.
4. What was known on that day? Judge the decision with that, and not with what came later.
5. What would the same change cost today?

For the removals, look at what stayed behind: options, columns, tests, and documents that nobody uses.

## Walks

Choose changes that this project will really get: a new field that the user edits, a new rule,
a new view, and the removal of one feature. For each one, list from the code:

- each place that must change, and which ones are necessary and which are a copy;
- the files that an agent must read before it can do this safely, with line ranges. Give the
  sum of the ranges, and next to it the lines of the whole files. Keep the list for the next run;
- the fixed limits that the change comes near to: free bits in a mask, a reserved size, a
  number in a format. Try it in your head with an old stored value that is not the default;
- for a removal, what must stay because old data or another version still needs it;
- what tells a person that they missed a place: the compiler, a test, a review, or nothing;
- if the reason for a rule is next to the code, or only in a far document.

If the project stores data or has users of its interface, ask also what makes an upgrade, a
rollback, or a new format hard today.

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
