---
name: principle-test-the-riskiest-assumption
description: "Apply before you commit to a plan, a design, or a large build. Find the one assumption that breaks the plan if it is false, and test it in the smallest and cheapest way first."
disable-model-invocation: true
---

# Test the Riskiest Assumption

A plan built with careful reasoning is still wrong if one belief under it is false. Test that belief before you pay for the plan.

**Why:** A small test that fails costs a few minutes. A build that rests on a false belief costs the whole build, and the failure often shows up late. [Prove It Works](../principle-prove-it-works/SKILL.md) checks the result after the build. This skill checks the premise before the build.

**Pattern:**
- Start from the assumptions in [Separate Facts From Assumptions](../principle-separate-facts-from-assumptions/SKILL.md). Pick the one with the largest cost if it is false, weighted by the chance that it is false.
- Design the cheapest test that can fail. Examples: a throwaway measurement, a spike on real data, one call to the real API, a query on production-shaped data, a prototype that one real user tries, or one question to the person who decides.
- Before you run the test, write what result confirms the assumption and what result kills the plan.
- Run the test before the build. If it confirms the assumption, commit to the plan. If it fails, stop, and build a new plan from the new fact.
- Keep spike code out of the change. Keep the result and the command that produced it.

Do not test what is cheap to undo. If a wrong assumption costs less than the test, build and observe.

Source: BookNote, "How to Use First Principles Thinking to Solve Any Problem", https://x.com/BookNoteApp/status/2132830542512943392
