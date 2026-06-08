---
name: save-session
description: Capture end-of-session state so the next session can resume cleanly. Writes a SAVED.md at project root (and optionally archives to memory/sessions/). Captures what was worked on, what's open, what to start with next time, and any uncommitted manuscript changes that need attention. Run at the end of every meaningful session, or let `/auto-context on` fire it automatically.
---

# /save-session — Capture end-of-session state

The closing bookend to `/load-session`. Without this, the state on
disk is current only for what was explicitly saved (ledger updates,
bible edits, manuscript files); the *thinking* of the session — what
you discussed, what you decided was next, what was almost-decided —
gets lost.

## When to invoke

- **End of any meaningful session.** Manual; or automated via
  `/auto-context on` (which installs a SessionEnd hook).
- Before stepping away for the day
- Before a context compaction (so the state survives the compact)
- Before a known-disruptive move (refactor, big revision, branch)

## Process

### Step 1 — Inventory the session

Look at what changed this session:

- **Files modified** (use `git status` and `git diff --stat`)
- **Scenes drafted** (any new files in `manuscript/`?)
- **Ledger updates** (any new entries in `ledgers/`?)
- **Canon decisions** (any new entries in `bible/`, `characters/`,
  `ledgers/decisions.md`?)
- **Open questions surfaced** (anything new in
  `ledgers/open-questions.md`?)

Don't read the full files — `git diff --stat` and `git log
--name-only HEAD..` (or working-tree diffs) give the signal.

### Step 2 — Capture the thinking

Some of the session isn't on disk yet:
- Decisions made in conversation that haven't been written into
  `ledgers/decisions.md`
- Drafts almost-written but not committed
- Threads not yet pulled — ideas surfaced but parked
- Methodological observations worth keeping (memory candidates)

Either ask the writer for a one-paragraph summary, OR
auto-generate from the conversation context and let the writer
edit.

### Step 3 — Write SAVED.md

Path: `<project-root>/SAVED.md`. Replaces (not appends to) any
existing SAVED.md.

Recommended shape:

```markdown
# SAVED — <date / time>

> Resume context for the next session. Run /load-session at session
> start; this file informs the briefing.

## Thread
<one-paragraph summary of what this session was about>

## What we did
- <action / decision / draft 1>
- <…>

## What we worked out
- <stable conclusion / craft pattern / canon decision 1>
- <…>

## What's open
- <unresolved thread 1>
- <…>

## Threads not yet pulled
- <idea surfaced but not chased>
- <…>

## References
- <files touched, beats drafted, ledgers updated>

## Next session should start with
- <one specific action — e.g., "draft Beat 4 in Episode 2", "decide
  the question about X in open-questions.md">
```

### Step 4 — Optional archive

If the user wants persistent session history (not just the most
recent), copy to `memory/sessions/<date>-<slug>.md` as well. This
is opt-in — most writers won't need it past the recent few.

### Step 5 — Surface uncommitted changes

If `git status` shows uncommitted manuscript or ledger changes,
surface them at the end of the save:

> "⚠ Uncommitted changes in: <files>. Consider committing before
> ending the session."

DON'T commit automatically. The writer decides what to commit.

### Step 6 — Surface promotion candidates

If anything from "What we worked out" looks like it should be
promoted to memory or canon, surface:

> "These stabilized this session — consider promoting:
>   - <observation> → `memory/<topic>.md`
>   - <decision> → `bible/<file>.md`"

DON'T auto-promote. Surface; let the writer decide.

## Behavior contract

- **Write SAVED.md fresh each session.** The file is one running
  buffer; archival history goes elsewhere.
- **Don't auto-commit.** Surface uncommitted files; don't fire
  git on the writer's behalf.
- **Don't auto-promote to canon.** Surface candidates; let the
  writer decide.
- **Be concise.** SAVED.md is a one-screen brief, not a long-form
  recap.

## Style rules

- **Terse, not narrative.** Bullets, not paragraphs.
- **Specific, not vague.** "Resolved Lamar's POV in scene 3" not
  "made progress on the POV question."
- **Action-oriented.** Each "What's open" entry should imply a
  next move.

## What you must NOT do

- **Don't drown SAVED.md in the session's full chat history.** A
  page max.
- **Don't paste prose.** SAVED.md is the *state*, not the work.
- **Don't reference chat-only artifacts** the next session can't
  see (e.g., "as we discussed earlier"). Capture the substance.

## Edge cases

- **Trivial session (no real work).** Skip; don't write a stub
  SAVED.md. The previous SAVED.md remains current.
- **Multi-day session split by sleep.** Fine; SAVED.md updates
  each save without distinguishing day breaks.
- **Two parallel sessions on same project.** Last-write-wins on
  SAVED.md. Risk of clobber — surface this if detected (two
  recent SAVED.md edits in different sessions).

## What "done" looks like

- SAVED.md updated with current session state
- Uncommitted-changes warning if applicable
- Promotion candidates surfaced if any
- One-line summary to user: "saved session at <time>; <N> open
  items for next session"

## Related

- `/load-session` — reads SAVED.md (among other things) at session
  start
- `/auto-context on` — installs a SessionEnd hook that fires this
  automatically
- `/memory-promote` (future) — promotes a session observation to
  `memory/`
