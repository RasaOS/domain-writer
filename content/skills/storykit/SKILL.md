---
name: storykit
description: The writing domain's engine — the deterministic checks every craft skill and writer-* function calls, kept as Python modules in this folder and driven by the project-owned writer config at .rasa/local/writer.json. Trigger phrases - "/storykit", "check the writer config", "which books does the config know", "where does the engine live", "run the engine's config check". Reports only; writes nothing. Agents do not invoke it to write prose - they call its modules from other skills and functions.
---

# /storykit — the engine behind the craft skills

One folder holds every deterministic check the domain ships: the prose count, the
frozen-set check, the pass-log validator, the sentence-shape, prose-statistics,
grammar and style sweeps, the work-in-progress text and the PDF build. Each is a
Python module under `engine/`, unchanged in logic from the project tool it came
from, and every one of them takes its story facts (which books, which folders,
which tag shape, where the style guide is) from the project's writer config, never
from code. A skill or a `writer-*` function imports a module; a person runs one
with `python3 engine/<module>.py`.

**Script split:** full. Everything here has one right answer; the judgment stays in
the skills that call it (`/revise-scene`, `/voice-check`, `/audit-continuity`).

## Modules

| Module | Does | Reads |
|---|---|---|
| `engine/config.py` | finds `.rasa/local/writer.json` from any folder inside the project, validates every key by name and type, exposes the books (by id, short name or alias), their folders, the chapter and tag patterns, and the paths the other modules read | the writer config |
| `engine/count.py` | the one prose counter: words after HTML comments and `#` headers are stripped; `prose_lines()` is the stripper every other module imports; folders expand to chapter files; `--at REF` counts at a git ref; `--json` | `chapter_pattern`, the project root |
| `engine/frozen.py` | `build <folders> <tag>`: the lines a pass must not change (quoted by another book, chapter closes, dialogue, the restore owner's restores from the versioning file, `--hold NN:LINE`) written to the frozen folder; `check <files> <frozen.md>`: fail naming any anchor no longer present | books and their folders, `manuscript_root`, `versioning`, `frozen_dir`, `restore_owner` |
| `engine/passlog.py` | validates a pass log (every entry carries cite, old, new and a rule) and checks its Numbers tables: cut = before − after, totals, and the after (and `--before`) column against `count` at `--at REF` | books (from `--book` or "Book N" in the title), `part_prefix` for `pN/NN` cites |
| `engine/shapes.py` | recurring constructions per 1k prose words against caps; caps are data in `references/shapes.default.json`, a project override at `<styles_dir>/shapes.json` merged by name, `--caps FILE` for one file; files as arguments, `--json` | `styles_dir` (the override) |
| `engine/prose_stats.py` | the literary-review numbers: sentence lengths, openers, dialogue share, adverbs, filters, hedges, repeats; `-l` lists the longest sentences; files as arguments, `--json` | no story fact (does not load the config) |
| `engine/grammar.py` | objective errors as `file:line: code`: doubled words, spacing, quote balance and style, a/an, lowercase after a stop, misspellings; files as arguments, `--json` | no story fact (does not load the config) |
| `engine/style.py` | measures chapters against a narrator style (`<styles_dir>/<id>.json`: row kinds, targets, inheritance); `check`, `brief`, `list`, `split`; files as arguments, `--style NAME`, `--json` | the writer config (`styles_dir`, `books`) and the style files; schema in `references/style.schema.json` |
| `engine/build.py` | the designed reader PDF of one book: cover, half title, frontispiece, title page (label, title, subtitle, imprint from the tag), notice, contents, parts, chapters or episodes, plates, gallery; `<book> <out.pdf>`, `--html-only`, `--text-only`, `--json`; pandoc then headless Chrome | books (subtitle, parts, notice, drop_scene_headers, episodes), `pdf.css`, `pdf.imprint`, `pdf.size_cap_mb`, `pdf.work_dir`, `pdf.chrome`, the manifest `pdf.manifests[id]` (PLATES, GALLERY, GALLERY_TITLE, COVER) |

All modules exit 0 ok, 1 findings or operational error, 2 usage, 3 refused. One module
still to move in (with its parity test against the tool it replaces): `wip`.

**Functions.** The `writer-*` functions in `content/functions/` (`writer-count`,
`writer-checks`, `writer-passlog`, `writer-frozen-check`; installed at
`.rasa/functions/domain-writer/`) are thin Python runs that call these modules with
the project root as cwd. Each finds the engine at `.claude/skills/storykit`, else the
Element's `content/skills/storykit`, else the pinned clone. None gates a commit, none
is hooked (a shared crew worktree must not fail a commit on another member's prose).

## Behavior contract

- **Config first.** Every module that needs a story fact (a book, a folder, a path, a
  pattern, a style override) gets it from `config.load()` and refuses, naming the key,
  when the config is missing, unfilled (a `TODO` left from the seed), mistyped or
  carries an unknown key. No module guesses a book, a folder or a path. A module that
  needs none (prose statistics, grammar) does not load the config.
- **No story facts in code.** A series name, a book title, a folder or a narrator in
  this folder is a defect. `grep -rin <series> engine/` is part of every review.
- **Deterministic and read-only.** The engine reports; it never edits prose, never
  commits. Modules that write (frozen sets, logs) write only to the folders the
  config names, and say so on stdout.
- **One prose stripper.** Every module that counts or scans prose imports
  `count.prose_lines` (and `count.paragraphs` for paragraph-level checks); nobody
  re-implements comment and header stripping.
- **`--json` on every module** so a skill or function can read it; exit 0 ok, 1
  operational error, 2 usage, 3 refused.

## Process

1. The caller (a skill, a `writer-*` function, a person) runs a module or imports it.
2. The module loads the config when it needs a story fact: `WRITER_ROOT` if set, else
   walking up from the cwd to the folder holding `.rasa/local/writer.json`.
3. Validation refuses with the first wrong key named; otherwise the module does its
   one job on the paths it was given (or the config's folders) and prints its result,
   as JSON with `--json`.
4. `python3 engine/config.py [--root DIR] [--json]` alone prints the validated
   config, the quickest "is this project set up" check.

## What NOT to do

- Do not hard-code a book, folder, title, narrator, tag shape or series name in any
  module; add a key to the config schema instead, with its type, and ship the key in
  `seed/writer.config.json.template`.
- Do not default a missing or `TODO` key to something plausible. Refuse and name it.
- Do not rewrite a module's logic while moving it in; parity first, fixes as their own
  change with the diff listed.
- Do not read `.rasa/local/writer.json` from anywhere but `engine.config` (one
  loader, one set of refusals).
- Do not register any module as a gating pre-commit hook in a shared worktree.

## Done when

- `python3 engine/config.py` from any folder inside a configured project prints
  `OK <path>: <series>, N book(s)`, and exits 3 with the key named when a key is
  missing, mistyped, unknown or `TODO`.
- Every module in `engine/` that reads a story fact imports `config`, every one that
  scans prose imports `count.prose_lines`, and `grep -rin` for the project's series
  name in `engine/` finds nothing.
- The fixture story under the Element's `tests/fixtures/story/` loads and runs every
  module without error.
