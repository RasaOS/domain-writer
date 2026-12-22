# Period fidelity

The era and setting are part of the story's contract. Period drift
(an anachronism, a culturally wrong reference, a slang term from
the wrong decade) breaks the spell more loudly than the writer
expects.

Period facts live in the project's period file and `bible/world.md`.
The period file is the one the writer config names
(`.rasa/local/writer.json`, key `period_file`); without a config or
that key it is `setting/period.md`. Below, `setting/period.md` means
whichever file that resolves to. This rule gates every reference,
line of dialogue, and sensory description against them.

## The discipline

Before letting any of the following land in prose:

- A song, film, show, book, magazine, news event, or cultural
  reference
- A piece of technology (phone, computer, game console, car
  model, camera)
- A piece of fashion, hairstyle, brand, or product
- A slang term, idiom, or speech mannerism
- A political or economic context cue

Check it against `setting/period.md` and `bible/world.md`. If the
period is, say, December 2002 in the rural American South, then:

- No smartphones (BlackBerry was a thing, but no iPhones)
- No social media beyond AIM / Yahoo IM / chat rooms
- Real songs in rotation: check actual 2002 charts
- Real movies in theaters: check actual late-2002 releases
- Real political context: post-9/11, pre-Iraq invasion
- Slang: "tight", "off the chain", "dawg" — yes. "Lit", "no cap",
  "based" — no, those are post-2010.

For imagined settings, the project's bible IS the authority.
`bible/world.md` sets the technology level, social structure,
material culture. Anything outside that authority is
out-of-bounds.

## When it applies

Every scene that references the world. Especially:

- Setting description (what's on the wall, what's playing on the
  radio, what's in someone's hand)
- Dialogue (slang, period-appropriate metaphors, what kids actually
  said)
- Texture (what someone's wearing, driving, drinking, listening
  to)

## Quick check before committing prose

- Pick the most period-sensitive detail in the scene. Could it
  exist in the project's era? Is it the right vintage *within*
  that era? (Late-2002 fashion ≠ early-2002 fashion.)
- Run a slang check: any phrase that feels modern? Look it up.
- Tech check: anything in the prose that wouldn't exist yet?
- Reference check: any song / film / show — verify release date.

## What to do when you find a violation

- **Anachronism** → replace with the period-appropriate
  equivalent. If the wrong-period word made the prose work, find
  another word that achieves the same effect within the era.
- **Imagined-setting drift** → check `bible/world.md`. If the
  prose introduced tech or social structure not in the bible,
  remove or surface as a canon question.
- **Reference you can't verify** → flag in
  `ledgers/open-questions.md` rather than risking it.
- **Pattern of drift** → may be a style-guide gap. Surface to the
  writer; consider tightening `setting/period.md`.

## What this rule is NOT

- **Not a research project.** This rule fires when prose risks an
  anachronism, not as a continuous historian's check. Use
  judgment: a generic interior description doesn't trigger this;
  a specific song does.
- **Not for futuristic / fantasy projects that have decided their
  own rules.** The authority is whatever the bible says. If the
  bible says "this fantasy world has gunpowder but no electricity,"
  that's the rule.
- **Not a vocabulary censor.** A character can use period-correct
  language that's coarse or politically uncomfortable. The
  question is "would this be said *in this setting*?", not "would
  this be polite *today*?"

## Related

- `setting/period.md` — cultural register, references, anchors
- `bible/world.md` — physical / technological / social rules
- `voice-rules.md` — per-character speech patterns
- `ledgers/open-questions.md` — verification gaps
