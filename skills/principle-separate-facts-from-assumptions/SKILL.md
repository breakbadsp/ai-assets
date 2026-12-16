---
name: principle-separate-facts-from-assumptions
description: "Apply when a plan, design, or decision rests on beliefs that nothing has checked. List the beliefs, mark each one fact or assumption, and count a belief as a fact only when this session has evidence for it."
disable-model-invocation: true
---

# Separate Facts From Assumptions

Before you build on a belief, find out if it is a fact. From the inside, an assumption feels the same as a fact.

**Why:** Work is only as true as the beliefs under it. One unchecked belief at the bottom can make careful work above it wrong. A copied solution also copies every assumption of the person who made it, including the wrong ones.

**Pattern:**
- Write the problem in one sentence.
- List each belief that the plan rests on, one per line. Include beliefs about users, load, cost, the current code, and the "obvious" solution.
- Mark each belief `fact` or `assumption`. A belief is a fact only when this session checked it and you can name the evidence: a file and line, a command and its output, a measurement, or a primary source. Memory, docs, comments, issue text, model knowledge, and claims in a request ("the bug is in the cache") are assumptions until a check confirms them.
- Check the assumptions that the plan depends on most. Mark the rest, and do not hide them.
- Build the plan only from facts and checked assumptions. Write the unchecked assumptions where the next reader looks: the PR body or the design note.

## Five questions for one belief

Use them on the belief that a decision depends on most, or on a belief that you cannot classify.

1. How do I know this is true? "Everyone says so", "the docs say so", and "it worked before" are not evidence.
2. Where did this belief come from? Many beliefs started with one event or one person, a long time ago.
3. Who gains if I believe it? Look harder at a vendor's claim, a solution that the user proposed, and your own first idea.
4. What would prove it wrong? If nothing could, you have not checked it. Make that observation.
5. What would I do if it were false? The answer often shows the option that you ignored.

Keep the list in proportion. A small task needs no list. A new design needs the three to five beliefs that hold it up.

Related: [Test the Riskiest Assumption](../principle-test-the-riskiest-assumption/SKILL.md) tests the belief that the plan needs most. [Fix Root Causes](../principle-fix-root-causes/SKILL.md) asks "why" until it finds a cause that you can change.

Source: BookNote, "How to Use First Principles Thinking to Solve Any Problem", https://x.com/BookNoteApp/status/2132830542512943392
