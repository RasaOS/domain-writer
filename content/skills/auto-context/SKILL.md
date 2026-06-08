---
name: auto-context
description: Toggle SessionStart and SessionEnd hooks for writing projects. When ON, installs hooks that auto-load session context at start (so /load-session fires without invocation) and auto-save at end (so /save-session captures state). Subcommands: `on`, `off`, `status`. Triggered when the user wants automation — "turn on auto-context", "/auto-context on", "auto bootstrap my sessions".
---

# /auto-context — Toggle session-lifecycle hooks

Skills require invocation. Hooks fire automatically. This skill
installs hooks so `/load-session` runs at session start and
`/save-session` runs at session end, without you having to
remember.

## When to invoke

- "Turn on auto-context"
- "Auto bootstrap my writing sessions"
- "/auto-context on" / "/auto-context off" / "/auto-context status"
- After verifying `/load-session` and `/save-session` work the way
  you want (this skill makes them automatic; don't automate
  something that doesn't work yet)

## The two hooks

| Hook event   | What it calls                                    | What it does |
|--------------|--------------------------------------------------|--------------|
| `SessionStart` | `bash .claude/skills/auto-context/auto-context.sh load` | Emits JSON injecting context: project state summary + reminder to invoke `/load-session` for full briefing |
| `SessionEnd`   | `bash .claude/skills/auto-context/auto-context.sh save` | Captures a SAVED.md snapshot (delegates to `/save-session` semantics, but operationally) |

Per-user: hooks install into `.claude/settings.local.json`
(gitignored). Toggling it doesn't ripple to anyone else on the
project.

## Process

### Step 1 — Identify subcommand

User's intent:
- "on" / "turn on" / "enable" → `on`
- "off" / "turn off" / "disable" → `off`
- "status" / "is it on?" → `status`

### Step 2 — Run the subcommand

```bash
bash .claude/skills/auto-context/auto-context.sh <on|off|status>
```

Surface the script's output verbatim.

### Step 3 — Note the lifecycle

If turning ON: the SessionStart hook takes effect at the NEXT
session start (this session already started; its SessionStart
hook already fired).

If turning OFF: the SessionEnd hook for the current session
already won't run on exit; next session won't have either hook.

## Behavior contract

- **Per-user.** Hooks install to `.claude/settings.local.json`
  (gitignored). Toggling doesn't affect collaborators.
- **Idempotent.** Running `on` twice is a no-op. Same for `off`.
- **Both-or-neither.** Installs both hooks together; removes
  both together. `status` reports `ON (2/2)`, `OFF (0/2)`, or
  `PARTIAL (1/2)`.
- **Silent during normal operation.** SessionEnd writes SAVED.md
  but doesn't emit chat output. SessionStart injects context
  silently — the next session sees it as if you'd loaded
  context manually.

## What you must NOT do

- **Don't manually edit `settings.local.json` for these hooks.**
  The toggle handles idempotency.
- **Don't enable in a session and assume it's immediately
  active.** SessionStart fired before this skill ran.
- **Don't install team-wide by default.** Per-user is correct;
  collaborators can opt in.
- **Don't bundle other hooks under this skill.** If a future
  skill needs its own hooks, it installs them independently.

## Edge cases

- **`settings.local.json` malformed.** The script refuses to
  write and surfaces the parse error.
- **`python3` missing.** The script can't toggle; surface error.
- **Not in a git repo.** Script refuses (it resolves paths via
  `git rev-parse`).
- **Already installed via another method.** `status` reports
  partial or unknown state; surface, ask user.

## When NOT to use this skill

- **Read-only sessions / one-off prompts.** Nothing to bootstrap
  or save.
- **Sessions where you're going to invoke `/load-session` and
  `/save-session` manually anyway.** Auto-context is overhead
  in that case.
- **Pair-writing sessions.** SessionEnd assumes one writer; could
  produce surprising clobber if two sessions race on SAVED.md.

## What "done" looks like for `/auto-context`

The user invokes `on` / `off` / `status`. The script does its
work. The user sees brief status output. Next session start (for
`on`) reflects the new state. Nothing else changed in chat or on
disk.
