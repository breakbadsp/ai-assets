---
name: visualize-system
description: Create or update an interactive offline guide that follows a request, message or data flow through a codebase. Use only when the user explicitly asks for an animated architecture walkthrough, a module map with playback or a guide to parallel work.
---

# Visualize a system

Help a reader predict where the next message goes, who owns the state and
where to look in the code. Keep the guide usable without an LLM or a running
service.

## Choose a journey

- For an overview, start with one representative request and its observable
  result. For a named trace, follow that path, including the reply and any
  independent consumers the user cares about.
- For an update, find the existing guide, its source revision and the project
  conventions. Check relevant diffs and recheck the affected handoffs.
  Preserve the layout, terminology and working controls. Update the revision
  only after verifying the paths it describes.
- Check the actual wiring, producer and consumer of each handoff. Distinguish
  threads from modules, a queue from its contents, and a decision from its
  durable record and its display. Show copies, shared references, cache
  lookups, fan-out and backpressure only where the code supports them.
  When a UI matters, follow the data through distribution to the visible row
  or screen. Distinguish initial loading from live updates.
- Use module names by default. Name a function only when it explains an
  important boundary. State what each component does and why it is there.
  Give an example of the data before and after each change.

## Build the guide

Adapt the project's existing guide first. For a new one, copy
[the offline template](assets/guide.html) into the project's docs directory.
Replace the example in the inline `model` block. Keep project names, data,
source references and scenarios in the project copy. No build step is needed.

- Give each part a stable ID, short name, owner, purpose, input, output
  and module notes. Set its grid position with `at: [column, row]` starting
  at zero. Keep the same positions across the project's guides.
- Use a pinned HTTPS source root ending in a slash and repository-relative
  `path:line` references. If no web source exists, leave the root empty
  and supply readable local paths. Label unverified boundaries explicitly.
- A step lists active parts and the directed edges taken on arrival.
  The template derives the permanent map from all steps. Use one step with
  multiple edges for a fork. Distinguish a possible interleaving from a
  required ordering. Check that routes clear the other boxes.
- Each message has a schedule of step IDs. Each entry is one illustrative
  tick. Use leading nulls to stagger starts and repeat a waiting step to
  show a delay. Keep the first schedule usable on its own. Use one to three
  messages. Give simultaneous messages distinct IDs and follow one at a time.
  Adapt the renderer for project-specific scenarios when needed.
- Keep the overview short. Put detail behind component inspection and module
  notes. Label synthetic inputs and timing. Use fictitious data. When inserting
  JSON into HTML, escape literal less-than characters as `\u003c`.

## Verify

Open the file offline. Walk one message end to end and compare its data,
ordering and fan-out with the implementation. Check every source reference
at the stated revision. Try the multi-message path, pause and inspect a
component, switch views, rewind and replay. Confirm that the same message
and step stay selected. Check narrow and wide layouts for clipped labels,
crossing boxes and inaccessible controls. Report which paths are simulated
and any remaining gaps.
