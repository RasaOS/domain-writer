---
name: negative-space-update
description: Update `ledgers/negative-space.md` after a scene drafts — recording what off-page characters were doing during the scene's time block. Use when the user says "update negative space", "where was X during this scene?", "what's everyone else doing now?", or routinely after every `/draft-scene` for mystery / serialized / ensemble work. Prevents the most common off-page continuity failure: a character reappearing somewhere they couldn't have been.
---

# /negative-space-update — Roll the off-page log forward

`ledgers/negative-space.md` tracks: per character (or pair, or
group) × per scene or time block, what they were doing off-page.
Visible only to the writer; never published. The asset of the
ledger is that it lets the writer plant hints, ensure consistency,
and let readers piece together off-page action retroactively.

## When to invoke

- After every `/draft-scene` (before moving on)
- After a revision that changes a scene's time block
- "Where was X during this scene?"
- "Update negative space"
- Audit: "any off-page characters unaccounted for in episode N?"

## Process

### Step 1 — Identify the scope

Either:
- A scene just drafted (most common — read it)
- An audit pass for a unit (chapter / episode / act)

### Step 2 — Load context

- The scene file (to know the time block, location, and who's
  present)
- `ledgers/negative-space.md` — current off-page log
- `ledgers/timeline.md` — the in-story timeline (to align time
  blocks)
- `characters/` — to know who exists and might be off-page
- `plot/spine.md` + `plot/beats.md` — to know what off-page action
  is plot-relevant

### Step 3 — Identify off-page characters

Anyone meaningful to the story who was NOT in the scene's
location during the scene's time block. "Meaningful" = either:
- Named in `characters/`
- Has a current ongoing arc
- Plot-relevant during this time block (about to enter, just
  exited, conspiring elsewhere)

Generic background population doesn't need tracking.

### Step 4 — Decide what each off-page character was doing

For each off-page character:
- **Where they were** (location, often another character's
  location or a known place in `setting/locations/`)
- **What they were doing** (activity)
- **Who they were with** (if anyone)
- **What it sets up or hides** (any reveal this contributes to
  later, any hint planted, any contradiction averted)

Sources to consult:
- The plot — does the spine say this character was conspiring
  during this episode? Then their off-page activity is
  conspiracy-related.
- Prior negative-space entries — continuity with what they were
  doing in the last block.
- The character's wants / fears (from `characters/<name>.md`) —
  what they'd plausibly be doing in their downtime.

### Step 5 — Update the ledger

Append entries. Conventional shape (per scene / time block):

```
### <Scene reference / time block>

| Character | Location | Activity | With | Hint / payoff link |
|-----------|----------|----------|------|---------------------|
| Lamar     | Sophie's fortress | Confronting Sophie | Sophie | Foreshadow chain: Eps 4-6 |
| Hark      | Workshop  | Repairing the stone reading | Alone | Quiet; payoff Ep 7 |
| Kennedy   | Home      | Studying for finals; doesn't know yet | Alone | Knowledge ledger: no learn |
| …         |          |          |      |                      |
```

If the ledger uses a different shape, conform.

### Step 6 — Cross-check

- Does this scene's off-page log contradict any prior on-page
  scene? (E.g., we said Lamar was at the fortress, but a prior
  scene showed him in a bar at the same time.)
- Does an off-page entry contradict the knowledge ledger? (If
  X learned something from Y during this off-page block, log it
  in `knowledge.md` too.)
- Does an off-page entry suggest a foreshadow plant the on-page
  prose could honor? (Pass to `/foreshadow-trace`.)

### Step 7 — Surface

Report:
- N off-page entries added
- Any cross-ledger conflicts found
- Any foreshadow opportunities surfaced

## Behavior contract

- **Comprehensive for meaningful characters.** A plot-relevant
  off-page character without an entry is a continuity hole
  waiting to happen.
- **Speculative is OK — but mark it.** Sometimes the writer
  hasn't decided what a character was doing. Log as TENTATIVE
  and flag for confirmation.
- **Don't publish.** This log is writer-internal. Prose never
  cites it directly; it informs prose.
- **Format-neutral.** Works across novel / TV / film.

## What you must NOT do

- **Don't backfill a character into a location they couldn't have
  reached.** Cross-check against the timeline + prior entries.
- **Don't write off-page action that contradicts known reveals.**
  Cross-check with the foreshadow ledger.
- **Don't drown the log in background population.** Track
  meaningful characters; trust the world to do the rest.

## Edge cases

- **A character's off-page block conflicts with a later on-page
  reveal.** Means either the log entry needs revision, or the
  reveal needs adjustment. Surface; let the writer decide.
- **An off-page block is intentionally a mystery for the writer
  too.** Log as UNKNOWN. Mystery for the writer is rare and
  worth surfacing.
- **The off-page action escalates into something larger than
  expected.** It may need to come on-page in a future scene
  (POV shift, character report). Flag.

## What "done" looks like

- The scene's off-page log entries written
- The ledger structure preserved
- Cross-ledger conflicts surfaced
- Hint opportunities flagged for `/foreshadow-trace`
- One-line summary to the user
