---
name: brainstorm
description: "Apply when you brainstorm a new idea, a new product, or a major component, before design. Reason from first principles: state the real goal, separate facts from assumptions, find the minimum, build options from facts, and test the riskiest assumption."
disable-model-invocation: true
---

# Brainstorm From First Principles

Most work copies a known solution, and that is correct for most work. Copying also copies the assumptions of the person who made the solution. This skill builds the answer from facts instead.

## When to use it

- A new idea, a new product, or a major component.
- The usual answers failed and the work is stuck.
- A decision that is large or hard to undo.
- Everyone does it one way, and nobody can say why.

Do not use it for small, everyday, or reversible decisions. Copy the known solution and move on.

## Steps

1. **Goal.** Write what must be true when the work is done, in one sentence that names no solution. Write "a user finds a past order in under 10 seconds", not "add a search bar". If the request names a solution, ask what it is for.
2. **Beliefs.** Apply [Separate Facts From Assumptions](../principle-separate-facts-from-assumptions/SKILL.md). Run the five questions on the belief that the idea depends on most.
3. **Limits.** Mark each constraint as real or inherited. Apply [Question Inherited Limits](../principle-question-inherited-limits/SKILL.md) to each inherited one.
4. **Parts.** Break the problem into parts. For each part, find its real cost: time, money, latency, code, or operations. Measure where you can. The most expensive part is often not the one that you expected.
5. **Minimum.** Describe the smallest version that meets the goal, starting from nothing. For each part beyond the minimum, state what fails without it, per [No parts is Best parts](../no-parts-is-best-parts/SKILL.md).
6. **Options.** Using only the facts, write three different solutions. At least one must not look like the first idea. Only then compare them with how others solve the problem: the existing code, libraries, and products. Copy an existing solution if it wins, and write why. For a system design, use [System Design in Five Pages](../system-design-in-five-pages/SKILL.md).
7. **Explain.** Explain the chosen option in plain words, in at most five sentences, to a reader with no context. Each place where you stall or need jargon is a gap in understanding. Go back to step 2 for it once. If the gap stays, record it as an open assumption.
8. **Test.** Apply [Test the Riskiest Assumption](../principle-test-the-riskiest-assumption/SKILL.md) to the chosen option. Commit to the design only after the test passes.

Then continue with the normal flow: `FiveCsReview` for the requirement, then design and build.

## Output

Keep the record short. Put it in the PR body or the design note. A belief with no evidence from this session is an assumption, even when the request states it as fact.

```markdown
## Brainstorm
Goal: <one sentence, no solution, with a number where one applies>
Beliefs:
- fact: <belief> (evidence: <file:line, command, link>)
- assumption: <belief> (checked: <how> | unchecked)
Limits: <constraint>: real (<fact>) | inherited (<reason>, still holds? yes/no/unknown)
Parts and costs: <part>: <cost>
Minimum: <smallest version>; beyond it: <part>: <what fails without it>
Options: 1. <...> 2. <...> 3. <...>; compared with: <existing approach>
Chosen: <option>, in plain words: <at most five sentences>
Riskiest assumption: <belief>; test: <command or action>; pass if <...>; result: <...>
```

Source: BookNote, "How to Use First Principles Thinking to Solve Any Problem", https://x.com/BookNoteApp/status/2132830542512943392
