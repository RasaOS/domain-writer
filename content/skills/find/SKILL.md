---
name: find
description: Canon-aware search across the project. Looks up where something is mentioned, defined, or last referenced — across bible/, characters/, plot/, voice/, ledgers/, manuscript/. Use when the user says "where is X mentioned?", "find all scenes with Y", "where did we first introduce Z?", "what does the bible say about W?", or "show me every reference to <term>". Faster than asking Claude to grep manually, and returns results structured by file category.
---

# /find — Canon-aware search

A search built for how a writing project is shaped. Knows where
canon lives (bible/, characters/), where craft lives (voice/,
ledgers/), where prose lives (manuscript/), and reports results
grouped by category — not as a flat grep dump.

## When to invoke

- "Where is <X> mentioned?"
- "Find all scenes with <character>"
- "When did <character> first appear?"
- "What does the bible say about <Y>?"
- "Show me references to <term>"
- Cross-checks: "did I introduce the dock before or after the
  wall scene?"

## Process

### Step 1 — Identify the query

- **The term** — a single word, phrase, or name. Required.
- **Scope** — default: whole project. Optional narrowers:
  `--canon` (bible / characters only), `--craft` (voice / ledgers
  only), `--prose` (manuscript only), `--unit <name>` (one unit's
  scenes + relevant ledger sections).
- **Case sensitivity** — default: case-insensitive. Override
  with `--case`.
- **First-only mode** — for "when did X first appear" queries,
  return only the earliest hit per category.

### Step 2 — Search by category in parallel

Run grep across each category:

1. **Canon** — `bible/*.md` + `characters/*.md`
2. **Craft** — `voice/**/*.md` + `ledgers/*.md`
3. **Plot** — `plot/*.md`
4. **Setting** — `setting/**/*.md`
5. **Manuscript** — `manuscript/**/*.md`
6. **Notes / memory** — `notes/*.md` + `memory/*.md`

Capture: file:line + the matching line, with ~1 line of context
before / after.

### Step 3 — Verify against the glossary

If the term appears in `bible/glossary.md`, surface that match
first — it's the canonical entry. If the search term differs
from the canonical spelling, suggest the canonical (e.g.,
"searched for 'Nevermeer'; canonical is 'Nevermere' — searching
both").

### Step 4 — Render results grouped

```
search: "<term>" — N matches across M categories

canon (K hits):
  bible/world.md:42       <line>
  characters/clay.md:18   <line>
  …

craft (J hits):
  ledgers/knowledge.md:104  <line>
  voice/style-guide.md:55   <line>
  …

plot (I hits):
  plot/beats.md:33         <line>
  …

manuscript (H hits, earliest first):
  manuscript/part-1-foundation/03-dec-03-the-wall.md:7   <line>
  manuscript/part-1-foundation/05-dec-05-aftermath.md:22 <line>
  …

notes/memory (G hits):
  notes/open-questions.md:12  <line>
  …
```

If results are sparse (≤3 hits), include 2-3 lines of context
per hit. If results are dense (>30 hits), summarize per category
with counts and the 3 most informative hits.

### Step 5 — Surface meta-info

After the results, surface anything useful:

- "First appears in: <file:line>"
- "Most recent in: <file:line>"
- "Glossary entry: <yes/no>"
- "Canonical spelling: <X>" (if different from search)
- "Suggested next: <if obvious — e.g., 'no glossary entry; consider
  /character-card if this is a recurring character'>"

## Behavior contract

- **Category-grouped.** Never a flat grep dump.
- **Read-only.** Searches; doesn't modify files.
- **Canon-aware.** Cross-checks glossary; suggests canonical
  spelling when relevant.
- **Honest about scope.** If results exceed display threshold,
  summarize and offer to narrow.

## What you must NOT do

- **Don't grep raw without grouping.** The category grouping is
  the value-add over a vanilla grep.
- **Don't auto-fix anything.** Drift, missing glossary entries,
  inconsistencies surfaced here are reported, not corrected
  silently.
- **Don't search the same content twice.** Each file appears
  once in its category.
- **Don't follow links into external repos / dependencies.** Stay
  within the writing project's tree.

## Edge cases

- **Term is highly common** (e.g., "the", "he"). Surface and
  ask: "this match is in N% of all files; want to narrow with
  scope?"
- **Term not found anywhere.** Surface plainly: "no matches for
  '<term>'". Suggest fuzzy candidates if reasonable (e.g.,
  "did you mean 'Nevermere'?").
- **Term is a substring of many words.** Surface with a count
  and offer `--word-boundary` to tighten.
- **Whole-project too large.** Sample per-category and surface
  "scope limited; sampled; use `--unit <name>` to narrow".

## What "done" looks like

- Results rendered, grouped by category
- Meta-info surfaced (first / latest / canonical / glossary)
- A suggested follow-up if reasonable
- One-line tally: "N matches across M categories"

## Related

- `bible/glossary.md` — canonical-spelling authority
- `/character-card` — when /find surfaces a recurring name with
  no card
- `/location-card` — same, for places
- `/where-am-i` — project health (broader scope)
