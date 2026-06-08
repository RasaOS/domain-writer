---
name: manuscript-export
description: Concatenate all manuscript scenes into a single readable file — for offline reading, sharing, sending to an editor, or generating a .docx via the docx skill. Use when the user says "export the manuscript", "give me the whole thing as one file", "concat the scenes", "build a reading copy", or "I want to read it end-to-end". Honors structure order; produces well-formatted output with unit headers.
---

# /manuscript-export — Concatenate the manuscript

Pulls every scene file in `manuscript/`, joins them in
structure order, and writes a single readable output file.
Useful for end-to-end reading, sharing, printing, editor
review, or pipeline to `.docx` / `.pdf` via the relevant
Anthropic skills.

Uses the helper script `manuscript-export.sh` for the
deterministic concatenation; the skill orchestrates and renders
unit headers.

## When to invoke

- "Export the manuscript"
- "Give me the whole thing as one file"
- "Build a reading copy"
- "Concat the scenes for me"
- Before sharing the work with anyone external
- Before a big revision pass (read end-to-end to feel pacing)

## Process

### Step 1 — Identify scope and format

- **Scope** — default: whole project. Optional: `--unit <name>`
  for one unit, `--range <start>:<end>` for an inclusive range
  of units.
- **Format** — default: `.md` (one big markdown file). Options:
  `--docx` (delegate to the `docx` skill), `--pdf` (delegate to
  the `pdf` skill), `--txt` (plain text, no markdown).
- **Output path** — default:
  `notes/manuscript-export-<date>.<ext>`. Override with
  `--out <path>`.

### Step 2 — Discover and order scenes

Read `plot/structure.md` to determine unit order. For each unit,
find its scenes in `manuscript/<part-or-unit>/` ordered by the
conventional `NN-DATE-SLUG.md` filename prefix.

If structure.md is silent or scenes don't conform to the
prefix pattern, fall back to: filename alphabetical within each
directory, directories in alphabetical order.

### Step 3 — Run the concatenation script

```bash
bash .claude/skills/manuscript-export/manuscript-export.sh \
    --order-from plot/structure.md \
    --out <output-path> \
    [--scope ...]
```

The script:
- Reads structure.md (or falls back)
- Lists scene files in order
- Concatenates with unit headers between them
- Writes to the output path

### Step 4 — For non-markdown formats

If `--docx`: hand the resulting `.md` to the `docx` skill with
the project's brand-guidelines (if applicable) for conversion.

If `--pdf`: hand to the `pdf` skill.

If `--txt`: strip markdown formatting and write plain text.

### Step 5 — Add front matter (optional)

If the user asks for a reading copy with metadata:

- Title (from `plot/spine.md`)
- Author (from `CLAUDE.md` or `bible/world.md` — surface if not
  found)
- Date of export
- Word count
- Unit / scene table of contents

### Step 6 — Surface

Report:
- Exported to: <path>
- Format: <md / docx / pdf / txt>
- Scope: <whole / unit X / range>
- Units included: <count>
- Scenes included: <count>
- Word count: <total>
- One-line note: "ready for reading / sharing"

## Behavior contract

- **Read-only on manuscript.** Doesn't modify scene files.
- **Deterministic order.** Structure.md is the authoritative
  order; alphabetical fallback only if structure.md silent.
- **Headers between units.** Reader can navigate; not a flat
  concat.
- **No tampering with prose.** Concat is verbatim; no light
  editing, formatting adjustment, or "clean up" without
  explicit instruction.

## What you must NOT do

- **Don't re-order scenes.** Even if you'd guess different
  order makes more sense; structure.md is the authority.
- **Don't omit scenes silently.** If a scene file exists but
  isn't in structure.md, surface ("scene X exists but isn't
  listed in structure.md — include? skip?"); don't drop.
- **Don't auto-format / restyle.** Markdown stays markdown;
  formatting choices are the writer's.
- **Don't share / push / email automatically.** Export writes
  to disk only.

## Edge cases

- **Scene exists in `manuscript/` but no `plot/structure.md`
  entry.** Surface; include in alphabetical position by default.
- **Structure.md lists a unit but no scenes exist yet.** Skip
  the unit (with a comment in the output: "Unit X — not yet
  drafted").
- **Massive manuscript.** Surface size; offer to split into
  unit-sized output files.
- **Markdown contains in-world artifacts** (letters, journals
  rendered in different style). Preserve verbatim.

## What "done" looks like

- Output file written to specified or default path
- Unit headers in place; scenes in order
- One-line summary with word count + scope

## Related

- `plot/structure.md` — order authority
- `manuscript/` — the source files
- `anthropic-skills:docx` — for `.docx` format
- `anthropic-skills:pdf` — for `.pdf` format
- `/where-am-i` — has word count reporting (different scope)
