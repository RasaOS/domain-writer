---
name: load-session
description: Bootstrap a writing session by loading the project's current state. Reads MEMORY.md, recent ledger entries (scene-state, decisions, open-questions), the next unfinished beats, and the most recent manuscript file. Produces a session-start briefing — "where you were, what's open, what's next." Run this at the start of every session. Without it, every session begins cold and you re-explain context that's already on disk.
---

# /load-session — Bootstrap a writing session

Claude sessions are stateless. Without bootstrap, every session starts
from zero — you re-explain where you were, what you decided last
time, what's open. This skill loads the project's current state and
produces a briefing.

## When to invoke

- **Every session start.** Manual the first few times; automate with
  `/auto-context on` once you trust it.
- After a long break (days+) from the project
- Mid-session if you've lost the thread

## Process

### Step 1 — Confirm project shape

Read `.claude/rasa.lock.json` to confirm `rasa.domain.writer` is
installed. If a different Element is installed (or none), surface
and stop — wrong project for this skill.

### Step 2 — Load context in priority order

In parallel:

1. **`MEMORY.md`** + recent files in `memory/` (the persistent-memory
   index + actual notes)
2. **`plot/spine.md`** (the top-level arc — re-anchor)
3. **`plot/structure.md`** (the units; current status per unit)
4. **`plot/beats.md`** (beats by unit; find the next unfinished)
5. **`ledgers/scene-state.md`** — read the most recent N entries
   (last ~5 scenes)
6. **`ledgers/decisions.md`** — read recent decisions (last ~10)
7. **`ledgers/open-questions.md`** — current open list
8. **`ledgers/foreshadow.md`** — current open + orphan chains
9. **`voice/style-guide.md`** + **`voice/pov.md`** (the voice gates)
10. **Most recent manuscript file** — list `manuscript/` recursively,
    sort by mtime, read the top one (its end)

### Step 3 — Compute the briefing

Synthesize into a structured output:

```
session-start briefing — <project name>
last-touched: <most recent manuscript file>, mtime <date>

state:
  units drafted:  N of M
  beats drafted:  K of L
  open questions: J  (recent: <top 3 one-liners>)
  open foreshadows: I  (orphans: O)
  characters needing voice benchmarks: <list>

last 3 decisions:
  - <date>: <decision summary>
  - …

what we were thinking (from memory/):
  - <link>: <one-line summary>
  - …

what's next:
  current unit: <name> — <unit summary one-line>
  next unfinished beat: <Beat N: title>
    POV: <character>
    where: <location>
    when: <date>
    summary: <one line>

recommended next move:
  <one of:
    "Draft Beat N — invoke /draft-scene with that beat"
    "Resolve open question X first — invoke /promote on it"
    "Voice benchmark missing for character Y — validate one"
    "Continuity audit overdue — invoke /audit-continuity on the
     last arc"
  >
```

### Step 4 — Surface the briefing

Return the briefing in chat (not to a file). It's session-local
context, not project canon.

## Behavior contract

- **Read-only.** Loads state; does not modify ledgers, bible, or
  manuscript.
- **Fast.** All reads in parallel; should land in seconds.
- **Honest.** If a ledger is empty or stale, say so. Don't paper
  over silence with synthetic content.
- **Structured.** The briefing is consumable at a glance; not prose.

## What you must NOT do

- **Don't draft prose during this skill.** This is bootstrap, not
  drafting. Even if the recommended next move is "draft Beat N",
  don't start drafting — return the briefing, let the writer call
  `/draft-scene`.
- **Don't auto-update ledgers** based on what you find. If you
  surface a gap (e.g., a character with no benchmark), surface it,
  don't fix silently.
- **Don't read all of every file.** Recent entries from ledgers;
  the next-unfinished beat; the END of the most recent manuscript
  file (not the whole thing).
- **Don't speculate.** The briefing reports what's in the project;
  not what should be in the project.

## Edge cases

- **Fresh install (everything empty).** Report it: "this looks
  like a new install; bible/, plot/, ledgers/ are all template-
  state. Suggested first move: fill `plot/spine.md` with the
  story premise."
- **Wrong Element installed.** Surface the rasa.lock.json contents;
  stop.
- **Multiple manuscript files modified at same mtime.** List the
  candidates; ask which one was the focus.
- **Ledgers and manuscript out of sync.** Flag it: "manuscript has
  N more recent scenes than the ledgers reflect — `/scene-state`
  and `/knowledge-update` may have been skipped."

## What "done" looks like

- A briefing rendered in chat
- All major dimensions covered (state, open questions, recent
  decisions, what's next, recommendation)
- Writer knows what to do next without further searching

## Related

- `/save-session` — the closing bookend; captures state for the
  next `/load-session`
- `/auto-context on` — installs a SessionStart hook that auto-runs
  this skill at the start of every Claude Code session
- `/where-am-i` — broader project-health snapshot (scope: whole
  project, not session-resume)
