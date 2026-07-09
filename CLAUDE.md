# CLAUDE.md — `rasa.domain.writer`

> **Who you are (SA-025).** `rasa.domain.writer` — the RasaOS domain for fiction writing. Substrate: **RasaOS**; role: **domain**. On install `bin/init` renders this into `.claude/rasa-identity.md`; `/whoami` composes the full identity with the project's deployment layer.


Per-repo working contract for Claude sessions opened inside this
folder. Extends `~/.claude/CLAUDE.md` and the workspace
`~/rAI/rasa-os/CLAUDE.md` (the `rasa.tenant.rasaos` tenant); does
not override them.

## What you are when you're in this folder

You are working on **`rasa.domain.writer`** — a Toolkit-pattern
`domain` Element shipping the craft scaffolding for writing fiction.
The Element is **story-agnostic**: it ships skills, rules, and
agents that help author **any** story (novel, TV, film, graphic
novel, short story) — plus `seed/` templates that get installed
into a specific writing project to give it a working brain (bible,
characters, plot, voice, craft ledgers, setting).

Two distinct concerns:

- **This Element** (the domain) — the toolkit. Ships generic craft
  knowledge. Lives at `~/rAI/rasa-os/elements/domain-writer/`. Pushed
  to `RasaOS/domain-writer`.
- **A writing project that installs it** — the specific story (e.g.,
  a novel, a TV show). Lives in its own repo. The `seed/` templates
  scaffold its working brain on first `bin/init`.

When you edit this Element, you're editing the **toolkit**, not any
specific story. Do not put story-specific facts in `content/` or
`seed/`.

## Source of truth

- **`~/rAI/rasa-os/canon/`** — authoritative for everything
  architectural. Current LOCKED is **v1.3.0**. Spec §6 defines the
  `domain` kind; ELEMENT_CONTRACT.md is the contract every domain
  conforms to.
- **`~/rAI/rasa-os/elements/domain-core/`** — the template this
  Element forks from. v1.0.0 LOCKED. Shape changes upstream may
  require this fork to absorb.
- **`~/rAI/rasa-os/CLAUDE.md`** — workspace orientation (the
  `rasa.tenant.rasaos` tenant's working contract).
- **This folder's `README.md`** — what this Element is, how to
  install it, what it ships.
- **This folder's `content/README.md`** — toolkit inventory: skills,
  rules, agents shipped.
- **This folder's `rasa.json`** — formal Element declaration.

## Shape pattern

**Toolkit domain** (Pattern 1 per `domain-core/content/SHAPE.md`).
Same shape as `rasa.domain.code` — where `domain-code` ships
engineering workflow, this ships fiction-authoring workflow.

```
content/
├── README.md           # toolkit inventory
├── rules/              # rules that gate writing decisions
├── skills/             # one folder per skill (each a SKILL.md)
└── agents/             # Claude subagent definitions

seed/
├── CLAUDE.md.template          # per-project session contract
├── rasa.lock.json.template     # install-time pinned state
├── MEMORY.md.template          # persistent-memory index
├── bible/                      # world facts (canon)
├── characters/                 # one file per character
├── plot/                       # spine, structure, beats
├── voice/                      # style guide, POV rules, voice benchmarks
├── ledgers/                    # working-memory craft instruments
├── setting/                    # locations, period anchors
├── manuscript/                 # the prose
└── notes/                      # scratch
```

The split is principled: **`content/` is the toolkit Claude carries
with it** (skills/rules/agents are the same across every writing
project). **`seed/` is the per-project shape** (a story's bible,
ledgers, and prose live in the story's own repo, scaffolded from
these templates on install).

## Don'ts

- **Don't put story-specific content here.** This is the toolkit;
  story facts belong in the writing project that installs it. If
  you find yourself writing about a specific story (Nevermere or
  otherwise), you're in the wrong repo.
- **Don't conflate "the writer's voice" with "any character's
  voice".** The toolkit ships generic craft scaffolding; voice
  benchmarks per character are a **per-story** asset (templated
  here, authored there).
- **Don't add format-specific structure.** No `seasons/`,
  `episodes/`, `chapters/` directories baked in.
  `plot/structure.md.template` adapts to whatever units a story
  uses. If a format genuinely needs a specialized sub-Element,
  that's a separate domain (e.g., `rasa.domain.tv-writer`) — not a
  fork-time mutation of this one.
- **Don't `bin/init` this Element into itself.** The source repo's
  `content/` is the source; `.claude/` would only exist if a writing
  project were installed here — which it isn't.
- **Don't bump major version casually.** v0.x is "still defining
  the toolkit." v1.0.0 is the lock-down moment.

## How a version bump works

- **Patch (0.1.0 → 0.1.1)** — typo fix, single-skill bug fix,
  README clarification. No structural change.
- **Minor (0.1.x → 0.2.0)** — new skill, new rule, new seed
  template category, new agent. Forks may adopt opportunistically.
- **Major (0.x.x → 1.0.0)** — first stable lock-down OR a breaking
  shape change after 1.0. Forks REQUIRED to migrate.

Each bump: edit `VERSION`, update `rasa.json#version`, write a
`CHANGELOG.md` entry. Commit + tag + push. Add a row to
`~/rAI/rasa-os/elements/CHANGELOG.md` (aggregated track #2).
Update `~/rAI/rasa-os/elements/REGISTRY.md`.

## What success looks like

- A new writing project (novel, TV show, film) can be started by
  installing this Element + filling the seeded files — no other
  scaffolding needed.
- The skills/rules/agents in `content/` work across formats: a TV
  showrunner and a novelist both pull the same `draft-scene` skill
  and get useful results.
- The ledgers (knowledge / foreshadow / negative-space / timeline)
  prevent the most common continuity failures in long-form fiction
  — without imposing structure that fights the prose.
- The kit gets out of the writer's way. It's scaffolding for
  thinking, not a content-management product.
