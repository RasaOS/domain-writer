---
name: auto-context
description: Opt-in SessionStart and SessionEnd hooks for writing projects. When on, every session starts with a short project-state summary and a reminder to run /load-session, and ends by writing SAVED.md (so /save-session's state is captured even when nobody invoked it). Registers the hooks through rasa.core (`.rasa/bin/rasa new hook`), never by writing .claude/settings*.json itself. Subcommands `on`, `off`, `status`. Triggered by "/auto-context on", "turn on auto-context", "auto bootstrap my writing sessions", "/auto-context status". Writes durable files (two hook scripts under .rasa/local/hooks/ and their runtime registrations) only after the user says yes.
---

# /auto-context — Opt-in session-lifecycle hooks

Skills need to be invoked. Hooks fire on their own. This skill turns
`/load-session` (at start) and `/save-session` (at end) into hooks, so
nobody has to remember them. It is **opt-in**: nothing is registered at
install, and `on` asks before it writes anything.

Hooks belong to rasa.core (`.rasa/rules/hook-rules.md`): every hook is a
script under `.rasa/local/hooks/`, scaffolded and registered for Claude
Code and Codex by `.rasa/bin/rasa new hook`. This skill goes through that
path. It never edits `.claude/settings.json`, `.claude/settings.local.json`
or `.codex/hooks.json` itself.

**Script split:** partial. `auto-context.sh` next to this file holds the
hook bodies (`load`, `save`), the read-only `status`, and `on`/`off`, which
call `.rasa/bin/rasa new hook` and edit only the two hook scripts this
skill owns. Judgment stays here: whether to turn it on at all.

## When to invoke

- "Turn on auto-context" / "/auto-context on"
- "/auto-context off" / "/auto-context status"
- After `/load-session` and `/save-session` are working the way the
  writer wants. Don't automate something that doesn't work yet.

## The two hooks

| Event | Hook script (project) | Calls | Does |
|---|---|---|---|
| `SessionStart` | `.rasa/local/hooks/auto-context-load` | `auto-context.sh load` | Emits JSON context: domain + version from `.rasa/rasa.lock.json`, latest manuscript file, open-question count, and a reminder to run `/load-session` |
| `SessionEnd` | `.rasa/local/hooks/auto-context-save` | `auto-context.sh save` | Writes `SAVED.md` at the project root from `git status`; no-op when nothing changed |

Both hook scripts are one-line callers made from core's hook template;
the logic lives in `auto-context.sh`. They are project files, so turning
auto-context on is a project-wide change (core registers hooks in
`.claude/settings.json` and `.codex/hooks.json`, both committed). Codex
runs a project hook only after someone reviews and trusts it (`/hooks`).

## Behavior contract

- **Opt-in, and ask first.** Never run `on` unprompted. Before running
  it, say what will be written (two scripts under `.rasa/local/hooks/`,
  two entries in each runtime's hook file) and wait for a yes.
- **Registration through core only.** `on` calls `.rasa/bin/rasa new hook
  <name> --event <Event>`; this skill and its script never write a
  settings file. Without rasa.core (`.rasa/bin/rasa` missing) `on`
  refuses (exit 3).
- **Idempotent.** `on` twice changes nothing; `off` twice changes nothing.
  `off` after `on` re-enables cleanly with another `on`.
- **Both-or-neither.** The two hooks are scaffolded together and disabled
  together; `status` says ON, OFF, PARTIAL or ABSENT.
- **Writes files, never commits.** The hook scripts and `SAVED.md` land in
  the working tree for the writer to review and commit.
- **Quiet in operation.** SessionStart output is a few lines; SessionEnd
  emits nothing to chat.

## Process

1. Read the subcommand from the request: "on" / "enable" → `on`;
   "off" / "disable" → `off`; "status" / "is it on?" → `status`.
2. For `on`: run `status` first. If ABSENT or OFF, tell the writer what
   `on` writes and ask. On yes:
   ```bash
   bash .agents/skills/auto-context/auto-context.sh on
   ```
   The script runs `.rasa/bin/rasa new hook auto-context-load --event
   SessionStart` and `... auto-context-save --event SessionEnd` (skipping
   any hook already scaffolded), then replaces each scaffold's TODO line
   with its one call.
3. For `off` or `status`: run the script directly; no question needed.
   ```bash
   bash .agents/skills/auto-context/auto-context.sh off|status
   ```
4. Surface the script's output verbatim, then one line on timing: `on`
   takes effect at the next session start (this session's SessionStart
   already fired); after `off` the current session's SessionEnd runs the
   no-op.

## What NOT to do

- **Don't write `.claude/settings.json`, `.claude/settings.local.json`
  or `.codex/hooks.json`.** Not by hand, not from the script. Core owns
  those files; a hook registered around core is a hook `rasa check` and
  `rasa hooks list` cannot see.
- **Don't turn it on without asking.** Hooks change what runs on
  everyone's machine who opens this project.
- **Don't delete the registrations on `off`.** `off` makes the two
  scripts no-ops and prints the by-hand steps for a full removal; core
  has no command to unregister a project hook, and a registered entry
  whose script is missing fails loudly at every session start.
- **Don't bundle other hooks under this skill.** A new hook is its own
  `rasa new hook`.
- **Don't assume `on` is active in the session that ran it.**
  SessionStart fired before the skill did.

## Edge cases

- **`.rasa/bin/rasa` missing.** `on` refuses with exit 3 and says so;
  install rasa.core first.
- **Not in a git repo.** Every subcommand resolves the root with
  `git rev-parse`; `on`/`off`/`status` exit 1 with the reason, `load`
  and `save` exit 0 silently (a broken session hook must not block).
- **A hook script exists but is not registered** (someone removed the
  entry). `status` shows it as enabled with fewer registrations seen;
  tell the writer to remove the script and run `on` again.
- **`python3` missing.** `on`, `load` and `save` need it; surface the
  error.
- **Pair-writing.** SessionEnd assumes one writer; two sessions racing
  on `SAVED.md` clobber each other. Leave it off for shared sessions.

## Done when

- `on`: both `.rasa/local/hooks/auto-context-load` and
  `.rasa/local/hooks/auto-context-save` exist, are executable, each
  holds one `exec` of `auto-context.sh`, and `.rasa/bin/rasa hooks list`
  shows both for Claude Code and Codex; `status` prints `ON (2/2)`.
- `off`: both scripts end in `exit 0` under the disabled mark; `status`
  prints `OFF`; the by-hand removal steps were shown.
- `status`: one line, ON / OFF / PARTIAL / ABSENT, nothing written.
- In every case the writer saw the script's output, and nothing else
  changed on disk.
