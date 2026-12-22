#!/usr/bin/env bash
# auto-context.sh — the writing domain's opt-in session-lifecycle hooks.
#
# Two project hooks, built on /load-session and /save-session:
#   SessionStart  → `auto-context.sh load`  emits a short state summary and a
#                   reminder to run /load-session (stdout becomes model context)
#   SessionEnd    → `auto-context.sh save`  writes SAVED.md at the project root
#
# Registration is rasa.core's job. `on` scaffolds the two hook scripts with
# `.rasa/bin/rasa new hook <name> --event <Event>`, which writes
# .rasa/local/hooks/<name> and registers it for Claude Code and Codex
# (.rasa/rules/hook-rules.md). This script never writes .claude/settings*.json
# or .codex/hooks.json itself.
#
# Subcommands:
#   on       Scaffold + register both hooks through rasa.core (idempotent)
#   off      Disable both hooks (scripts become no-ops); says how to unregister
#   status   ON / OFF / PARTIAL / ABSENT, read-only
#   load     What the SessionStart hook calls — emits context JSON
#   save     What the SessionEnd hook calls — writes SAVED.md
#
# Exit: 0 ok · 1 operational error · 2 usage error · 3 refused (preconditions)

set -euo pipefail

# name|event — the two hooks `on` scaffolds under .rasa/local/hooks/.
declare -a AUTO_CONTEXT_HOOKS=(
  "auto-context-load|SessionStart"
  "auto-context-save|SessionEnd"
)
HOOKS_DIR=".rasa/local/hooks"
SKILL_SCRIPT=".agents/skills/auto-context/auto-context.sh"
DISABLED_MARK="# auto-context: disabled by \`auto-context.sh off\`"

usage() {
  cat <<'USAGE'
auto-context.sh — opt-in SessionStart + SessionEnd hooks for writing projects.

USAGE:
  auto-context.sh on
      Scaffold .rasa/local/hooks/auto-context-load (SessionStart) and
      .rasa/local/hooks/auto-context-save (SessionEnd) through
      `.rasa/bin/rasa new hook`, which also registers them for Claude Code
      and Codex. Idempotent. Needs rasa.core installed (.rasa/bin/rasa).

  auto-context.sh off
      Turn both hook scripts into no-ops (they stay registered, run and
      exit 0). Prints how to remove the registration by hand.

  auto-context.sh status
      Report ON (both scaffolded and enabled), OFF (both disabled),
      PARTIAL, or ABSENT (never turned on). Read-only.

  auto-context.sh load
      SessionStart body: emit JSON with a project-state summary and a
      reminder to invoke /load-session.

  auto-context.sh save
      SessionEnd body: write SAVED.md at the project root. No-op when
      git shows nothing changed.

EXIT CODES:
  0 ok · 1 operational error · 2 usage error · 3 refused (preconditions)
USAGE
}

project_root() {
  local top
  top="$(git rev-parse --show-toplevel 2>/dev/null)" || {
    echo "error: not inside a git repo" >&2
    return 1
  }
  ( cd -P "$top" 2>/dev/null && pwd -P )
}

hook_path() { echo "$1/$HOOKS_DIR/$2"; }

hook_state() {  # <root> <name> → absent | disabled | enabled
  local p; p="$(hook_path "$1" "$2")"
  [[ -f "$p" ]] || { echo absent; return; }
  grep -qF "$DISABLED_MARK" "$p" && { echo disabled; return; }
  echo enabled
}

# ---------- on ----------
cmd_on() {
  local root rasa
  root="$(project_root)" || exit 1
  rasa="$root/.rasa/bin/rasa"
  if [[ ! -x "$rasa" ]]; then
    echo "refused: rasa.core is not installed here ($rasa missing) — hooks are registered through it" >&2
    exit 3
  fi
  local done=0 total=${#AUTO_CONTEXT_HOOKS[@]}
  for entry in "${AUTO_CONTEXT_HOOKS[@]}"; do
    local name="${entry%%|*}" event="${entry#*|}"
    local sub="${name##*-}"   # load | save
    local path; path="$(hook_path "$root" "$name")"
    case "$(hook_state "$root" "$name")" in
      enabled)  echo "$name: already on"; done=$((done + 1)); continue ;;
      disabled) : ;;  # re-enable below; registration from the first `on` stands
      absent)   ( cd "$root" && "$rasa" new hook "$name" --event "$event" ) || exit 1 ;;
    esac
    # The hook file holds one call; the logic stays here (.rasa/rules/hook-rules.md).
    python3 - "$path" "$SKILL_SCRIPT" "$sub" "$event" "$name" <<'PYEOF'
import re, sys
path, script, sub, event, name = sys.argv[1:6]
text = open(path, encoding="utf-8").read()
call = f'exec "{script}" {sub}\n'
if "auto-context: disabled" in text:
    # `off` rewrote this file; restore the one-call body on the template's head.
    head = text.split("# auto-context: disabled", 1)[0]
    text = head.rstrip("\n") + "\n\n" + call
elif "# TODO: call a script" in text:
    text = re.sub(r"# TODO: call a script[^\n]*\n?", call, text, count=1)
    text = text.replace("TODO one-line purpose.", f"writing-domain auto-context ({sub}).", 1)
elif call not in text:
    text = text.rstrip("\n") + "\n" + call
open(path, "w", encoding="utf-8").write(text)
PYEOF
    chmod +x "$path"
    echo "$name: on ($event → $path)"
    done=$((done + 1))
  done
  echo "auto-context ON ($done/$total). Takes effect at the next session start. Codex users: review + trust the hooks with /hooks."
}

# ---------- off ----------
cmd_off() {
  local root; root="$(project_root)" || exit 1
  local n=0 total=${#AUTO_CONTEXT_HOOKS[@]}
  for entry in "${AUTO_CONTEXT_HOOKS[@]}"; do
    local name="${entry%%|*}" event="${entry#*|}"
    local path; path="$(hook_path "$root" "$name")"
    case "$(hook_state "$root" "$name")" in
      absent)   echo "$name: not installed" ;;
      disabled) echo "$name: already off"; n=$((n + 1)) ;;
      enabled)
        # Keep the template head (shebang, comment, set -euo pipefail, cd); drop the call.
        python3 - "$path" "$DISABLED_MARK" <<'PYEOF'
import sys
path, mark = sys.argv[1], sys.argv[2]
lines = open(path, encoding="utf-8").read().split("\n")
keep = [l for l in lines if not l.startswith("exec ")]
body = "\n".join(keep).rstrip("\n") + "\n\n" + mark + "\nexit 0\n"
open(path, "w", encoding="utf-8").write(body)
PYEOF
        echo "$name: off ($path now exits 0)"; n=$((n + 1)) ;;
    esac
  done
  echo "auto-context OFF ($n/$total). The hooks stay registered as no-ops; to remove them fully, delete"
  echo "  .rasa/local/hooks/auto-context-load and .rasa/local/hooks/auto-context-save and take their two"
  echo "  entries out of .claude/settings.json and .codex/hooks.json by hand (\`.rasa/bin/rasa hooks list\` shows them)."
}

# ---------- status ----------
cmd_status() {
  local root; root="$(project_root)" || exit 1
  local enabled=0 disabled=0 absent=0 total=${#AUTO_CONTEXT_HOOKS[@]}
  for entry in "${AUTO_CONTEXT_HOOKS[@]}"; do
    local name="${entry%%|*}"
    case "$(hook_state "$root" "$name")" in
      enabled)  enabled=$((enabled + 1)) ;;
      disabled) disabled=$((disabled + 1)) ;;
      absent)   absent=$((absent + 1)) ;;
    esac
  done
  local registered=""
  if [[ -x "$root/.rasa/bin/rasa" ]]; then
    registered="$( (cd "$root" && "$root/.rasa/bin/rasa" hooks list 2>/dev/null | grep -c 'auto-context-') || true)"
  fi
  if   [[ "$enabled" -eq "$total" ]]; then echo "auto-context ON ($enabled/$total enabled; registrations seen: ${registered:-?})"
  elif [[ "$absent"  -eq "$total" ]]; then echo "auto-context ABSENT (never turned on; \`on\` scaffolds and registers)"
  elif [[ "$disabled" -eq "$total" ]]; then echo "auto-context OFF ($disabled/$total disabled, still registered as no-ops)"
  else echo "auto-context PARTIAL (enabled $enabled, disabled $disabled, absent $absent of $total) — run \`on\` or \`off\` to normalize"
  fi
}

# ---------- load (SessionStart body) ----------
cmd_load() {
  local root; root="$(project_root)" || exit 0   # a broken SessionStart hook exits 0, quietly
  local latest_ms="(none)" open_q_count=0 domain="(unknown)"
  local rasa_lock="$root/.rasa/rasa.lock.json"

  if [[ -d "$root/manuscript" ]]; then
    latest_ms="$(find "$root/manuscript" -type f -name '*.md' -print 2>/dev/null \
      | head -200 | xargs -I{} stat -f "%m %N" {} 2>/dev/null | sort -rn | head -1 \
      | cut -d' ' -f2- | sed "s|$root/||")"
    [[ -z "$latest_ms" ]] && latest_ms="(none)"
  fi
  if [[ -f "$root/ledgers/open-questions.md" ]]; then
    open_q_count="$(grep -c '^### ' "$root/ledgers/open-questions.md" 2>/dev/null || echo 0)"
  fi
  if [[ -f "$rasa_lock" ]]; then
    # lock_version 2: {"elements": [{"name": ..., "kind": "domain", "version": ...}, ...]}
    domain="$(python3 - "$rasa_lock" <<'PYEOF' 2>/dev/null || echo "(unknown)"
import json, sys
lock = json.load(open(sys.argv[1]))
doms = [e for e in lock.get("elements", []) if e.get("kind") == "domain"]
print(" ".join(f"{e.get('name','?')} {e.get('version','')}".strip() for e in doms) or "(no domain)")
PYEOF
)"
  fi

  python3 - "$domain" "$latest_ms" "$open_q_count" <<'PYEOF'
import json, sys
domain, latest_ms, open_q = sys.argv[1], sys.argv[2], sys.argv[3]
msg = (
    f"writing-domain session-context auto-load (domain: {domain}).\n"
    f"  latest manuscript file: {latest_ms}\n"
    f"  open questions (ledgers/open-questions.md): {open_q}\n"
    f"\n"
    f"For the full session briefing, invoke /load-session. It reads MEMORY.md, "
    f"recent ledger entries, current beats, and produces a structured "
    f"resume-here briefing. Without it, this session starts with only "
    f"this minimal summary."
)
print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": msg}}))
PYEOF
}

# ---------- save (SessionEnd body) ----------
# Pure script, no AI: records git-detected activity to SAVED.md at the root.
cmd_save() {
  local root; root="$(project_root)" || exit 0
  local saved="$root/SAVED.md" today changed
  today="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  changed="$(git -C "$root" status --short 2>/dev/null || true)"
  [[ -z "$changed" ]] && exit 0

  local ms_changes ledger_changes bible_changes voice_changes other_changes
  ms_changes="$(echo "$changed" | grep -E '^.. manuscript/' || true)"
  ledger_changes="$(echo "$changed" | grep -E '^.. ledgers/' || true)"
  bible_changes="$(echo "$changed" | grep -E '^.. (bible|characters)/' || true)"
  voice_changes="$(echo "$changed" | grep -E '^.. voice/' || true)"
  other_changes="$(echo "$changed" | grep -vE '^.. (manuscript|ledgers|bible|characters|voice)/' || true)"

  {
    echo "# SAVED — $today"
    echo ""
    echo "> Auto-saved by the SessionEnd hook. Resume context for the next session."
    echo "> Run /load-session at session start; this file informs the briefing."
    echo ""
    echo "## Files changed this session"
    echo ""
    [[ -n "$ms_changes" ]]     && { echo "**Manuscript:**";         echo "$ms_changes"     | sed 's/^/  /'; echo ""; }
    [[ -n "$ledger_changes" ]] && { echo "**Ledgers:**";            echo "$ledger_changes" | sed 's/^/  /'; echo ""; }
    [[ -n "$bible_changes" ]]  && { echo "**Bible / characters:**"; echo "$bible_changes"  | sed 's/^/  /'; echo ""; }
    [[ -n "$voice_changes" ]]  && { echo "**Voice:**";              echo "$voice_changes"  | sed 's/^/  /'; echo ""; }
    [[ -n "$other_changes" ]]  && { echo "**Other:**";              echo "$other_changes"  | sed 's/^/  /'; echo ""; }
    echo "## Next session"
    echo ""
    echo "- Invoke \`/load-session\` to bootstrap context"
    echo "- Review uncommitted changes above before drafting forward"
    if [[ -n "$ms_changes" || -n "$ledger_changes" ]]; then
      echo "- Consider committing manuscript / ledger changes if not already done"
    fi
    echo ""
    echo "_For a richer save (thread summary, threads-not-pulled, etc.),"
    echo "invoke \`/save-session\` manually next time instead of relying on"
    echo "the auto SessionEnd._"
  } > "$saved"
}

main() {
  case "${1:-}" in
    on)     cmd_on ;;
    off)    cmd_off ;;
    status) cmd_status ;;
    load)   cmd_load ;;
    save)   cmd_save ;;
    -h|--help|help|"") usage ;;
    *) echo "unknown subcommand: $1" >&2; usage; exit 2 ;;
  esac
}

main "$@"
