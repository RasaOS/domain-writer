---
name: knowledge-update
description: Update `ledgers/knowledge.md` after a scene drafts — recording who learned what, who shared a secret, who deduced something. Use when the user says "update the knowledge ledger", "log what they learned", "who knows about X now?", or routinely after every `/draft-scene` (and revisions). Keeps the per-secret × per-character × per-time matrix honest, which prevents the #1 continuity failure in mystery and serialized work.
---

# /knowledge-update — Roll the knowledge ledger forward

`ledgers/knowledge.md` tracks, per secret × per character × per
time-point: who knows it, when they learned it, how. This skill
keeps it current after each scene.

## When to invoke

- After every `/draft-scene` (before moving on)
- After a revision that changes what a character learned in a
  scene
- "Who knows about X now?"
- "Update the knowledge ledger"
- Audit: "any open secrets nobody knows yet?" / "who knows X
  but hasn't shown it yet?"

## Process

### Step 1 — Identify the scope

Either:
- A specific scene just drafted (most common — read it)
- A revision to a prior scene (re-process from that point)
- An audit pass (no scope; report on current state)

### Step 2 — Load context

- The scene file (the actual prose)
- `ledgers/knowledge.md` — current state
- `bible/` — the universe of secrets (anything in `bible/mythology.md`,
  `bible/objects.md`, faction secrets in `bible/factions.md`)
- `characters/` — who exists and might know
- `ledgers/foreshadow.md` — hints planted (a plant doesn't grant
  knowledge but may shape what's about to be learned)

### Step 3 — Identify knowledge events in the scene

For each meaningful exchange in the scene, classify:

- **Reveal** — a character explicitly tells another a fact
- **Deduction** — a character infers something on-page from
  observation
- **Witness** — a character sees something firsthand
- **Hint received** — a character sees / hears something without
  understanding (e.g., a foreshadow plant they're the POV for)
- **Lie** — a character is told something false and believes it
  (their "known" state is now wrong, and that matters)
- **Withhold** — a character pointedly does NOT learn something
  others assume they would have

Each event names: which character, which secret/fact, when, how.

### Step 4 — Update the ledger

Append entries to `ledgers/knowledge.md`. Use the conventional
shape — either matrix per secret, or per-character event log,
per the project's choice.

Recommended skeleton (per-secret):

```
### Secret: <name / one-line summary>

| Character | Knows? | Learned (when, how) | Notes |
|-----------|--------|---------------------|-------|
| Clay      | yes    | Ep 3, Sc 2 (told by Lamar) | Doesn't yet grasp implications |
| Kennedy   | no     | —                   | Believes the cover story |
| Lamar     | yes    | Pre-show (backstory) | — |
| Sophie    | yes    | Pre-show (originator) | — |
```

If the ledger uses a different shape, conform to that. Don't
restructure.

### Step 5 — Cross-check

After the update, run a quick consistency check:
- Are there scenes where a character behaves like they know
  something the ledger now says they don't? (Or vice versa?)
  Surface as continuity issues.
- Are there secrets nobody knows yet but the writer is treating
  as common ground? Surface.
- Are there secrets the audience knows but no in-story character
  does? (Could be by design; could be a missing reveal.)

### Step 6 — Surface

Report:
- N events logged
- M secrets touched
- K continuity issues found (and what they are)
- Next step if any (e.g., "this scene needs a reveal beat
  earlier or the dialogue here breaks the ledger")

## Behavior contract

- **Run after every drafted scene.** If you skip, the ledger
  drifts silently.
- **Don't infer beyond the prose.** If a character could
  *plausibly* have learned something but the scene doesn't
  show it, don't log it. Knowledge requires an on-page event.
- **Lies and withholds count.** A character whose "known state"
  is false because they were lied to needs to be marked — their
  behavior should be consistent with the lie, not the truth.
- **Per-character × per-secret.** Don't simplify to "everyone
  knows" or "nobody knows" unless it's truly universal.

## What you must NOT do

- **Don't invent secrets.** Only the universe of facts in `bible/`
  plus reveals already on-page. New facts arrive via canon-
  authoring, not the knowledge ledger.
- **Don't backfill silently.** If the ledger has a gap from a
  prior scene, surface it and ask before back-populating.
- **Don't overwrite prior entries.** Append. The ledger's value
  is its history.

## Edge cases

- **A character "feels" something without on-page evidence.**
  Log as a hint received, not as knowledge.
- **A character learns something then forgets / suppresses.** Log
  the learning event AND the suppression (with the next-scene
  effect noted).
- **Multiple characters learn at the same moment.** Log each
  separately with the same source event referenced.
- **The scene contradicts a prior reveal.** This is a continuity
  issue — surface, don't smooth over.

## What "done" looks like

- The scene's knowledge events all logged
- The ledger's matrix / log structure preserved
- Continuity issues surfaced
- One-line summary to the user with next step
