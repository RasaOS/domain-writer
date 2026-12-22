# CHANGELOG — `rasa.domain.writer`

Reverse-chronological. Each entry is a version bump.

---

## 0.4.0 — 2026-12-22

### Conform to rasa.core 0.6.0 and contract 1.4.0 (W1.1, W1.2)

- `requires.elements: rasa.core >=0.6.0`; `contract_version` 1.4.0; `nature: brain`; `rasa.corpora: []`; `shape_pattern: hybrid` with `content/SHAPE.md` saying why.
- Dropped the `/sync`, `/promote` and `/whoami` skills (core ships them; SA-036 SC-001) and the lockfile and deployment seeds (core's `bin/init` upserts `.rasa/rasa.lock.json` and seeds `.rasa/deployment.md`; SC-003, SC-004).
- `bin/init` and `bin/check-manifest` are byte-for-byte rasa.core 0.6.0's; `bin/install-into` removed (it wrapped the old installer and read `.claude/rasa.lock.json`).
- Rules install to `.rasa/rules/domain-writer/` and are named `<topic>-rules.md`: `canon-rules.md`, `continuity-rules.md`, `negative-space-rules.md`, `period-rules.md`, `pov-rules.md`, `style-guide-rules.md`, `voice-rules.md`. Every reference in `content/` and `seed/` follows.
- The skills entry in `rasa.json` enumerates all 28 skills.
- New `storykit` skill: the engine's home. `engine/config.py` finds and validates the project-owned writer config (`.rasa/local/writer.json`, seeded from `seed/writer.config.json.template` with TODO values; the loader refuses, naming the key, until filled). `tests/fixtures/story/` is the two-book fixture every engine parity test uses; `tests/test_config.py` covers the loader.
- `engine/count.py`, `engine/frozen.py`, `engine/passlog.py`: the prose counter, the frozen-set builder/checker and the pass-log validator moved in at parity (byte-identical JSON against the project tools they came from on every book folder, a frozen build at a tag with held lines, and three pass logs); every story literal (chapter pattern, book table, short names, manuscript root, versioning file, frozen folder, restore owner, part-cite prefix) now comes from the writer config. `tests/test_engine.py` runs them on the fixture story. `count.paragraphs()` groups prose lines into paragraphs for the paragraph-level checks.
- New `literary-review` skill with `references/review-template.md`: the five-pass editor's review (structure, character and voice, the line, machine-drafted tics, canon and continuity), story-agnostic (narrator, voice file, style guide, period file and canon paths from the writer config and the project's folders), numbers from the engine, deliverable with `file:line` findings and a PASS/REOPEN verdict.
- New `audit-book` (with `references/audit-template.md` and `fat-kinds.md`), `read-book` (`references/read-template.md`) and `apply-findings` (`references/fixes-log-template.md`) skills: the book audit, the reader after a pass and the fixer, from the crew's member cards, story-agnostic (books, folders, narrator, voice file, versioning, restore owner and the rulings record from the writer config). The config gains an optional `rulings` key (the project's rulings record; seed default `ledgers/decisions.md`).
- `tighten` flow (plan-revision -> tighten -> read-book -> apply-findings -> verify [person] -> tag-and-build); stamp models `ruling`, `version`, `continuity-sheet`; skills `plan-revision`, `tighten`, `tag-and-build`.
- `engine/build.py`: the designed reader PDF from the writer config and the book manifest (build-book.py ported at byte parity, five books); `references/book.default.css`; config: optional book keys `subtitle`, `parts`, `notice`, `episodes` and `pdf.imprint`, `pdf.work_dir`, `pdf.chrome`.
- Functions: `writer-count`, `writer-checks`, `writer-passlog`, `writer-frozen-check` (`content/functions/` → `.rasa/functions/domain-writer/`, registered by `rasa new function`); `engine/style.py` + `references/style.schema.json` (voice-stats at parity, reading `<styles_dir>/<narrator>.json`). Flows (`content/flows/` → `.rasa/flows/domain-writer/`) and stamp models (`content/stamps/` → `.rasa/stamps/domain-writer/`) registered.
- `engine/shapes.py`, `engine/prose_stats.py`, `engine/grammar.py`: shapes, prose-stats and grammar-sweep move into `engine/` at parity; the shape caps become data (`references/shapes.default.json`, project override at `<styles_dir>/shapes.json`).

## 0.3.3 — 2026-07-09

### Element identity layer (canon SA-025)

- Added `rasa.identity` ("the RasaOS domain for fiction writing"); `bin/init` generates `.claude/rasa-identity.md` from it every install + stamps project-owned `.claude/rasa-deployment.md`; ships `/whoami`; CLAUDE.md "Who you are" header.

## 0.3.2 — 2026-07-09

### Added generic `/sync` + `/promote` + `/kit`-aware `bin/init` (canon SA-024)

- `bin/init` now clones the Element source into `<project>/kit/<element>/`; `/sync` smart-pulls upstream, `/promote` smart-pushes local edits back upstream (both directory-mirror → installed into consumers).

## 0.3.1 — PATCH: scaffold.directories install bug (2026-06-08)

### Bug fix (surfaced by first real install — nevermere dogfood)

**`bin/init` ignored `scaffold.directories[]`.** The installer
applied `element.files[]` and `seed.files[]` but never read the
`scaffold.directories` key, so empty working dirs declared in the
manifest were never created. `rasa.domain.writer` is the first
domain to populate that key (`manuscript/`, `notes/`, `memory/`);
`domain-core` ships it empty, which is why the gap went unnoticed
upstream.

Symptom: after install, `memory/` did not exist — breaking
`/memory-promote` (writes `memory/<topic>.md`) and weakening
`/load-session` (reads `memory/`).

Fix: `bin/init` now applies `scaffold.directories[]` — creates each
dir if absent and drops a `.gitkeep` so the scaffold survives
commit. Idempotent (skips dirs that already exist).

**Upstream note:** the bug lives in the `domain-core` v1.0.0
`bin/init` that every domain forks. This patch fixes it locally in
`domain-writer`; the same fix should be promoted to `domain-core`
(and re-absorbed by `domain-code` / `domain-legal` / `domain-health`)
in a workspace-level pass. Flagged for orchestrator-workspace.

### Dogfood findings logged for v0.4.0 (not fixed here)

- `manuscript-export.sh` counts empty part-dirs (just `.gitkeep`)
  as "units" in its summary tally — cosmetic.
- `auto-context.sh load` counts template-placeholder `###`
  headers as open questions in the minimal state summary — should
  skip code-fence scaffolding.
- Install into a pre-existing project creates `plot/spine.md` /
  `structure.md` / `beats.md` templates alongside a project's own
  differently-named plot files (e.g. nevermere's
  `plot/part-1-week-spine.md`), and `ledgers/open-questions.md` /
  `voice/style-guide.md` alongside a project's existing
  `notes/open-questions.md` / `notes/style-guide.md` — conceptual
  duplication. Consider an install-time "adopt existing files"
  reconciliation step, or clearer guidance in `/onboard`.

### Conformance

- Canon **v1.3.0** ✓
- `domain-core` **v1.0.0** Toolkit pattern ✓
- `bin/check-manifest` passes ✓
- Verified: re-install creates `memory/` + `.gitkeep`, fully
  idempotent on existing content.

---

## 0.3.0 — Canon-promotion + audit + export (2026-06-08)

### Filling the medium-leverage gaps

v0.2.0 closed the session-lifecycle hole. v0.3.0 fills the
medium-leverage gaps surfaced during the v0.2.0 design: canon
search, promotion chain, continuity audit at scale, memory
capture, and readable export.

### `content/skills/` — 5 new skills

- **`find/`** — Canon-aware search across bible / characters /
  plot / voice / ledgers / manuscript. Results grouped by
  category; cross-checks glossary; suggests canonical spelling
  on near-misses.
- **`promote/`** — Walk the canon-promotion chain:
  open-question → decision → canon. One step per invocation;
  cross-reference surfacing; preserves history at every stage.
- **`audit-continuity/`** — Run the `continuity-checker` agent
  across the manuscript (or an arc) with shared ledger load.
  Aggregate per-dimension verdicts, surface cross-scene
  patterns, prioritize fixes. Saves report to
  `notes/audit-continuity-<date>.md`.
- **`memory-promote/`** — Capture stabilized observations,
  craft patterns, methodological agreements to `memory/` and
  index in `MEMORY.md`. The layer between session-ephemeral and
  project-canon.
- **`manuscript-export/`** — Concatenate scenes (in structure
  order) into a single readable file. Format `.md` / `.txt`,
  delegates to `docx` / `pdf` skills for those formats. Includes
  the helper script `manuscript-export.sh` for deterministic
  concatenation.

### `capabilities[]` additions

- `writing.canon-search`
- `writing.canon-promotion`
- `writing.continuity-audit`
- `writing.memory-promotion`
- `writing.manuscript-export`

### Behavior notes

- All v0.1.0 + v0.2.0 skills / rules / agents / seed templates
  unchanged.
- `/find` is grep-with-grouping, not a search index — fast on
  small/medium projects, may want a real index for very large
  manuscripts (deferred).
- `/audit-continuity` shares a single ledger load across all
  per-scene audits so the audit references a consistent state.
- `/manuscript-export`'s helper script honors `plot/structure.md`
  ordering; falls back to directory + filename alphabetical
  when structure is silent.

### Conformance

- Canon **v1.3.0** ✓
- `domain-core` **v1.0.0** Toolkit pattern ✓
- `bin/check-manifest` passes ✓

### Open follow-ups (v0.4.0 candidates)

- `/scene-opener` / `/cliffhanger` — workshop the most-rewritten
  ~200 words of any scene (opening and closing)
- `/onboard` — guided first-30-minutes after install (interactive
  tour through filling in bible, plot, voice basics)
- Hooks v2 — richer SessionStart context (full ledger summary,
  not just minimal state) once the v0.2.0 minimal version proves
  itself
- `/dialogue-spar` — generate dialogue exchanges in a character's
  voice for craft sparring (separate from drafting)
- Symbology ledger (only if first real use confirms the need)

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

- `continuity-sheet` stamp: location `ledgers/continuity/*.md` (was `ledgers/episodes/*.md`, which claimed a project's pre-stamp sheets and failed `rasa check` on install).
