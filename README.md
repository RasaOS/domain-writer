# Rasa · Domain · Writer

**Canonical name:** `rasa.domain.writer`
**Repo / folder:** `domain-writer`
**Kind:** `domain` (canon Spec §6) — Toolkit pattern
**Contract:** Element Contract v1.3.0
**Forked from:** `rasa.domain.core` v1.0.0
**Version:** 0.1.0 (initial)
**Status:** Active

---

## What this is

A story-agnostic `domain` Element for **writing fiction** — novel,
TV, film, graphic novel, short-story collection. Ships:

- **Craft skills** Claude invokes when drafting, beating-out,
  revising, voice-checking, foreshadow-tracing, and ledger-updating.
- **Rules** that gate craft decisions — POV discipline, canon
  discipline, voice fidelity, period fidelity, continuity
  discipline, style-guide enforcement, negative-space discipline.
- **Agents** — continuity-checker, voice-checker, period-fidelity-checker,
  negative-space-tracker.
- **Seed templates** for the per-story working brain — bible,
  characters, plot, voice, ledgers, setting, manuscript, notes.

Skills, rules, and agents are universal across formats. The seeded
project structure adapts to whatever a specific story needs.

## How it's used

```sh
# In a fresh writing project (e.g., a new novel or TV show):
mkdir my-new-story && cd my-new-story
rasa install rasa.domain.writer       # pulls Element, runs bin/init
# Scaffolds:
#   CLAUDE.md
#   .claude/rasa.lock.json
#   .claude/{skills,agents}/    (toolkit)
#   bible/  characters/  plot/  voice/  ledgers/  setting/
#   manuscript/  notes/  MEMORY.md
```

Then start drafting. Skills (`draft-scene`, `beat-out`, `voice-check`,
…) work against the seeded structure. Rules (POV discipline, canon
discipline, period fidelity) check new prose against the project's
own bible and ledgers.

## What's shipped

| Path | Purpose | Install policy |
|------|---------|----------------|
| `content/skills/*` | Writing-craft skills (10 to start) | directory-mirror → `.claude/skills/` |
| `content/rules/*.md` | Writing-craft rules (7 to start) | directory-mirror → `.claude/` |
| `content/agents/*.md` | Claude subagent definitions (4 to start) | directory-mirror → `.claude/agents/` |
| `seed/CLAUDE.md.template` | Per-project session contract | skip-if-exists |
| `seed/rasa.lock.json.template` | Install-time pinned state | init-only-with-sha |
| `seed/bible/*` | Per-story canon (world, factions, mythology, objects, glossary) | skip-if-exists |
| `seed/characters/_template.md` | Per-character file template | skip-if-exists |
| `seed/plot/*` | Spine, structure, beats | skip-if-exists |
| `seed/voice/*` | Style guide, POV rules, voice benchmarks | skip-if-exists |
| `seed/ledgers/*` | Working-memory craft ledgers | skip-if-exists |
| `seed/setting/*` | Locations, period anchors | skip-if-exists |
| `seed/manuscript/`, `seed/notes/` | Empty by design — story prose + scratch | skip-if-exists |
| `seed/MEMORY.md.template` | Persistent-memory index | skip-if-exists |

See `content/README.md` for the full inventory.
See `rasa.json` for the formal manifest.

## Shape pattern

**Toolkit domain** — same as `rasa.domain.code`. `content/` ships
capability-shaped subdirectories (skills, rules, agents); `seed/`
ships per-project scaffolding. See
`~/rAI/rasa-os/elements/domain-core/content/SHAPE.md` for the
pattern taxonomy.

## See also

- `~/rAI/rasa-os/elements/domain-core/` — the template this Element forked from
- `~/rAI/rasa-os/elements/domain-code/` — the sibling Toolkit domain (engineering)
- `~/rAI/rasa-os/elements/domain-legal/` — the sibling Structural domain (legal)
- Canon Spec §6 — the `domain` kind definition
- `~/rAI/rasa-os/elements/REGISTRY.md` — Element registry (registered on first ship)

## License

Apache-2.0 (inherited from `rasa.domain.core` baseline).
