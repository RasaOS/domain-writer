# content/

The **Toolkit-shape** payload for `rasa.domain.writer`. Ships the
universal craft scaffolding Claude carries into any writing project
that installs this Element.

Per-story material — a specific story's bible, ledgers, manuscript
— does NOT live here. That belongs to the installed writing project
and is scaffolded from `seed/` at install time.

---

## Inventory

### `rules/` — 7 files

Project-side gates and conventions. Installed flat to `.claude/`
(matches `domain-code` precedent for rules).

| File | What it gates |
|------|---------------|
| `canon-discipline.md` | Don't invent canon — check `bible/` first; raise to canon when stable |
| `pov-discipline.md` | Camera fidelity — what the POV character can and cannot see / know |
| `voice-fidelity.md` | Voice consistency, character-specific quirks, against per-character benchmarks |
| `period-fidelity.md` | Era and setting authenticity, anachronism guard |
| `continuity-discipline.md` | Knowledge / scene-state / timeline / relationship-ledger consistency |
| `style-guide-enforcement.md` | Project-specific style-guide compliance (em-dash rules, tense, register) |
| `negative-space-discipline.md` | Off-camera activity log integrity — what's happening when POV isn't watching |

### `skills/` — 10 skills

Each is a folder containing a `SKILL.md`. Installed to `.claude/skills/`.

| Skill | Purpose |
|-------|---------|
| `draft-scene/` | Write a scene from a beat sheet entry, against bible + voice + ledgers |
| `beat-out/` | Break a unit (chapter / episode / act / issue) into ordered beats |
| `voice-check/` | Compare prose against a character's voice benchmark; flag drift |
| `foreshadow-trace/` | Plant a hint, or trace an existing hint → payoff chain |
| `knowledge-update/` | Update the knowledge ledger after a scene (who learned what) |
| `negative-space-update/` | Update the off-camera log after a scene (what other characters were doing) |
| `scene-state/` | Capture end-of-scene state for each present character (where, emotional, physical) |
| `revise-scene/` | Revise an existing scene against rules and ledgers |
| `character-card/` | Author or update a character file in `characters/` |
| `location-card/` | Author or update a location file in `setting/locations/` |

### `agents/` — 4 agents

Claude subagent definitions. Installed to `.claude/agents/`.

| Agent | Triggered when |
|-------|----------------|
| `continuity-checker.md` | New prose needs check against knowledge / scene-state / timeline ledgers |
| `voice-checker.md` | New prose needs check against voice benchmarks |
| `period-fidelity-checker.md` | New prose risks anachronism in setting / era / dialect |
| `negative-space-tracker.md` | Scene closes and off-camera state needs updating |

---

## What's NOT here

- **Per-story bible content** — worlds, characters, plots, specific
  voices. That's `seed/` (scaffolded into a story project at install
  time, then owned by the story).
- **Format-specific structure** — no TV-bible artifacts, screenplay
  layout, comic-script panels. The domain is format-agnostic;
  structure adapts to whatever the installed project needs. Format-
  specialized helpers belong in separate Elements if they earn it.
- **Prose.** Manuscripts live in story projects, not in this
  Element.

## How to add to this toolkit

A new skill, rule, or agent shipped through this Element should be:

- **Story-agnostic.** Works for any project that installs the
  domain — not just one writer's habits.
- **Format-neutral.** Doesn't assume novel-vs-TV-vs-film. If a
  feature only makes sense in one format, it belongs in a more
  specialized Element.
- **Earned, not speculative.** Add what's proven useful across at
  least one real writing project; don't ship instruments nobody's
  reached for.

Bump per `CLAUDE.md`'s version-bump policy. Add a row to
`~/rAI/rasa-os/elements/CHANGELOG.md` (aggregated track #2).
