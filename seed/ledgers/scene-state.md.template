# Scene state

End-of-scene state per character. Location, emotional state,
physical state, last-known knowledge, decisions pending. The next
scene's opening reads this to start in continuity.

The `continuity-discipline.md` rule reads this file. The
`/scene-state` skill writes to it. The `continuity-checker`
agent audits prose against it.

---

## How to use

- **Append after every drafted scene.** State accumulates;
  don't overwrite — the trajectory matters.
- **One entry per character present in the scene.** Even silent
  characters get an entry — silence is a state.
- **Reflects on-page reality.** State is what the prose
  established, not what the writer or Claude infers.
- **Cross-reference knowledge ledger.** Knowledge state changes
  log to `ledgers/knowledge.md`; here, link to those entries.

---

## Per-character end-of-scene template

```
### <Character> — as of <Unit/Beat / scene reference>

- **Location:** <where>
- **Emotional state:** <register; use language matching their voice>
- **Physical state:** <constraints — injured, drunk, exhausted,
  etc.>
- **Knowledge update:** see ledgers/knowledge.md — <event ID>
- **Pending decision:** <what they've committed to>
- **Plans:** <what they intend to do next, per their POV>
- **Open with:** <other character> — <pair status note>
- **Notes:** <freeform>
```

---

## State log

<!-- Append entries after each scene. Recommended grouping:

     ## Scene <ref>
     ### <Character A>
     - …
     ### <Character B>
     - …

     Or by character (with timestamps):

     ## <Character>
     ### As of Scene <ref>
     - …
     ### As of Scene <next ref>
     - …

     Pick a shape and stay consistent. Don't mix.
-->

---

## Drift warnings

<!-- Optional running list: characters who haven't been
     state-tracked recently (haven't appeared on-page in N
     scenes). They may need a negative-space entry to keep them
     locatable. Surface here for awareness; resolve via
     /negative-space-update. -->

---

## See also

- `ledgers/timeline.md` — anchors the scene references
- `ledgers/knowledge.md` — knowledge state per character
- `ledgers/negative-space.md` — state for off-page characters
- `ledgers/relationships.md` — pair status (updates when scene
  state shifts pair dynamic)
- `continuity-discipline.md` rule reads this file
- `/scene-state` skill writes to it
- `continuity-checker` agent audits it
