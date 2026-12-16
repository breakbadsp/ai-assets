---
name: principle-question-inherited-limits
description: "Apply when a constraint, rule, or convention has no recorded reason ('that is how it is done'). Find who set it and why. Keep it when the reason still holds, remove it when the reason is gone, and ask the owner when nobody knows."
disable-model-invocation: true
---

# Question Inherited Limits

Some limits come from facts. Others come from a decision whose reason is gone. Copying the current way keeps both kinds.

**Why:** An inherited limit costs work on every change, and nobody sees the cost, because everyone follows it. A family cut both ends off every ham for three generations, because the grandmother's pan was too small. The pan was gone. The rule stayed.

**Pattern:**
- For each constraint that the work must obey, write its source. A real limit comes from a fact: a measured hardware or API limit, a contract, a law, a protocol. An inherited limit comes from a decision: a person, a commit, an old incident, a copied example.
- For an inherited limit, find the reason. Read `git log` and `git blame`, the PR or issue that added it, the docs, and the tests that guard it.
- If the reason still holds, keep the limit. Record the reason where the next reader looks.
- If the reason is gone, remove the limit in a change that keeps the behavior that callers still need. See [Subtract Before You Add](../principle-subtract-before-you-add/SKILL.md). Write in the PR body which reason is gone and the evidence for it.
- If nobody can find the reason, do not remove the limit silently and do not obey it silently. Ask the owner "why do we do it this way?" Give the evidence and a recommended answer.
- Expect the question to feel naive. Ask it anyway. Often nobody knows the answer.

**Examples of inherited limits in code:** a retry count tuned for a test server that no longer exists; a size cap from an old client; a "never touch this module" rule from a bug that was fixed long ago; a lock kept after the data stopped being shared.

Source: BookNote, "How to Use First Principles Thinking to Solve Any Problem", https://x.com/BookNoteApp/status/2132830542512943392
