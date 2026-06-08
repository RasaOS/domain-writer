# CHANGELOG — `rasa.domain.writer`

Reverse-chronological. Each entry is a version bump.

---

## 0.2.0 — Session lifecycle + automation (2026-06-08)

### Daily-use additions

The v0.1.0 ship was structural — rules, gates, ledgers — but had
no support for the actual session lifecycle Claude works in.
v0.2.0 fills that gap so the kit is useful in real drafting, not
just complete in theory.

### `content/skills/` — 6 new skills

- **`load-session/`** — Bootstrap a session by loading MEMORY,
  recent ledger entries, the next unfinished beat, and the most
  recent manuscript file. Produces a structured session-start
  briefing. **The missing piece in v0.1.0.**
- **`save-session/`** — Closing bookend. Writes SAVED.md at
  project root capturing what was worked on, what's open, and
  what the next session should start with.
- **`validate-benchmark/`** — Lock a passage as the gold-standard
  voice benchmark for a character. Without this, `/voice-check`
  and `voice-checker` had no real reference to fire against.
- **`where-am-i/`** — Project-wide status briefing. Word count,
  scenes drafted vs. planned, ledger freshness, voice-benchmark
  coverage, foreshadow chain health. Color-coded health flags.
- **`brainstorm/`** — Exploratory mode. Rules-gates OFF so the
  conversation can range. End-of-session promotion prompt to
  capture surfaced beats, questions, decisions into the right
  ledgers.
- **`auto-context/`** — Toggle SessionStart + SessionEnd hooks.
  Includes `auto-context.sh` (Python-backed JSON manipulation
  of `.claude/settings.local.json`; pure-stdlib, idempotent).
  Per-user, gitignored.

### `bin/` — 1 new script

- **`bin/install-into <target-dir>`** — Thin wrapper around
  `bin/init` that adds target validation, existing-Element
  detection (warns / refuses if a different domain is already
  installed), and `--dry-run` reporting. The canonical path for
  installing the writing domain into an existing project (e.g.,
  retrofitting `nevermere`).

### `capabilities[]` additions

- `writing.session-lifecycle`
- `writing.brainstorm`
- `writing.benchmark-validation`
- `writing.project-status`
- `writing.install-into-existing`

### Behavior notes

- All v0.1.0 skills, rules, agents, and seed templates unchanged.
- `auto-context` hooks emit context at SessionStart (not full
  load — that's still `/load-session`'s job) and write SAVED.md
  at SessionEnd (best-effort, pure script).
- `install-into` honors `skip-if-exists` for seed files, so
  retrofitting an existing project (e.g., `nevermere` with its
  existing `bible/`, `characters/`, `plot/`) doesn't overwrite
  the writer's content.

### Conformance

- Canon **v1.3.0** ✓
- `domain-core` **v1.0.0** Toolkit pattern ✓
- `bin/check-manifest` passes ✓

### Open follow-ups (v0.3.0 candidates)

- `/find` — canon-aware search across bible / characters / manuscript
- `/promote` — open-question → decision → canon chain
- `/audit-continuity` — full-manuscript continuity pass
- `/memory-promote` — capture stabilized observations to `memory/`
- `/manuscript-export` — concatenate scenes to a single readable file
- Additional SessionStart hook richness (full ledger summary, not
  just minimal state) once the format proves itself in real use

---

## 0.1.0 — INITIAL (2026-06-07)

### First ship of the writing-domain toolkit

Forked from `rasa.domain.core` v1.0.0 via
`elements/orchestrator-workspace/bin/new-element domain writer`.
Adopts the **Toolkit shape pattern** (same as `rasa.domain.code`).

### `content/` ships

- **7 rule files** — `canon-discipline.md`, `pov-discipline.md`,
  `voice-fidelity.md`, `period-fidelity.md`,
  `continuity-discipline.md`, `style-guide-enforcement.md`,
  `negative-space-discipline.md`
- **10 skills** — `draft-scene/`, `beat-out/`, `voice-check/`,
  `foreshadow-trace/`, `knowledge-update/`, `negative-space-update/`,
  `scene-state/`, `revise-scene/`, `character-card/`, `location-card/`
- **4 agents** — `continuity-checker.md`, `voice-checker.md`,
  `period-fidelity-checker.md`, `negative-space-tracker.md`

### `seed/` ships

- `CLAUDE.md.template` — per-project session contract, customized
  for writing projects (format placeholder, voice baseline,
  hard-rules block).
- `rasa.lock.json.template` — install-time pinned state (inherited
  from `domain-core` baseline).
- `MEMORY.md.template` — persistent-memory index.
- `bible/` — 5 templates: `world.md`, `factions.md`,
  `mythology.md`, `objects.md`, `glossary.md`.
- `characters/_template.md` — per-character file template.
- `plot/` — 3 templates: `spine.md`, `structure.md`, `beats.md`.
- `voice/` — `style-guide.md`, `pov.md`, `benchmarks/_template.md`.
- `ledgers/` — 8 templates: `timeline.md`, `knowledge.md`,
  `foreshadow.md`, `relationships.md`, `negative-space.md`,
  `scene-state.md`, `open-questions.md`, `decisions.md`.
- `setting/` — `locations/_template.md`, `period.md`.
- `manuscript/`, `notes/` — empty by design.

### `capabilities[]`

- `writing.draft-scene`
- `writing.beat-out`
- `writing.voice-check`
- `writing.foreshadow-trace`
- `writing.continuity-ledger`
- `writing.negative-space-ledger`
- `writing.canon-discipline`
- `writing.pov-discipline`

### Conformance

- Canon **v1.3.0** ✓
- `domain-core` **v1.0.0** Toolkit pattern ✓
- `bin/check-manifest` passes ✓

### Notes for future bumps

- Skills are functional skeletons — full process content will mature
  through real use against a writing project (the first dogfooding
  loop is `nevermere` at `~/chazzromeo/ChazzCoin/nevermere/`).
- Format-specific helpers (TV-bible artifacts, screenplay formatting
  hooks, comic-script panels) are out-of-scope here — proposed as
  separate Elements (`rasa.domain.tv-writer`, etc.) if they earn it.
