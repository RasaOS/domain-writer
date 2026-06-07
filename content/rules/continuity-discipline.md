# Continuity discipline

Continuity errors are the silent kind. They don't break a single
scene — they accumulate, and by the time a reader catches one,
the trust is already lost.

The craft ledgers in `ledgers/` exist to prevent them:

- `ledgers/knowledge.md` — who knows what, when
- `ledgers/timeline.md` — in-story chronology
- `ledgers/relationships.md` — who is what to whom
- `ledgers/scene-state.md` — where everyone is at end of scene
- `ledgers/foreshadow.md` — planted hint → payoff

This rule gates new prose against them.

## The discipline

Before writing a new scene:

1. **Read `ledgers/scene-state.md`** for the most recent prior
   scene featuring any character in the new scene. Where are they?
   What state are they in? You can't open a scene with them
   somewhere they couldn't have gotten to.
2. **Read `ledgers/timeline.md`** for the date/time of the new
   scene. Is the gap from the last scene plausible? (A scene set
   eight hours after a brutal fight, with the character cheerful
   and uninjured, is a continuity hole.)
3. **Read `ledgers/knowledge.md`** for each character in the scene.
   What do they know at this point? What don't they know? Their
   dialogue and behavior must match.
4. **Read `ledgers/relationships.md`** for the current state of
   pairs interacting in the scene. Have things shifted? A scene of
   easy banter with someone they fought with last episode requires
   either continuity or a beat acknowledging the shift.

After writing a new scene:

5. **Update `ledgers/scene-state.md`** with end-of-scene state for
   each character present.
6. **Update `ledgers/knowledge.md`** if any character learned
   something new (or shared a secret).
7. **Update `ledgers/timeline.md`** with the scene's date/time and
   placement.
8. **Update `ledgers/relationships.md`** if any pair's status
   shifted.

## When it applies

Every scene. Mandatory before drafting; mandatory before closing.

## Quick check before committing prose

- For each character in the scene: do they know everything they're
  acting like they know? Nothing more?
- For each character: are they physically where they could
  plausibly be, given where the last scene left them?
- Time elapsed since prior scene: does the prose acknowledge it
  (sleep, eat, travel) or compress it cleanly?
- Relationships: any pair acting incongruously with their current
  ledger status?

## What to do when you find a violation

- **Knowledge gap** → either rewrite the prose to reflect what
  the character actually knows, OR identify the on-page moment
  they could have learned the missing fact (add the scene or
  the exchange).
- **Location impossibility** → bridge it (a beat showing the
  travel, or a time-jump that licenses the placement) or rewrite
  the scene's opening.
- **Time elapsed not acknowledged** → add a beat. ("The next
  morning…" / "Three days later…" — small, low-cost.)
- **Relationship incongruity** → add a beat acknowledging the
  shift, or flag if the ledger is wrong.

## What to do when scene closes

The post-scene updates aren't optional. The ledgers only work if
they're current. If you skip the update, the next scene will
drift, and you won't know why.

Use the `knowledge-update`, `negative-space-update`, and
`scene-state` skills (in `.claude/skills/`) to do these updates
cleanly, not freehand in chat.

## What this rule is NOT

- **Not the canon-discipline rule.** Canon is what's *true in the
  world*; continuity is what's *been established on-page*. They
  overlap, but the canon check is "does this contradict
  `bible/`?" while the continuity check is "does this contradict
  what's already happened on the page?"
- **Not the POV rule.** POV gates what the camera can see;
  continuity gates what's been *learned* on-page. A character can
  see something the reader doesn't know yet (the knowledge ledger
  tracks who-saw-what-when).
- **Not the negative-space rule.** Negative-space is what's
  happening off-page; continuity is what's happening on-page (and
  what should logically follow).

## Related

- `ledgers/knowledge.md`
- `ledgers/timeline.md`
- `ledgers/scene-state.md`
- `ledgers/relationships.md`
- `negative-space-discipline.md` — the off-page log
- `canon-discipline.md` — the world's facts
