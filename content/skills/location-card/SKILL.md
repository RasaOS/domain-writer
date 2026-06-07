---
name: location-card
description: Author or update a location file in `setting/locations/`. Use when the user says "add location X", "update the dock card", "we need a card for the Wall", or when a recurring location first appears without a file. Captures sensory anchors (sight, sound, smell, light, mood) so prose stays consistent across scenes set there. Feeds draft-scene, period-fidelity, and continuity-discipline with locked-in atmosphere.
---

# /location-card — Author or update a location file

Each recurring location in `setting/locations/` has a file: the
sensory anchors and mood the prose should hit consistently every
time. Prevents a location from drifting between "atmospheric" and
"generic" across scenes.

## When to invoke

- New recurring location first used in a scene
- "Add location X" / "create a card for the Y"
- "Update the Z card" (after a story event changes the place)
- Audit: a location described differently across scenes
  (atmosphere, key features) — surface as drift

## Process

### Step 1 — Identify the target

- **Location name** — canonical
- **Type** — interior / exterior, public / private, recurring /
  one-shot
- **In-story significance** — what role does it play (sanctuary,
  threat, neutral ground, threshold, etc.)

Don't card every location. Recurring + significant only. A bus
stop a character passes once doesn't need a card.

### Step 2 — Load context

- `bible/world.md` — for geography, climate, period-correct
  details
- `setting/period.md` — for cultural register
- `setting/locations/<name>.md` if it exists
- Scenes that have used this location (read for current sensory
  treatment)

### Step 3 — Author or revise the file

Use the template (seeded from `seed/setting/locations/_template.md`).
Fields typically include:

- **Name** — canonical
- **Type** — interior / exterior, indoor / outdoor, public / private
- **Geography** — where in the story's world
- **Owner / controller** — who runs / lives in / governs the place
- **Hours / access** — when it's open, who can enter
- **Sensory anchors**:
  - **Sight** — light, color, dominant visuals
  - **Sound** — ambient noise, signature sounds
  - **Smell** — distinctive scents
  - **Touch / temperature** — climate, surfaces
  - **Mood** — the affective register the prose should land
- **Recurring elements** — props, fixtures, people, animals
- **Variants** — how the location changes by time of day, season,
  weather, occupancy
- **Key scenes** — links to scenes set here (cross-reference)
- **Symbolic weight** — what this place means in the story
- **Open questions** — anything undecided

### Step 4 — Cross-check

- Geography consistent with `bible/world.md`?
- Period anchors consistent with `setting/period.md`?
- Sensory anchors consistent across scenes already drafted here?
  (If not, flag the drift.)
- Owner / controller consistent with `bible/factions.md`?

### Step 5 — Surface

Report:
- File written / updated: `setting/locations/<name>.md`
- Sections changed
- Any cross-references or drift flagged
- Recommended next step

## Behavior contract

- **Sensory anchors lock the prose.** A location's smell on page
  300 should match its smell on page 30 (or shift for a reason).
- **Atmospheric, not encyclopedic.** What matters is the feel,
  not the floor plan.
- **Period-honest.** A 2002 American small-town diner has different
  sensory anchors than a 2024 one. Tag them.
- **Variants are useful.** Same place at midnight vs. noon vs. in
  a thunderstorm — note what changes.

## What you must NOT do

- **Don't card every location.** Recurring or significant only.
- **Don't invent geography that contradicts `bible/world.md`.**
- **Don't generic-ize.** "A diner with a counter and stools" is
  not a card. "The counter is chipped Formica patterned in faded
  burgundy stars; the air smells like burned coffee and the
  Pine-Sol they mop with at 5 AM" is a card.
- **Don't write prose here.** Sensory anchors, not full
  description. Prose pulls from these anchors in scene.

## Edge cases

- **Location that changes drastically mid-story.** Card the
  before-state; create a separate card (or a "Variants" section)
  for the after-state. Cross-reference.
- **Location that's a character.** (A house, a city, a forest
  that's an entity.) May warrant a `characters/` entry instead
  of (or in addition to) a location card. Surface to the writer.
- **Imagined / fictional location.** Same rules; just lock the
  invented details in canon (`bible/world.md`) first.
- **Real-world location.** Period-correct details matter — what
  did it look / sound / smell like at the story's time, not now.

## What "done" looks like

- `setting/locations/<name>.md` written or updated
- Cross-references consistent
- Drift across already-drafted scenes flagged if any
- One-line summary to the user
