---
name: voice-check
description: Compare a passage of prose against a character's voice benchmark and flag drift. Use when the user says "does this sound like X?", "check the voice on this scene", "is this in-character?", "voice-check this passage", or after a draft when verifying it splices cleanly with prior approved prose. Returns a verdict (in-voice / drift / off-voice) with specific lines that broke and suggested rewrites.
---

# /voice-check — Compare prose against a voice benchmark

Holds new prose against the validated voice in
`voice/benchmarks/<character>.md` and reports drift.

## When to invoke

- "Does this sound like <character>?"
- "Voice-check this passage"
- "Is the voice consistent here?"
- After a draft, before merging — a verification pass
- Periodic audit: pull the most recent N scenes for a character
  and check them as a batch

## Process

### Step 1 — Identify the inputs

- **The passage** — what to check. Either pasted by the user, or
  the most recent draft in `manuscript/`, or a passage the user
  pointed at by path.
- **The character** — whose voice. From the user, or inferred from
  the POV / dialogue tags in the passage.
- **The benchmark** — `voice/benchmarks/<character>.md`. If no
  benchmark exists, surface and stop. Don't compare against an
  unstated standard.

### Step 2 — Load context

- `voice/benchmarks/<character>.md` — the gold-standard passage
- `voice/style-guide.md` — project-wide style baseline
- `characters/<character>.md` — quirks, wants, register hints

### Step 3 — Compare across dimensions

For the passage vs. the benchmark, score each dimension:

- **Rhythm** — sentence length distribution, comma cadence, where
  the breaks fall
- **Vocabulary register** — high/low diction, slang, formality,
  jargon
- **Contractions & elisions** — does this character contract?
  drop final consonants? use dialect spelling?
- **Quirks** — established tics (Clay sniffs; Kennedy chews
  her hair). Present? Forced? Natural?
- **Address conventions** — first-person? journal? direct
  address? Sustained or slipped?
- **Tense stability** — past or present default; any drift?
- **Banned moves** — anything the style guide named as
  off-voice?

### Step 4 — Render the verdict

Use a 3-bucket scheme:

- **IN-VOICE** — reads like the benchmark; safe to ship.
- **DRIFT** — mostly in-voice; one or two passages slip toward
  generic narrator or another character's register. Specific
  lines, with suggested rewrites.
- **OFF-VOICE** — material drift across multiple dimensions. May
  need a full rewrite, OR may signal the benchmark itself is
  stale (passage is right; benchmark is dated). Flag both.

### Step 5 — Surface findings

Return:

```
verdict: <IN-VOICE | DRIFT | OFF-VOICE>
character: <name>
benchmark: voice/benchmarks/<name>.md

dimension scores:
  rhythm:        <match | close | drift>
  vocabulary:    <…>
  contractions:  <…>
  quirks:        <…>
  address:       <…>
  tense:         <…>

specific drift (if any):
  - line N: "<the line>"
    issue: <what's off>
    suggest: <rewrite>
  - …

notes: <freeform — e.g., "benchmark may need refresh; the
        approved Dec-5 scene leans grittier than the current
        benchmark allows.">
```

## Behavior contract

- **Calibrated.** Distinguish "I'm sure this is off" from "I
  suspect this might be off." Say which.
- **No verdict without a benchmark.** If `voice/benchmarks/<character>.md`
  doesn't exist, stop and surface.
- **No silent rewrites.** Suggest rewrites in the report; don't
  edit the file unless the user invokes a separate revision skill.
- **Two-way: passage may be right; benchmark may be stale.**
  Always consider this — flag if the prose is consistently in a
  direction the benchmark isn't.

## What you must NOT do

- **Don't grade harshly to seem rigorous.** A passage can be
  in-voice and still surprise. Drift is drift; surprise is
  surprise.
- **Don't compare against another character's benchmark.**
- **Don't average across multiple characters in one pass.** Run
  the skill per character.
- **Don't soften the verdict.** OFF-VOICE means OFF-VOICE.

## Edge cases

- **Benchmark is a placeholder / TODO.** Surface; ask the user
  to validate a passage as the benchmark before checking.
- **Passage has dialogue from multiple characters.** Check each
  in turn; render per-character verdicts.
- **Style guide and benchmark conflict.** Style guide wins for
  project-universal rules; benchmark wins for character-specific
  voice. Surface the tension explicitly if both fire.
- **Benchmark drift over time.** If the project's voice has
  evolved, the benchmark may need refresh. Flag.

## What "done" looks like

- A verdict + dimension scores + specific findings
- Suggested rewrites for any drift lines
- Either "ready to merge" or "needs revision" stated clearly
- If the benchmark itself may be stale, that's surfaced too
