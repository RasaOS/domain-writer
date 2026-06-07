---
name: beat-out
description: Break a unit (chapter, episode, act, issue) into ordered beats. Use when the user says "beat out chapter 3", "what are the scenes in episode 5", "outline this episode", "give me the beats for act 2", or hands you a chapter premise and asks for structure. Produces a beat list with POV, location, date, characters, and one-line summary per beat — feeds `/draft-scene` cleanly.
---

# /beat-out — Beat out a unit

Turns a unit's premise into an ordered list of beats. Each beat
becomes a `/draft-scene` invocation later.

## When to invoke

- "Beat out chapter X" / "outline episode N" / "what are the scenes
  in act 2"
- The user hands you a unit premise and asks for structure
- `plot/structure.md` lists a unit as ready-to-beat but
  `plot/beats.md` is empty for it

## Process

### Step 1 — Identify the unit

Capture from the user or `plot/structure.md`:
- Unit name (e.g., "Chapter 3", "S1E5", "Issue 4", "Act II")
- In-story dates / time block
- Premise (one paragraph: what this unit is about)
- Target beat count (or length estimate — beats roughly scale with
  unit length; ~5–10 for a chapter, ~6–12 for a TV episode)

If the premise is fuzzy or the unit doesn't exist in
`plot/structure.md` yet, surface and ask.

### Step 2 — Load context

Read:
- `plot/spine.md` — the top-level arc; this unit must serve it
- `plot/structure.md` — adjacent units; this unit's beats must
  land it where the next unit begins
- `plot/beats.md` — beats already drafted in adjacent units (don't
  duplicate moments, don't contradict commitments)
- `characters/<name>.md` for each character likely in the unit
- `ledgers/scene-state.md` — where each character left off (the
  unit's opening beat starts from there)
- `ledgers/knowledge.md` — what each character knows entering
  the unit
- `ledgers/timeline.md` — what's happened to this point
- `ledgers/foreshadow.md` — any planted hints that pay off in
  this unit

### Step 3 — Decompose

For each beat, define:
- **Position** (opening / midpoint / turn / closing)
- **POV character(s)** for the scene
- **Location**
- **Date / time** (in-story)
- **Characters present**
- **Summary** — one to three sentences: what happens, what changes
- **Function** — what this beat does for the unit (sets up, raises
  stakes, complicates, reveals, pays off)
- **Open question / hook** — what carries forward to the next beat

### Step 4 — Validate the sequence

Run a quick coherence check across the beats:
- Does each beat's opening state follow from the prior beat's
  ending state? (Geography, knowledge, relationships.)
- Does the unit's last beat hand off cleanly to the next unit?
- Are the rising stakes / structural shape coherent?
- Any beat that's redundant (does the same work as another)? Cut.
- Any beat that's a duty without a function? Cut.

### Step 5 — Write to `plot/beats.md`

Append the unit's beat list. Conventional shape per beat:

```
### Beat <N>: <Title or summary>
- **POV:** <character>
- **Location:** <where>
- **When:** <in-story date/time>
- **Characters:** <list>
- **Summary:** <1–3 sentences>
- **Function:** <what this does for the unit>
- **Hooks:** <what carries forward>
```

### Step 6 — Surface for review

Tell the user:
- N beats written
- Path: `plot/beats.md`
- One-line rationale for the unit's structural shape
- Next step: "review the beats, then `/draft-scene` per beat"

## Behavior contract

- **Beat = the smallest narrative unit you'd draft as one scene.**
  Not a chapter outline; not a paragraph plan.
- **Don't draft prose.** Beats are scaffolding for prose; the
  prose comes from `/draft-scene`.
- **Continuity-honest.** Every beat must be consistent with
  prior ledger state.
- **Format-neutral.** Works for novel chapters, TV episodes,
  film acts, comic issues. The beat shape doesn't change.

## What you must NOT do

- **Don't overspecify.** A beat isn't a full scene plan; it's
  enough to draft a scene from. Three sentences of summary is
  typically enough.
- **Don't invent canon.** If a beat needs a world fact you can't
  find, ask or check.
- **Don't reorder existing beats** in `plot/beats.md` unless
  the user explicitly asks.
- **Don't propagate to ledgers.** Beats are plans, not events.
  Ledgers update when scenes are *drafted* and *committed*,
  not when beats are planned.

## Edge cases

- **Premise too vague to decompose.** Surface; ask the user to
  expand the unit premise first.
- **Unit doesn't serve the spine.** Flag. A unit that doesn't
  earn its place is a structural problem; surface before beating
  it out.
- **Unit-to-unit handoff is broken.** The unit's last beat can't
  reasonably hand off to the next unit's opening. Surface; may
  need to revise the spine or one of the adjacent units.
- **The unit has too many beats to fit.** Likely the unit should
  be split, or some beats compressed/merged. Surface.

## What "done" looks like

- `plot/beats.md` has the unit's beats appended in order
- Each beat is specified per the shape above
- The opening beat follows from the prior unit's close
- The closing beat hands off cleanly to the next unit
- One-line summary to the user with the next step
