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
  Preserve terminology, working controls and spatial landmarks where practical.
  Update the revision only after verifying the paths it describes.
- Check the actual wiring, producer and consumer of each handoff. Distinguish
  threads from modules, a queue from its contents, and a decision from its
  durable record and its display. Show copies, shared references, cache
  lookups, fan-out and backpressure only where the code supports them.
  When a UI matters, follow the data through distribution to the visible row
  or screen. Distinguish initial loading from live updates.
- Use module names by default. Name a function only when it explains an
  important boundary. State what each component does and why it is there.
  Give an example of the data before and after each change.

## Design every component

Before drawing, consider each component separately. What could the reader
predict by seeing inside it? Choose its silhouette, size, picture and motion
to answer that question. Make a queue long enough to see order, a pool wide
enough to see borrowing and a decision small enough to read its exits.
Draw the actual row, bytes, slots or controls where useful. A static symbol
can be enough for a boundary that does no work.

- Animate the operation inside the component. Show the head leaving a FIFO,
  bytes shrinking, a permit returning or a row becoming visible. Reserve
  motion along edges for handoffs. Avoid generic pulses and spinning icons.
- Follow one identifiable item. Keep waiting items, shared state and completed
  effects visible for their real lifetimes, even when attention moves on.
  Show what changed, what stayed put and what can happen next. Distinguish
  illustrative counts and sizes from measured values and configured limits.
- Make a paused frame explain itself with short labels and visible state.
  Use the space saved by the pictures for meaningful comparisons. Keep
  secondary detail in inspection and cut decoration that competes with data.

## Build the guide

Adapt the project's existing guide first. For a new one, copy
[the offline template](assets/guide.html) into the project's docs directory.
Replace the example in the inline `model` block and the `picture` function.
Keep project names, data, source references and scenarios in the project
copy. No build step is needed.

- Give each part a stable ID, short name, owner, purpose, input, output
  and module notes. Set its grid position with `at: [column, row]` starting
  at zero. Set `size: [width, height]` to enclose the drawing and labels.
  Keep related views spatially consistent. Adapt spacing and routes as needed.
- Draw with inline SVG or local assets embedded in the file. Derive the
  picture and state caption from the schedule through the selected tick.
  In the template, `history` lists arrivals, `now` selects this tick’s arrivals
  and `entered(id)` gates motion. Return `{art, status}` for every part.
  Play transitions only on forward steps. Scrubbing, replay, inspection,
  view changes and reduced motion must give the same settled picture.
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
and step stay selected. Inspect each drawing before, during and after its
operation, including after jumping backward. Check that waits stay still,
state clears at the right boundary and reduced motion preserves the meaning.
Check narrow and wide layouts for clipped labels, crossing boxes and
inaccessible controls. Report which paths are simulated and any remaining gaps.
