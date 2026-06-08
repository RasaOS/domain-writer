#!/usr/bin/env bash
# manuscript-export.sh — deterministic concatenation of manuscript
# scenes into a single readable file. Called by the /manuscript-export
# skill; can also be invoked directly.
#
# Usage:
#   manuscript-export.sh [--order-from <path>] [--out <path>] \
#                        [--scope <unit-name>] [--format md|txt]
#
# Default order: plot/structure.md (unit order) + filename-alphabetical
#                within each unit dir.
# Default output: notes/manuscript-export-<date>.md

set -euo pipefail

# ---------- Defaults ----------
ORDER_FROM=""
OUT=""
SCOPE=""
FORMAT="md"

# ---------- Args ----------
while [[ $# -gt 0 ]]; do
  case "$1" in
    --order-from) ORDER_FROM="$2"; shift 2 ;;
    --out)        OUT="$2"; shift 2 ;;
    --scope)      SCOPE="$2"; shift 2 ;;
    --format)     FORMAT="$2"; shift 2 ;;
    -h|--help)
      head -15 "${BASH_SOURCE[0]}" | tail -n +2 | sed 's/^# //; s/^#//'
      exit 0
      ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done

# ---------- Project root ----------
ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || {
  echo "error: not in a git repo" >&2
  exit 1
}

cd "$ROOT"

# ---------- Defaults that depend on root ----------
if [[ -z "$ORDER_FROM" && -f "plot/structure.md" ]]; then
  ORDER_FROM="plot/structure.md"
fi

if [[ -z "$OUT" ]]; then
  today="$(date -u +%Y-%m-%d)"
  case "$FORMAT" in
    md|txt) OUT="notes/manuscript-export-${today}.${FORMAT}" ;;
    *) echo "unknown format: $FORMAT" >&2; exit 2 ;;
  esac
fi

mkdir -p "$(dirname "$OUT")"

# ---------- Discover units and scenes ----------
declare -a SCENES=()
declare -a UNIT_HEADERS=()

if [[ -n "$ORDER_FROM" && -f "$ORDER_FROM" ]]; then
  # Parse structure.md for unit subdirs. Look for any line referencing
  # manuscript/<dir>/. Fall back to directory order if no references.
  STRUCTURE_REFS="$(grep -oE 'manuscript/[a-zA-Z0-9_-]+/' "$ORDER_FROM" 2>/dev/null | sort -u || true)"

  if [[ -n "$STRUCTURE_REFS" ]]; then
    # Use the order in structure.md (first-occurrence order)
    declare -A SEEN
    while IFS= read -r ref; do
      [[ -z "$ref" ]] && continue
      [[ -n "${SEEN[$ref]:-}" ]] && continue
      SEEN[$ref]=1
      dir="${ref%/}"
      [[ -d "$dir" ]] || continue
      # Apply scope filter
      if [[ -n "$SCOPE" && "$dir" != *"$SCOPE"* ]]; then
        continue
      fi
      UNIT_HEADERS+=("$dir")
      while IFS= read -r f; do
        SCENES+=("$f")
      done < <(find "$dir" -maxdepth 1 -type f -name '*.md' | sort)
    done < <(grep -oE 'manuscript/[a-zA-Z0-9_-]+/' "$ORDER_FROM" 2>/dev/null)
  fi
fi

# Fallback: structure.md silent → use directory order
if [[ ${#SCENES[@]} -eq 0 ]]; then
  while IFS= read -r dir; do
    [[ -d "$dir" ]] || continue
    if [[ -n "$SCOPE" && "$dir" != *"$SCOPE"* ]]; then
      continue
    fi
    UNIT_HEADERS+=("$dir")
    while IFS= read -r f; do
      SCENES+=("$f")
    done < <(find "$dir" -maxdepth 1 -type f -name '*.md' | sort)
  done < <(find manuscript -maxdepth 1 -mindepth 1 -type d 2>/dev/null | sort)

  # If manuscript/ has scenes at top level (no unit subdirs)
  if [[ ${#SCENES[@]} -eq 0 ]]; then
    while IFS= read -r f; do
      SCENES+=("$f")
    done < <(find manuscript -maxdepth 1 -type f -name '*.md' | sort)
  fi
fi

if [[ ${#SCENES[@]} -eq 0 ]]; then
  echo "error: no scene files found in manuscript/" >&2
  exit 1
fi

# ---------- Write output ----------
{
  if [[ "$FORMAT" == "md" ]]; then
    echo "# Manuscript Export"
    echo ""
    echo "_Exported: $(date -u +%Y-%m-%dT%H:%M:%SZ)_"
    echo "_Scenes: ${#SCENES[@]}_"
    echo ""
    echo "---"
    echo ""
  fi

  current_dir=""
  for scene in "${SCENES[@]}"; do
    scene_dir="$(dirname "$scene")"
    if [[ "$scene_dir" != "$current_dir" ]]; then
      current_dir="$scene_dir"
      if [[ "$FORMAT" == "md" ]]; then
        echo ""
        echo "# Unit: $(basename "$scene_dir")"
        echo ""
        echo "---"
        echo ""
      else
        echo ""
        echo "================================================"
        echo "Unit: $(basename "$scene_dir")"
        echo "================================================"
        echo ""
      fi
    fi

    if [[ "$FORMAT" == "md" ]]; then
      echo ""
      echo "## Scene: $(basename "$scene" .md)"
      echo ""
      echo "_Source: ${scene}_"
      echo ""
      cat "$scene"
      echo ""
      echo "---"
      echo ""
    else
      # txt mode — strip basic markdown
      echo ""
      echo "------------------------------------------------"
      echo "Scene: $(basename "$scene" .md)"
      echo "------------------------------------------------"
      echo ""
      # Strip common markdown markers
      sed -E 's/^#+\s+//; s/[*_`]//g' "$scene"
      echo ""
    fi
  done
} > "$OUT"

# ---------- Report ----------
WORD_COUNT="$(wc -w < "$OUT" | tr -d ' ')"

echo "✓ Exported ${#SCENES[@]} scenes from ${#UNIT_HEADERS[@]} units"
echo "  Output: $OUT"
echo "  Words:  $WORD_COUNT"
echo "  Format: $FORMAT"
