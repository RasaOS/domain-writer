# content/

The **hybrid-shape** payload for `rasa.domain.writer` (see `SHAPE.md`). Ships the
universal craft scaffolding Claude carries into any writing project
that installs this Element.

Per-story material — a specific story's bible, ledgers, manuscript
— does NOT live here. That belongs to the installed writing project
and is scaffolded from `seed/` at install time.

---

## Inventory

### `rules/` — 7 files

Project-side gates and conventions, named `<topic>-rules.md`. Installed to
`.rasa/rules/domain-writer/` (rasa.core's structure rules: every Element's
rules live under its own namespace).

| File | What it gates |
|------|---------------|
| `canon-rules.md` | Don't invent canon — check `bible/` first; raise to canon when stable |
| `pov-rules.md` | Camera fidelity — what the POV character can and cannot see / know |
| `voice-rules.md` | Voice consistency, character-specific quirks, against per-character benchmarks |
| `period-rules.md` | Era and setting authenticity, anachronism guard |
| `continuity-rules.md` | Knowledge / scene-state / timeline / relationship-ledger consistency |
| `style-guide-rules.md` | Project-specific style-guide compliance (em-dash rules, tense, register) |
| `negative-space-rules.md` | Off-camera activity log integrity — what's happening when POV isn't watching |

### `skills/` — 28 skills

Each is a folder containing a `SKILL.md`. Installed to `.claude/skills/`;
rasa.core's `bin/init` mirrors each to `.agents/skills/`. The universal
skills (`/sync`, `/promote`, `/whoami`, `/scaffold`, `/codify`, `/flow`) are
rasa.core's and are not shipped here (SA-036 SC-001).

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
| `audit-continuity/` | Run the continuity-checker across the manuscript or an arc; unit-by-unit report |
| `validate-benchmark/` | Lock a passage as a character's voice benchmark in `voice/benchmarks/` |
| `find/` | Canon-aware search across bible, characters, plot, voice, ledgers, manuscript |
| `brainstorm/` | Exploratory mode without rules-gating; promotes ideas to beats or questions at the end |
| `where-am-i/` | Project-wide status: counts, drafted vs planned, open questions, foreshadow health |
| `load-session/` | Session-start briefing from MEMORY, ledgers, next beats, last scene |
| `save-session/` | Session-end state to `SAVED.md` so the next session resumes cleanly |
| `memory-promote/` | Capture a stabilised observation or method to `memory/` and index it |
| `manuscript-export/` | Concatenate the manuscript into one readable file |
| `auto-context/` | Toggle the session-start and session-end hooks (`on`, `off`, `status`) |
| `audit-book/` | The book audit before a tightening draft: fat by kind, later canon, pace levers, folds, lines that must not move, CANON? questions, per-chapter appendix (`references/audit-template.md`, `fat-kinds.md`) |
| `read-book/` | The fresh read after a pass: seams, voice, grammar; every finding quoted with `file:line` and a recast (`references/read-template.md`) |
| `apply-findings/` | The fixer: verify each finding in place, apply or decline with reasons, frozen set and restores untouched, engine checks after (`references/fixes-log-template.md`) |
| `plan-revision/` | A writer's literary brief for a finished book turned into a scene-level revision plan built only from beats the book already holds |
| `tighten/` | Apply one revision plan to one book as a prose pass (the five-part sentence test, cuts and recasts), leaving a pass log the engine validates |
| `tag-and-build/` | Cut an official draft: the LOCKED version row, the annotated tag in the config's tag pattern, the PDF under the config's size cap |
| `literary-review/` | The professional editor's pass over one chapter: five passes against the voice file, style guide and canon, the engine's numbers as evidence, a PASS/REOPEN note with `file:line` findings (`references/review-template.md`) |
| `storykit/` | The engine: Python modules (`engine/config.py` first) every check and `writer-*` function calls; driven by `.rasa/local/writer.json` |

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
