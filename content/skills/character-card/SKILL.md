---
name: character-card
description: Author or update a character file in `characters/`. Use when the user says "add character X", "update character Y", "we need a card for Z", or when a new character first appears in a scene without a file. Captures voice quirks, wants, fears, secrets, arc, and key relationships — feeds voice-check, voice-fidelity, and draft-scene with the canon every other skill reads.
---

# /character-card — Author or update a character file

Each character in `characters/` has a file: their voice, wants,
fears, secrets, arc, and key relationships. Every other writing
skill reads these.

## When to invoke

- New character introduced in a scene without an existing file
- "Add character X" / "create a card for Y"
- "Update character Z" (after a development beat)
- Audit: a character's behavior in prose has drifted from their
  card; flag and propose updates

## Process

### Step 1 — Identify the target

- **Character name** — canonical spelling per `bible/glossary.md`
- **New or existing?** — if existing, read first
- **Source of this update** — first appearance, beat in
  `plot/beats.md`, writer instruction, or audit-driven

### Step 2 — Load context

- `bible/glossary.md` — confirm canonical spelling
- `bible/factions.md` — any faction membership
- `characters/<name>.md` if it exists
- The scene(s) where the character has appeared (if existing)
- `voice/benchmarks/<name>.md` if it exists
- `ledgers/relationships.md` for current pair states

### Step 3 — Author or revise the file

Use the project's character template (seeded from
`seed/characters/_template.md`). Fields typically include:

- **Name** — canonical
- **Aliases** — nicknames, code names, formal titles
- **Role** — POV / regular / recurring / one-shot
- **Age** — at story-start
- **Voice quirks** — sniffs, hair-chewing, earphones-with-no-music
  — the in-character beats to keep alive
- **Speech patterns** — register, vocabulary, dialect notes (see
  `voice/benchmarks/<name>.md` for the gold standard)
- **Wants** — what they're driving at, on-page and off
- **Fears** — what they're protecting against
- **Secrets** — what they're hiding, and from whom
- **Backstory** — relevant to the story; not encyclopedic
- **Arc** — where they start, where they end
- **Key relationships** — pairings and their dynamics (point to
  `ledgers/relationships.md` for current state)
- **Symbols / objects** — anything in `bible/objects.md`
  associated with them
- **Open questions** — what's not yet decided about them

If updating an existing card, append the new beat / development
to the relevant section. Don't silently overwrite. If a previous
fact has been retconned (rare), surface and confirm with the
writer first.

### Step 4 — Cross-check

- Spelling consistent with `bible/glossary.md`?
- Faction membership consistent with `bible/factions.md`?
- Voice notes consistent with `voice/benchmarks/<name>.md`?
- Relationships consistent with `ledgers/relationships.md`?
- Does anything here contradict on-page prose?

### Step 5 — Surface

Report:
- File written / updated: `characters/<name>.md`
- Sections changed
- Any cross-references flagged
- Recommended next step (e.g., "voice benchmark not yet validated
  — when this character has a scene, run `/voice-check` and
  validate a passage")

## Behavior contract

- **Canon-honest.** Use the canonical spelling, the canonical
  faction memberships, the canonical voice baseline.
- **Don't invent backstory unnecessarily.** Story-relevant
  backstory only. Avoid encyclopedic bloat.
- **Append, don't overwrite.** Character files accumulate; old
  facts remain unless explicitly retconned.
- **Surface gaps.** A character with no voice benchmark, no wants,
  no fears — flag.

## What you must NOT do

- **Don't invent secrets or voice quirks the writer hasn't
  approved.** Surface and ask.
- **Don't pad with personality-trait clichés.** "Loyal, brave,
  determined" is not a card. Specifics: what they do under
  pressure, what they refuse to say, what they sniff at.
- **Don't write the voice benchmark here.** That's
  `voice/benchmarks/<name>.md` — a different file, validated
  separately.

## Edge cases

- **Two characters with similar names.** Confirm with the writer
  which one — don't merge cards.
- **Character whose name changes mid-story.** Card under their
  primary name; alias the others.
- **Character whose secret IS their identity.** Card the surface
  presentation first; reveal at the appropriate point. Use
  `ledgers/knowledge.md` to track who knows the secret.
- **Group / ensemble entity.** May warrant its own card under
  `characters/` or `bible/factions.md` depending on scope.

## What "done" looks like

- `characters/<name>.md` written or updated
- All cross-references consistent
- Gaps surfaced (voice benchmark, missing wants/fears, etc.)
- One-line summary to the user
