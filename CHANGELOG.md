# CHANGELOG — `rasa.domain.writer`

Reverse-chronological. Each entry is a version bump.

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
