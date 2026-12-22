# Style-guide enforcement

The project's style guide defines the universal style conventions
for the prose — punctuation, tense, capitalization, formatting,
register baselines, named anti-patterns to avoid. It is the file the
writer config names (`.rasa/local/writer.json`, key `style_guide`);
without a config or that key it is `voice/style-guide.md`. Below,
`voice/style-guide.md` means whichever file that resolves to.

This rule gates every paragraph of new prose against it.

## The discipline

Before committing prose, check it against `voice/style-guide.md`.
The style guide may include:

- **Punctuation rules** — em-dash policy, ellipsis usage,
  hyphenation, oxford-comma preference
- **Tense rules** — past vs present default; tense-shift conventions
  (flashbacks, hindsight, dreams)
- **Person rules** — first vs third default; address conventions
  (does the prose ever use "you"? to whom?)
- **Capitalization** — proper nouns, in-world terms, treatment of
  faction names, titles
- **Formatting** — italics for thoughts (or not), block quotes for
  letters, scene breaks (`***` vs `# `), section markers
- **Register** — the tone baseline (gothic, sparse, lyrical,
  hard-boiled, etc.) and what would feel out-of-register
- **Banned moves** — phrases or patterns the project has decided
  break the voice ("she was very tired", purple verbs, modern
  political language, etc.)

If `voice/style-guide.md` is empty or a placeholder, that's a
gap — surface it to the writer rather than guessing what the
rules should be.

## When it applies

Every paragraph of new prose. Every revised passage. Tagging
captions in graphic novel scripts. Stage directions in
screenplays. All of it.

## Quick check before committing prose

- Punctuation: em-dashes used the way the style guide allows? Or
  the way it forbids? Ellipses?
- Tense: stable? No drift to present in a past-tense project?
- Register: does the prose feel of-a-piece with prior approved
  prose? Or has it slipped toward generic narrative voice?
- Banned patterns: any of the named anti-patterns showing up?

## What to do when you find a violation

- **Convention violation** → fix in place. (Style is binary: it
  is or isn't conforming.)
- **Banned-pattern hit** → rewrite. Don't ship prose the style
  guide named as broken.
- **Register slip** → revise toward the project's baseline. If
  the slip felt necessary, surface to the writer (maybe the style
  guide needs adjustment).
- **Style guide silent on the question** → make the conservative
  choice and flag in `ledgers/open-questions.md`. Don't establish
  a new convention unilaterally.

## What this rule is NOT

- **Not a voice-fidelity rule.** Voice is per-character (see
  `voice-rules.md`); style is project-wide.
- **Not a copy-edit pass.** Spelling, grammar, and proofreading
  are downstream. This rule is about style choices, not typos.
- **Not a creative restraint.** A project's style guide can
  forbid em-dashes; that doesn't constrain what the prose *says*,
  only how it punctuates. Style is the *texture* of the writing,
  not the substance.

## Related

- `voice/style-guide.md` — the project's actual rules
- `voice-rules.md` — per-character voice on top of style baseline
- `pov-rules.md` — camera fidelity (separate concern)
- `ledgers/open-questions.md` — style gaps to surface
