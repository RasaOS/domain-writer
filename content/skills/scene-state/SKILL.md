---
name: scene-state
description: Capture end-of-scene state for each present character — location, emotional state, physical state, what they just learned or decided. Updates `ledgers/scene-state.md`. Use after every `/draft-scene` so the next scene opens with continuity-honest characters. Prevents the most common opener-failure: a character starting somewhere they couldn't have gotten to, or in a state inconsistent with where the last scene left them.
---

# /scene-state — Capture end-of-scene state

`ledgers/scene-state.md` tracks: per character, the most recent
end-of-scene state. Location, emotional state, physical state,
last-known knowledge or decision. The next scene opening reads
this to start in continuity.

## When to invoke

- After every `/draft-scene`
- After a revision that changes how a scene ends
- "Where did Clay end up at the close?"
- "Update scene state"
- Audit: "any character with stale state? haven't seen them in N
  scenes?"

## Process

### Step 1 — Identify the scope

A scene just drafted (most common). Or a revision to a scene's
ending.

### Step 2 — Load context

- The scene file (the actual prose's closing beat)
- `ledgers/scene-state.md` — current state
- `ledgers/timeline.md` — to anchor "when" this scene closed
- `characters/` — for each character to confirm baseline state

### Step 3 — Identify present characters

Anyone who was on-page in the scene at any point. Anyone present
at close gets the most-current treatment; anyone who exited mid-
scene gets logged with their exit state and exit time.

### Step 4 — Capture state for each

For each character:
- **Location** — where they are at scene close
- **Emotional state** — joy / grief / fear / rage / resignation /
  determination / etc. Use language that matches their voice.
- **Physical state** — injured, exhausted, drunk, sober, hungry,
  rested. Note anything that constrains the next scene.
- **Last-known knowledge** — link to the most recent
  `ledgers/knowledge.md` entry for them
- **Decision pending** — anything they've committed to that
  the next scene must reckon with
- **Plans** — anything they intend to do next (per their POV)
- **Open with whom** — relationships shifted in this scene; pair
  status notes

### Step 5 — Update the ledger

Append entries. Conventional shape (per character):

```
### <Character> — <as of scene reference>

- **Location:** <where>
- **Emotional state:** <register>
- **Physical state:** <any constraints>
- **Knowledge update:** see ledgers/knowledge.md — <event ID>
- **Pending:** <decision or plan>
- **Open with:** <other character> — <status note>
```

Or, if the ledger uses a matrix (rows = characters, columns = end
of scene reference), conform to that.

### Step 6 — Cross-check

- Did any character exit the scene in a state that contradicts
  what the next planned beat assumes? (E.g., they end injured but
  the next beat has them sprinting.) Surface.
- Did anyone's location shift in a way that breaks the next
  scene's opening location? Surface.
- Any character with no scene-state update in N scenes (where
  they should have been "somewhere doing something")? They've
  drifted off the page — surface as a possible negative-space
  gap (refer to `/negative-space-update`).

### Step 7 — Surface

Report:
- N character states updated
- Any cross-ledger or cross-beat conflicts
- Any characters who haven't been state-tracked recently
- One-line next step

## Behavior contract

- **Run after every scene.** Skipping it means the next scene
  opens blind.
- **All present characters get an entry.** Even the ones who
  said nothing.
- **Reflects on-page reality.** State is what the scene's prose
  established, not what the writer or you imagine.
- **Format-neutral.** Works across novel / TV / film / comic.

## What you must NOT do

- **Don't infer state changes that weren't on-page.** A character
  is "sad" only if the scene shows it (directly or via behavior).
- **Don't overwrite prior entries.** Append; the ledger's value
  is its trajectory.
- **Don't auto-propagate to negative-space.** Off-page characters
  are a separate skill. State here is for characters who WERE in
  this scene.

## Edge cases

- **Character was present but didn't act.** Still log their
  state — silence in a scene can be the most loaded state.
- **POV character; we know more than other characters do about
  them.** Log richer — their interiority is on-page.
- **Scene ends ambiguously.** Log the ambiguity ("emotional
  state: unclear; either resigned or planning") and flag.
- **Character died in the scene.** Log final state; mark as
  deceased in `characters/<name>.md`; their scene-state stops
  updating from here.

## What "done" looks like

- Every present character has an end-of-scene entry
- The ledger structure preserved
- Cross-ledger conflicts surfaced
- One-line summary to the user with the next step
