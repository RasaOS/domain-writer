---
name: validate-benchmark
description: Capture a passage as the gold-standard voice benchmark for a character. Use when the user says "this is Clay's voice", "set this as the benchmark for X", "lock this passage as her voice", or after a scene drafts and the writer approves it as a voice exemplar. Writes voice/benchmarks/<name>.md with the passage + dimensional analysis, so /voice-check and the voice-checker agent have a real standard to test against.
---

# /validate-benchmark — Lock a passage as a character's voice

Without a benchmark, `/voice-check` can't fire. This skill lets you
capture a validated passage and the dimensional analysis that
defines what makes the voice work.

## When to invoke

- "This is X's voice — lock it"
- "Set this passage as the benchmark for Y"
- After a scene drafts and the writer approves the voice
- After significant voice evolution (refresh the benchmark)

## Process

### Step 1 — Identify the inputs

- **The passage** — inline, or a file path + line range, or a
  reference to "the scene I just approved"
- **The character** — name (canonical per `bible/glossary.md`)
- **Validation type** — `initial` (no benchmark yet) | `refresh`
  (replacing existing) | `addition` (adding a second exemplar
  for a different register or arc state)

### Step 2 — Load context

- `voice/benchmarks/<name>.md` if it exists (for refresh /
  addition)
- `characters/<name>.md` (cross-link)
- `voice/style-guide.md` (the project-wide baseline this voice
  sits on top of)

### Step 3 — Analyze the passage across dimensions

For each dimension, write a specific observation grounded in
this passage:

- **Rhythm** — sentence length distribution, comma cadence, break
  placement. Cite specific sentences if helpful.
- **Vocabulary register** — diction range, formality, jargon,
  slang. Note 2-3 representative words / phrases.
- **Contractions & elisions** — what this character contracts;
  dialect / dropped consonants; dialogue vs. narration
  distinctions.
- **Quirks** — established beats present in this passage
  (sniffs, hair-chews, gestures). Cite line.
- **Address conventions** — first-person? journal? direct address?
  Reference specific moments.
- **Tense** — past / present / hybrid. Cite drift if any (or
  confirm stability).
- **Banned moves** — any patterns the style-guide names as
  off-voice? Confirm absent.

### Step 4 — Articulate "what this passage captures"

The analysis above is mechanical. This step is interpretive —
what makes the passage *feel* like the character. Specific.
"Reaches for the poetic register when uncertain, cracks at the
punchline" is useful; "great voice" is not.

### Step 5 — Articulate "what this passage is NOT"

Drift prevention. Name 3-5 specific NOT-this things — temptations
that would feel right in generic prose but are wrong for this
character. ("Not florid — adjectives are earned." / "Not
consistently formal — the formality cracks.")

### Step 6 — Write the benchmark file

Path: `voice/benchmarks/<name>.md`.

If `initial`: write a new file from the seed template.
If `refresh`: overwrite, preserving the validation history.
If `addition`: append a new validated passage with its own
register note (e.g., "passage 2 — Clay's grief register, post-Ep
5").

Use the structure from `seed/voice/benchmarks/_template.md`:
identity, passage, dimensions, what-it-captures, what-it-is-NOT,
validation history.

### Step 7 — Update character file

In `characters/<name>.md`, ensure the "voice benchmark" field
links to `voice/benchmarks/<name>.md`. If it already does,
note "validated <date>" in the validation history section.

### Step 8 — Surface

Report:
- Benchmark written to: `voice/benchmarks/<name>.md`
- Validation type: <initial | refresh | addition>
- Dimensions captured: <count>
- Cross-link updated in: `characters/<name>.md`
- Next: `/voice-check` will now work on this character

## Behavior contract

- **Don't validate without the writer's explicit approval.** A
  benchmark is binding for every future scene; require the
  writer to confirm "yes, this is the voice."
- **Preserve refresh history.** A benchmark refresh doesn't erase
  the old one — log it in the validation history section.
- **Anchor in the passage.** Every dimension observation must
  cite something specific in the passage. No abstract claims.
- **Don't auto-validate ALL approved scenes.** Many approved
  scenes work without being the canonical voice exemplar.

## Style rules

- **Specific over abstract.** "Comma cadence breaks before the
  resolving phrase" beats "good rhythm."
- **Quote when useful.** A 5-word phrase from the passage in a
  dimension observation is more useful than 20 words of
  explanation.
- **Negative space matters.** The "what this is NOT" section
  is half the benchmark's value.

## What you must NOT do

- **Don't validate a passage that hasn't been approved.** Even
  if it reads well to you, the writer's approval is the gate.
- **Don't write the passage into the benchmark from chat memory.**
  Always pull from the actual file/scene. If it's inline, mark
  the source.
- **Don't compare to other characters' benchmarks during
  validation.** Each character stands alone.

## Edge cases

- **Refresh that contradicts initial.** Sometimes a refresh
  changes what the voice IS, not just how it's described. Log
  this in validation history; consider whether prior scenes
  drafted against the initial benchmark need a voice-check pass.
- **Two passages, both "the voice".** Use `addition` — keep both
  as exemplars. `/voice-check` can score against either.
- **Character whose voice evolves with their arc.** Validate
  per-arc benchmarks; reference each from `characters/<name>.md`
  with the arc stage noted.

## What "done" looks like

- `voice/benchmarks/<name>.md` written / updated
- Dimensional analysis grounded in passage specifics
- "What this is NOT" articulated
- Cross-link in `characters/<name>.md` updated
- One-line summary to writer

## Related

- `voice/benchmarks/<name>.md` — the file written
- `/voice-check` — reads the benchmark
- `voice-checker` agent — also reads the benchmark
- `voice-fidelity.md` rule — depends on the benchmark existing
- `characters/<name>.md` — cross-references the benchmark
