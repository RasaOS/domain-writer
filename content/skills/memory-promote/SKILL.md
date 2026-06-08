---
name: memory-promote
description: Capture a stabilized observation, methodology, or craft pattern to memory/ and index it in MEMORY.md. Use when the user says "remember this", "save that to memory", "promote this to memory", "this is the formula — keep it", or at end-of-session when a brainstorm or decision has landed something worth keeping across sessions. The persistence layer above ledgers/decisions.md — for things that aren't canon but ARE worth not re-deriving every session.
---

# /memory-promote — Capture to persistent memory

`memory/` is the persistent layer above session-local chat and
below project canon. Things land here when:

- A craft pattern has stabilized ("Clay's retroactive register
  works when X, Y, Z")
- A methodological agreement has been reached ("we do multi-seed
  sweeps for stochastic experiments")
- A reusable observation has surfaced ("the dock-passage
  paragraph is the validated benchmark formula")
- Something that's NOT canon but you don't want to re-derive
  every session

`MEMORY.md` is the index; the actual content lives in
`memory/<topic>.md`.

## When to invoke

- "Remember this"
- "Save that to memory"
- "Promote this to memory"
- "This is the formula — keep it"
- End-of-session when something stabilized worth keeping
- Periodically during brainstorms when an observation crystallizes
- When a chat exchange produces a craft pattern you don't want
  to lose

## Process

### Step 1 — Identify the substance

- **What stabilized** — the observation, pattern, or agreement.
  Specific, not general. Not "we should write better dialogue";
  yes "Clay's voice cracks at the punchline — that's the
  pressure release".
- **Topic / slug** — what to name the file. Short, kebab-case.
- **Why it's worth keeping** — what bites if we re-derive it
  next session.

### Step 2 — Read context

- `MEMORY.md` (the current index)
- `memory/` (existing entries; are any related / duplicative?)
- The relevant canon files (does this belong in canon instead?)

### Step 3 — Decide: memory or canon?

- **Canon (`bible/`, `characters/`, `voice/`)** — declarative
  facts about the world or the work
- **Decisions (`ledgers/decisions.md`)** — rulings about the
  project's process or content
- **Memory (`memory/`)** — observations, patterns, methods,
  craft insights, things between "canon" and "ephemeral"

If the substance is canon, route to `/promote` instead.
If it's a project decision, route to `ledgers/decisions.md`.
If it's a working-memory pattern that benefits across sessions
without being a hard rule, this is the right destination.

### Step 4 — Author the memory file

Path: `memory/<topic>.md`.

Recommended shape:

```markdown
# <Title>

<short topic phrase>

---

## What this is

<one paragraph: the substance>

## Why it matters

<one paragraph: what bites if we lose this>

## How to use it

<one paragraph: when this applies, what to do with it>

## Source / context

- Surfaced: <date / session>
- From: <where it stabilized — chat, brainstorm, draft pass, etc.>
- Related: <cross-link to bible/, characters/, ledgers/ entries>

## Status

<active | superseded by <link> | retired on <date>>
```

Keep tight. Memory files are reference, not narrative. One screen
or less; prose is the antithesis of useful memory.

### Step 5 — Update MEMORY.md index

Add an entry under the appropriate category (voice, structure,
craft, canon, process). Format:

```markdown
- [<Title>](memory/<topic>.md) — <one-line summary>
```

If the category section doesn't exist in MEMORY.md, add it.

### Step 6 — Surface

Report:
- Memory written: `memory/<topic>.md`
- Indexed under: <category>
- Cross-references: <any links flagged>
- Replaces / retires: <if any existing memory is superseded>

## Behavior contract

- **Don't promote to memory what belongs in canon.** Memory is
  the *between* layer; don't use it as a dumping ground.
- **Don't promote what's not yet stable.** A craft pattern needs
  to hold across at least one session-pair to earn memory status.
- **Keep it tight.** Long memory files defeat their purpose —
  they're harder to skim than the original chat would have been.
- **Index everything.** A memory file not in MEMORY.md is
  invisible.
- **Cross-reference.** Memory connects to other files; orphan
  memories rot.

## What you must NOT do

- **Don't promote without explicit user nod.** Even when the
  pattern seems valuable.
- **Don't duplicate.** If an existing memory captures the same
  substance, update it (with a new validation date), don't
  create a parallel.
- **Don't bloat MEMORY.md.** Indices are scannable; long indices
  defeat scanning.
- **Don't auto-retire memories.** Old memories can be wrong, but
  retiring them is the writer's call.

## Edge cases

- **Topic spans multiple categories.** Pick the primary
  category for the index entry; mention the cross-category nature
  in the memory file.
- **Memory contradicts existing memory.** Surface both; either
  reconcile or retire the older one. Don't shrug; this is
  important.
- **Memory candidates pile up across a session.** Promote them
  one at a time — each gets its own confirmation. Don't batch.
- **Substance is project-specific but kit-universal.** Surface
  whether it might belong in the `domain-writer` Element's
  content/ rather than this project's memory/. (E.g., "this
  craft pattern would help every project" → it's a kit
  improvement, not a per-project memory.)

## What "done" looks like

- `memory/<topic>.md` written
- `MEMORY.md` indexed
- Cross-references surfaced
- One-line summary to writer

## Related

- `MEMORY.md` — the index
- `memory/` — entries
- `/promote` — canon promotion (different destination)
- `ledgers/decisions.md` — project rulings (different destination)
- `/load-session` — reads `MEMORY.md` at session start
