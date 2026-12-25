---
name: samwise-gardening
description: "Run one scoped maintenance pass when the owner requests it or invokes /samwise. Never merge."
disable-model-invocation: true
---

# Samwise gardening

Run one pass over the requested repository or pull request diff. Stay within that scope.

- Look for recurring defects, duplicated logic, obsolete workarounds and misleading guidance. Confirm the impact before changing anything.
- Preserve comments that explain constraints, safety, or trade-offs. Leave unrelated cleanup alone.
- Add a guard only when recurrence and impact justify it. Show that a new check catches the original mistake.
- Verify each change with the relevant project checks. Use an existing verification skill or model when it covers the change.

Keep pull requests small and focused. In a read-only review, report findings only. Never merge. The owner approves every merge.

Report the changes and how you verified them. If nothing needs fixing, say so in one line.
