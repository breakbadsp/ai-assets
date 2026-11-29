---
name: principle-subtract-before-you-add
description: "Before building or changing code, inspect existing parts and callers. Remove what you can, reuse what fits, and extract shared code only when it reduces the total number of parts."
disable-model-invocation: true
---

# Subtract Before You Add

Before you design or write code, inspect the existing implementations and their callers. Look for behavior they already share and parts you can remove.

- Remove obsolete code, redundant checks, and unused references first. Preserve behavior that callers still need.
- Reuse an existing part if it meets the requirement. Keep new behavior local when it has one use.
- Extract a shared part only when current callers need the same behavior and it reduces the total number of parts. Name the callers and the parts you can remove. Compare the totals before and after. Include the new part and any adapters. Move the callers and remove the old parts in the same change.

Use the same rule for prompts. Remove redundant instructions, excess templates, and references that add no information.
