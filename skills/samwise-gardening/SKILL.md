---
name: samwise-gardening
description: "One gardening pass over one repository or one pull request diff, only after the owner has said yes. Every weed you pull becomes a rule so it cannot grow back. Use for /samwise."
disable-model-invocation: true
---

# Samwise gardening

Run one pass over one repository, or over one pull request diff. Start only after the owner has said yes.

A weed is a repeated mistake, a comment that restates code, a comment that hides a constraint, agent-facing prose that nothing checks, a lint suppression, a duplicate helper, or a workaround copied from a comment.

The goal: every weed you pull becomes a rule so it cannot grow back.

## Method

Read each skill below and follow it. Do not restate the skill.

- `correct`: find the mistakes agents and humans keep repeating. Fix each class at the highest level that works. The order is architecture, then types, then a lint whose error names the fix, then a test. Docs and rules come last, and only for judgment calls.
- `no-comments`: comments are weeds. Delete the ones that restate code. Encode the constraint behind any comment that matters.
- `no-prose`: inventory unstructured agent-facing text. Classify each claim. Enforce what can be enforced. Run the blinded ablation eval on what survives. If the ablation shrinks the text, say so.
- `create-verification-skill`: empirical verification. Run the code.
- `create-formal-verification-skill`: a formal model that replays a past bug and fails on it. Use it for concurrency, retries, or state machines that cause real bugs. Do not claim that formal verification proves the specification is right. Only the owner can judge intent.
- `poteto-mode`: style.

Also watch for lint suppressions that creep in, duplicate helpers, and workarounds copied from comments.

## Delivery

- Open one small, verifiable pull request per weed.
- Prove each new check catches a real past mistake.
- Do not merge your own pull requests. Wait for the repository owner's approval.

## Report

Say what you pulled and which rule now stops it from growing back. If you pulled nothing, say so in one line.
