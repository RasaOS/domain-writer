#!/usr/bin/env bash
# auto-context.sh — toggle and execute writing-domain session
# lifecycle hooks.
#
# auto-context is a session-lifecycle pattern for writing projects
# built on top of /load-session and /save-session:
#   - SessionStart hook emits JSON injecting a context-load reminder
#     into the AI's session-start context, plus a minimal state
#     summary (mode, latest manuscript file, open-question count).
#   - SessionEnd hook captures session state to SAVED.md at project
#     root (pure script — no AI involvement).
#
# Subcommands:
#   on       Install both hooks into .claude/settings.local.json
#   off      Remove both hooks
#   status   Report whether the hooks are installed
#   load     What the SessionStart hook calls — emits context JSON
#   save     What the SessionEnd hook calls — writes SAVED.md

set -euo pipefail

# Hooks the on/off toggle installs.
declare -a AUTO_CONTEXT_HOOKS=(
  "SessionStart|bash .claude/skills/auto-context/auto-context.sh load"
  "SessionEnd|bash .claude/skills/auto-context/auto-context.sh save"
)

# Default target for hook installation — per-user (gitignored).
AUTO_CONTEXT_TARGET=".claude/settings.local.json"

usage() {
  cat <<'EOF'
auto-context.sh — toggle and execute the writing-domain session lifecycle hooks.

USAGE:
  auto-context.sh on
      Install SessionStart + SessionEnd hooks into
      .claude/settings.local.json. After installation, the next
      session will see auto-context active.

  auto-context.sh off
      Remove both hooks.

  auto-context.sh status
      Report whether the hooks are installed.

  auto-context.sh load
      Emit JSON to stdout for the SessionStart hook — injects a
      project-state summary + reminder to invoke /load-session for
      a full briefing. Called automatically by the hook.

  auto-context.sh save
      Write SAVED.md at project root with current session state.
      Called automatically by the SessionEnd hook. No-op if no
      meaningful session activity is detectable.

EXIT CODES:
  0  success
  1  operational error
  2  usage error
EOF
}

# Resolve project root (assumes git repo; required by all subcommands).
project_root() {
  local top
  top="$(git rev-parse --show-toplevel 2>/dev/null)" || {
    echo "error: not inside a git repo" >&2
    return 1
  }
  ( cd -P "$top" 2>/dev/null && pwd -P )
}

# Check if a hook is present in settings.local.json.
# Args: <event-name> <command-string>
hook_installed() {
  local root event command settings
  root="$(project_root)" || return 1
  event="$1"
  command="$2"
  settings="$root/$AUTO_CONTEXT_TARGET"

  [[ -f "$settings" ]] || return 1

  python3 - "$settings" "$event" "$command" <<'PYEOF' >/dev/null 2>&1
import json, sys
path, event, cmd = sys.argv[1], sys.argv[2], sys.argv[3]
try:
    s = json.load(open(path))
except (OSError, json.JSONDecodeError):
    sys.exit(1)
hooks = s.get('hooks', {}).get(event, [])
for h in hooks:
    matchers = h.get('hooks', [])
    for m in matchers:
        if m.get('type') == 'command' and m.get('command') == cmd:
            sys.exit(0)
sys.exit(1)
PYEOF
}

# Install one hook into settings.local.json.
hook_install() {
  local root event command settings
  root="$(project_root)" || return 1
  event="$1"
  command="$2"
  settings="$root/$AUTO_CONTEXT_TARGET"

  mkdir -p "$(dirname "$settings")"
  [[ -f "$settings" ]] || echo '{}' > "$settings"

  python3 - "$settings" "$event" "$command" <<'PYEOF'
import json, sys
path, event, cmd = sys.argv[1], sys.argv[2], sys.argv[3]
try:
    s = json.load(open(path))
except json.JSONDecodeError:
    print(f"error: {path} is malformed JSON", file=sys.stderr)
    sys.exit(1)

s.setdefault('hooks', {})
s['hooks'].setdefault(event, [])
# Don't duplicate
for h in s['hooks'][event]:
    for m in h.get('hooks', []):
        if m.get('type') == 'command' and m.get('command') == cmd:
            sys.exit(0)
s['hooks'][event].append({
    'hooks': [{'type': 'command', 'command': cmd}]
})
with open(path, 'w') as f:
    json.dump(s, f, indent=2)
    f.write('\n')
PYEOF
}

# Remove one hook from settings.local.json.
hook_remove() {
  local root event command settings
  root="$(project_root)" || return 1
  event="$1"
  command="$2"
  settings="$root/$AUTO_CONTEXT_TARGET"

  [[ -f "$settings" ]] || return 0

  python3 - "$settings" "$event" "$command" <<'PYEOF'
import json, sys
path, event, cmd = sys.argv[1], sys.argv[2], sys.argv[3]
try:
    s = json.load(open(path))
except json.JSONDecodeError:
    print(f"error: {path} is malformed JSON", file=sys.stderr)
    sys.exit(1)

if event not in s.get('hooks', {}):
    sys.exit(0)

filtered = []
for h in s['hooks'][event]:
    keep_matchers = []
    for m in h.get('hooks', []):
        if not (m.get('type') == 'command' and m.get('command') == cmd):
            keep_matchers.append(m)
    if keep_matchers:
        h['hooks'] = keep_matchers
        filtered.append(h)
s['hooks'][event] = filtered

if not s['hooks'][event]:
    del s['hooks'][event]
if not s['hooks']:
    del s['hooks']

with open(path, 'w') as f:
    json.dump(s, f, indent=2)
    f.write('\n')
PYEOF
}

# ---------- Subcommand: on ----------
cmd_on() {
  local installed=0 total=${#AUTO_CONTEXT_HOOKS[@]}
  for entry in "${AUTO_CONTEXT_HOOKS[@]}"; do
    local event="${entry%%|*}"
    local command="${entry#*|}"
    hook_install "$event" "$command"
    installed=$((installed + 1))
  done
  echo "auto-context ON ($installed/$total hooks installed)"
}

# ---------- Subcommand: off ----------
cmd_off() {
  local removed=0 total=${#AUTO_CONTEXT_HOOKS[@]}
  for entry in "${AUTO_CONTEXT_HOOKS[@]}"; do
    local event="${entry%%|*}"
    local command="${entry#*|}"
    hook_remove "$event" "$command"
    removed=$((removed + 1))
  done
  echo "auto-context OFF ($removed/$total hooks removed)"
}

# ---------- Subcommand: status ----------
cmd_status() {
  local found=0 total=${#AUTO_CONTEXT_HOOKS[@]}
  for entry in "${AUTO_CONTEXT_HOOKS[@]}"; do
    local event="${entry%%|*}"
    local command="${entry#*|}"
    if hook_installed "$event" "$command"; then
      found=$((found + 1))
    fi
  done

  if [[ "$found" -eq "$total" ]]; then
    echo "auto-context ON ($found/$total)"
  elif [[ "$found" -eq 0 ]]; then
    echo "auto-context OFF ($found/$total)"
  else
    echo "auto-context PARTIAL ($found/$total) — re-run 'on' or 'off' to normalize"
  fi
}

# ---------- Subcommand: load ----------
# Called by SessionStart hook. Emits JSON to stdout.
cmd_load() {
  local root
  root="$(project_root)" || exit 1

  # Compute a minimal state summary — fast, fail-quiet.
  local latest_ms="(none)"
  local open_q_count=0
  local rasa_lock="$root/.claude/rasa.lock.json"
  local domain="(unknown)"

  if [[ -d "$root/manuscript" ]]; then
    latest_ms="$(find "$root/manuscript" -type f -name '*.md' -print 2>/dev/null \
      | head -200 \
      | xargs -I{} stat -f "%m %N" {} 2>/dev/null \
      | sort -rn \
      | head -1 \
      | cut -d' ' -f2- \
      | sed "s|$root/||")"
    [[ -z "$latest_ms" ]] && latest_ms="(none)"
  fi

  if [[ -f "$root/ledgers/open-questions.md" ]]; then
    open_q_count="$(grep -c '^### ' "$root/ledgers/open-questions.md" 2>/dev/null || echo 0)"
  fi

  if [[ -f "$rasa_lock" ]]; then
    domain="$(python3 -c "import json; print(json.load(open('$rasa_lock')).get('element',{}).get('name','?'))" 2>/dev/null || echo "(unknown)")"
  fi

  # Emit the SessionStart JSON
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

# ---------- Subcommand: save ----------
# Called by SessionEnd hook. Writes SAVED.md at project root.
# Pure script — no AI involvement; captures git-detected activity
# and the most recent ledger / manuscript activity.
cmd_save() {
  local root
  root="$(project_root)" || exit 1
  local saved="$root/SAVED.md"
  local today
  today="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

  # Detect changed files this session — best-effort via git
  local changed=""
  if changed="$(git -C "$root" status --short 2>/dev/null)"; then
    :
  else
    changed=""
  fi

  # No-op if nothing changed
  if [[ -z "$changed" ]]; then
    exit 0
  fi

  # Identify categories
  local ms_changes="$(echo "$changed" | grep -E '^.. manuscript/' || true)"
  local ledger_changes="$(echo "$changed" | grep -E '^.. ledgers/' || true)"
  local bible_changes="$(echo "$changed" | grep -E '^.. (bible|characters)/' || true)"
  local voice_changes="$(echo "$changed" | grep -E '^.. voice/' || true)"
  local other_changes="$(echo "$changed" | grep -vE '^.. (manuscript|ledgers|bible|characters|voice)/' || true)"

  # Write SAVED.md
  {
    echo "# SAVED — $today"
    echo ""
    echo "> Auto-saved by SessionEnd hook. Resume context for the next session."
    echo "> Run /load-session at session start; this file informs the briefing."
    echo ""
    echo "## Files changed this session"
    echo ""
    if [[ -n "$ms_changes" ]]; then
      echo "**Manuscript:**"
      echo "$ms_changes" | sed 's/^/  /'
      echo ""
    fi
    if [[ -n "$ledger_changes" ]]; then
      echo "**Ledgers:**"
      echo "$ledger_changes" | sed 's/^/  /'
      echo ""
    fi
    if [[ -n "$bible_changes" ]]; then
      echo "**Bible / characters:**"
      echo "$bible_changes" | sed 's/^/  /'
      echo ""
    fi
    if [[ -n "$voice_changes" ]]; then
      echo "**Voice:**"
      echo "$voice_changes" | sed 's/^/  /'
      echo ""
    fi
    if [[ -n "$other_changes" ]]; then
      echo "**Other:**"
      echo "$other_changes" | sed 's/^/  /'
      echo ""
    fi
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

# ---------- Dispatch ----------
main() {
  local cmd="${1:-}"
  case "$cmd" in
    on)     cmd_on ;;
    off)    cmd_off ;;
    status) cmd_status ;;
    load)   cmd_load ;;
    save)   cmd_save ;;
    -h|--help|help|"") usage ;;
    *) echo "unknown subcommand: $cmd" >&2; usage; exit 2 ;;
  esac
}

main "$@"
