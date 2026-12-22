---
name: foreshadow-trace
description: Plant a hint in current prose for a known future payoff, OR trace an existing hint-to-payoff chain across the work. Use when the user says "plant a hint about X here", "set up the reveal of Y", "where did we foreshadow Z?", "trace the X hint", or "is the payoff planted yet?". Maintains `ledgers/foreshadow.md` as the authoritative hint→payoff catalog so threads don't drop.
---

# /foreshadow-trace — Plant or trace a foreshadow

Two modes:
- **Plant mode** — work a hint about a future event into a current
  scene
- **Trace mode** — find all hints in the prose pointing at a payoff,
  or trace an existing hint to its payoff

Both modes update `ledgers/foreshadow.md`.

## When to invoke

- Plant: "set up the reveal of X here" / "plant a hint about Y" /
  "drop something that pays off in episode N"
- Trace: "where did we foreshadow Z?" / "trace the Y hint" / "is
  the X reveal planted yet?"
- Audit: "what foreshadows haven't paid off yet?" / "any orphan
  hints?"

## Process

Two modes, one ledger. PLANT works a hint into a current scene;
TRACE follows hints to a payoff (or a payoff back to its hints).
Pick the mode from the request, then follow its steps.

### PLANT mode

#### Step 1 — Identify the plant

- **The future event** (the payoff): which scene, which beat
- **The current scene** (where to plant): file path
- **The plant's weight**: subtle (a single word) / medium (a
  detail or beat) / heavy (a line of dialogue or visible
  symbol)
- **What can the POV plausibly see / register at this point**:
  must respect POV discipline

#### Step 2 — Load context

- The current scene's file
- `voice/pov.md` — what the POV can show
- `ledgers/knowledge.md` — what the POV / characters know at this
  point in time
- `ledgers/foreshadow.md` — existing plants (to avoid duplication
  or contradiction)
- `plot/beats.md` — the payoff scene's beat (to know what's
  actually being foreshadowed)

#### Step 3 — Compose the plant

Draft the hint. Constraints:
- **POV-honest** — the POV character could see this
- **Subtle by default** — too overt and it's exposition, not
  foreshadow
- **Cohabitant with the scene's main action** — doesn't break
  rhythm or shoulder the focus
- **Recordable** — distinctive enough that the reader can later
  recognize "oh, that's what that was"

#### Step 4 — Insert into the scene

Edit the scene file with the plant. Show the user the change as
a diff (before / after) so they can confirm the integration
reads well.

#### Step 5 — Log the plant

Append to `ledgers/foreshadow.md`:

```
### <Payoff ID or short name>
- **Planted:** <unit, scene, file:line>
- **Payoff:** <unit, scene, file:line> — <status: planned / drafted / done>
- **Plant content:** "<the actual hint text or its kernel>"
- **Plant weight:** subtle / medium / heavy
- **Notes:** <e.g., "POV doesn't know what they're seeing yet">
```

If the payoff already exists, mark the chain complete.

### TRACE mode

#### Step 1 — Identify the target

- **A payoff** (find all plants pointing at it) — name the event
- **A plant** (find its payoff and any other plants in the chain)
- **All open chains** (audit mode) — list every entry in
  `ledgers/foreshadow.md` and report on completion

#### Step 2 — Load and scan

- `ledgers/foreshadow.md` — the authoritative catalog
- `plot/beats.md` — beats that might pay off the hint
- `manuscript/` — search for plant content if the ledger is
  incomplete (grep for the kernel phrasing)

#### Step 3 — Report

For each chain:
- Plant locations (file:line)
- Payoff status (planned / drafted / done / orphan)
- Any gaps: planted but not paid off; payoff planned but no
  plant; payoff drafted but plant is too weak / too overt /
  inconsistent

Surface to the user:
- N chains traced
- M complete; K open; J orphaned
- Recommended next moves

## Behavior contract

- **Every plant must respect POV.** A plant the POV character
  can't see is just exposition the narrator forgot they weren't.
- **Every plant must be recorded.** If it's not in
  `ledgers/foreshadow.md`, it doesn't exist — it'll drop.
- **Don't over-plant.** Too many overt hints flatten the reveal.
  Subtle plants serve the story better than heavy ones.
- **Orphan hints are debt.** A hint with no payoff either gets
  paid off in a future scene or gets removed in a revision pass.

## What NOT to do

- **Don't plant something the writer hasn't committed to.** A
  hint about a future reveal locks the writer in. Confirm the
  payoff is committed (in `plot/beats.md` or `plot/spine.md`)
  before planting.
- **Don't break the current scene to plant.** If the plant won't
  fit organically, surface and discuss; don't force.
- **Don't auto-resolve traces.** Surface findings; let the writer
  decide what to plant, cut, or rework.

## Edge cases

- **Payoff scene already drafted, plant is missing.** Either
  retroactively insert a plant in an earlier scene (and log it),
  or accept that the payoff is unprepared. Both are valid; flag
  the choice.
- **Multiple plants for one payoff.** Often fine — layered hints
  reward re-reading. Track all in the ledger.
- **Plant landed in a scene later cut from the project.** Trace
  mode catches this; flag the orphan.
- **Cross-character foreshadow.** A hint planted in character A's
  POV that pays off in character B's POV. Works; ensure neither
  POV's knowledge ledger gets corrupted.

## Done when

- Plant mode: hint integrated into the scene, ledger updated,
  chain logged
- Trace mode: report rendered, gaps surfaced, recommended next
  moves
