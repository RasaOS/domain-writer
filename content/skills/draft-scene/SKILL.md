---
name: draft-scene
description: Draft a single scene of prose from a beat-sheet entry, against the project's bible, characters, voice, and ledgers. Use when the user says "draft scene N", "write the scene where X happens", "open scene of chapter 3", or when they hand you a beat and ask for prose. The skill reads canon and ledgers FIRST, then writes — preventing the most common drift failures (off-voice, off-POV, off-continuity, off-period).
---

# /draft-scene — Draft a single scene

Writes one scene of prose. Reads the project's working brain first;
writes second. Never drafts blind.

## When to invoke

- "Draft scene X" / "write the scene where Y" / "open scene of <unit>"
- The user hands you a beat and asks for prose
- A beat in `plot/beats.md` is marked ready for drafting

## Process

### Step 1 — Identify the beat

Either the user named it, or read `plot/beats.md` for the entry.
Capture:
- Unit (chapter / episode / act / issue)
- Position (opening, middle, closing)
- POV character(s)
- Location
- Date / time in-story
- Beat summary (what happens, what changes)
- Characters present

If the beat is missing or fuzzy, run `/beat-out` first to define
it cleanly. Don't draft against an undefined beat.

### Step 2 — Load context (mandatory)

In parallel, read:

1. **POV** — `voice/pov.md` (the camera rules)
2. **Voice** — `voice/style-guide.md` + `voice/benchmarks/<POV-character>.md`
3. **Characters in scene** — `characters/<name>.md` for each
4. **Location** — `setting/locations/<location>.md` if it exists
5. **Bible touches** — `bible/world.md` / `bible/mythology.md` / `bible/glossary.md` if the scene references them
6. **Ledgers** — `ledgers/scene-state.md` (where each character left off), `ledgers/knowledge.md` (what each knows now), `ledgers/timeline.md` (what time it is), `ledgers/relationships.md` (current pair states)
7. **Period** — `setting/period.md` if the scene risks anachronisms

Don't skip the load. The load IS the craft.

### Step 3 — Apply rules before writing

Hold these gates active while drafting:
- `pov-discipline.md` — camera fidelity
- `voice-fidelity.md` — per-character voice
- `canon-discipline.md` — bible compliance
- `continuity-discipline.md` — ledger compliance
- `period-fidelity.md` — anachronism guard
- `style-guide-enforcement.md` — universal style

### Step 4 — Draft the scene

Write the prose. One scene. Open in the POV character's register.
Honor the beat's structural target (does this scene open, escalate,
land a moment?). Close clean.

### Step 5 — Self-check before returning

Run a quick check against the gates above. Specifically:
- POV: is anything visible that the camera couldn't see?
- Voice: does each character sound like their benchmark?
- Continuity: is anyone in a place / state / knowledge they
  shouldn't be?
- Period: any anachronism?

If any check fails, fix in place before returning.

### Step 6 — Write the file

Path convention: `manuscript/<part-or-unit>/<NN>-<date>-<slug>.md`.
Numeric prefix preserves order. Date is the in-story date if the
project uses date-anchored units.

### Step 7 — Surface the next step

Tell the user:
- File written
- Word count
- Which gates passed
- One-line summary of what's now ready: "the next step is to run
  `/scene-state` and `/knowledge-update` to roll the ledgers forward."

DON'T run those automatically — the writer may want to revise the
scene before propagating its consequences into the ledgers.

## Behavior contract

- **Reads canon first; writes second.** Never draft blind.
- **One scene per invocation.** Not a chapter, not an episode.
  Use `/beat-out` to plan multiple scenes.
- **Doesn't propagate ledgers.** That's `/scene-state`,
  `/knowledge-update`, `/negative-space-update`. Drafting a scene
  doesn't commit consequences.
- **Doesn't invent canon.** If a fact about the world isn't in
  `bible/`, ask before writing it.
- **Returns the prose and the path.** Always.

## Style rules

- The skill's output to the user is brief: "drafted to
  `path`. Word count: X. Voice/POV/continuity/period all checked."
- The PROSE itself goes in the file, not the chat (unless the
  user explicitly asks to see it inline).
- No marketing language ("I'm excited to share…"). Just deliver.

## What you must NOT do

- **Don't skip the context load.** Even if you "remember" from
  earlier in the session, re-read — the project state may have
  shifted.
- **Don't compose multiple alternate drafts.** One scene per
  invocation. If the writer wants alternates, they'll ask.
- **Don't auto-update ledgers.** Drafting and ledger-propagation
  are separate concerns. Let the writer review the scene first.
- **Don't push prose into chat by default.** The file IS the
  deliverable.

## Edge cases

- **Beat is ambiguous.** Surface, don't guess. Ask.
- **Two characters' voices haven't been benchmarked yet.** Surface;
  ask if the writer wants to validate a passage as the benchmark.
- **Continuity conflict** (the beat requires something the ledgers
  say can't be true). Surface as a contradiction, don't paper
  over.
- **Scene won't close in one unit.** Fine — write what fits. Tell
  the user where it broke and what's left.

## What "done" looks like

- A file in `manuscript/` containing the scene's prose
- Gates checked, no silent violations
- A one-line summary to the user
- Clear next step: review, then propagate ledgers
