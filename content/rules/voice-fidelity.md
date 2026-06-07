# Voice fidelity

Voice is *how* a character sounds. Per-character voice benchmarks
live in `voice/benchmarks/<character>.md` — each one a passage the
writer has validated as authentic.

This rule gates every line of dialogue and every interiority
passage against those benchmarks.

## The discipline

When writing a character's dialogue, internal monologue, or any
prose colored by their POV:

1. **Identify the character.** Look up `characters/<name>.md` for
   wants/fears/quirks and `voice/benchmarks/<name>.md` for the
   validated voice.
2. **Match the texture.** Sentence length, rhythm, vocabulary
   register, contractions, fillers, swears, sniffs, gestures, tics.
   The benchmark passage is the gold standard — new prose should
   read like it could splice in.
3. **Honor the quirks.** If the bible says "Clay sniffs" or "Kennedy
   chews her hair when daydreaming" — these are character signatures.
   Use them in-character, sparingly, naturally, never as
   checkbox tics.
4. **Distinguish characters from one another.** Two characters
   shouldn't sound alike unless the project explicitly says they
   do. A reader closing their eyes should know who's talking.

## When it applies

- All dialogue
- All internal monologue / interiority
- Narrator voice when the POV's voice colors the narration
  (first-person, third-limited, journal-style)
- Letters, journals, in-world artifacts written by a character

## Quick check before committing prose

- Open `voice/benchmarks/<character>.md`. Read the validated
  passage. Could this new prose splice in without seam?
- Does the rhythm match? (Long sentences vs. short. Comma cadence.
  Where the breaks fall.)
- Vocabulary register: does this character use these words? Would
  they use a word like "egregious" or would they say "fucked up"?
- Quirks: is the character's signature alive in the prose? Or
  forced like a checkbox?
- Two-character test: if you stripped the dialogue tags, could the
  reader still tell who's speaking?

## What to do when you find a violation

- **Drift toward generic voice** → rewrite, leaning into the
  benchmark. If it's hard, that's a signal the benchmark may not
  yet capture the character; flag to the writer.
- **Quirk-as-tic** → cut. Quirks earn their place by feeling
  natural, not by appearing.
- **Two characters indistinguishable** → rewrite one to lean
  harder on their voice. If both feel right, the benchmarks are
  too close — surface to the writer.
- **No benchmark exists yet** → flag to the writer; ask if any
  passage you've already drafted should be validated as the
  benchmark, or if a fresh one needs drafting.

## What this rule is NOT

- **Not a POV rule.** POV says *whose camera*. Voice says *how
  they sound*. See `pov-discipline.md`.
- **Not a style-guide rule.** The project-wide style guide
  (`voice/style-guide.md`) sets universal conventions (em-dashes,
  tense, register baseline). Voice fidelity is per-character on
  top of that.
- **Not a personality replacement.** Wants/fears/secrets live in
  `characters/<name>.md`. Voice is the *sound* of the personality,
  not the personality itself.

## Related

- `voice/benchmarks/<character>.md` — the validated voice passages
- `voice/style-guide.md` — universal voice conventions
- `characters/<name>.md` — personality, quirks, wants
- `pov-discipline.md` — camera fidelity
