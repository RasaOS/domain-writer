---
name: audit-continuity
description: Run the continuity-checker agent across the whole manuscript (or an arc), aggregate findings, produce a unit-by-unit audit report. Use when the user says "audit continuity", "do a full continuity pass", "check the manuscript for drift", or after major revisions. Catches drift that accumulated across many small drafts that individually passed.
---

# /audit-continuity — Full-manuscript continuity audit

The `continuity-checker` agent audits a single passage. This
skill runs that agent across many — the whole manuscript or a
specified arc — and aggregates findings into one report.

Use periodically. Individual scenes can each pass their per-
scene checks while still accumulating drift across the work.

## When to invoke

- "Audit continuity"
- "Full continuity pass"
- "Check the manuscript for drift"
- After a unit's beats are all drafted (audit the unit)
- After a significant revision pass (re-audit affected scenes)
- Before sharing the manuscript with anyone external

## Process

### Step 1 — Identify scope

- **Default:** whole project
- **Per unit:** `audit-continuity --unit <name>` (chapter,
  episode, arc)
- **Recent only:** `audit-continuity --recent N` (last N
  scenes by mtime)
- **Specific files:** explicit file list

For projects larger than ~30 scenes, prefer per-unit or recent
scope; whole-project audits get expensive in token cost.

### Step 2 — Discover scenes

List `manuscript/` recursively. Sort per the project's
convention (filename prefix `NN-` numeric order, mtime, or
alphabetical). Apply scope filter.

### Step 3 — Load reference ledgers

Read once, share across all per-scene audits:
- `ledgers/knowledge.md`
- `ledgers/scene-state.md`
- `ledgers/timeline.md`
- `ledgers/relationships.md`
- `ledgers/negative-space.md`

(Sharing the load avoids re-reading per audit and ensures all
scenes audit against the SAME ledger state.)

### Step 4 — Audit per scene

For each scene in scope, invoke the `continuity-checker` agent
with:
- The scene's prose
- The character roster (inferred or explicit)
- The ledger paths (the shared load)

The agent returns a verdict: PASS / WARN / FAIL per dimension,
with cited offenses.

### Step 5 — Aggregate

Collect verdicts into a structured aggregate:

```
audit-continuity — <scope> — <date>

scope: <unit / arc / project>
scenes audited: N
ledgers loaded: <list>

summary:
  PASS:  X scenes (Y%)
  WARN:  Z scenes (W%)
  FAIL:  V scenes (U%)

per-dimension rollup:
  knowledge:         <PASS-rate>%   (<FAIL-count> failures)
  location/timeline: <…>
  relationships:     <…>
  scene-state:       <…>

failures (in scene order):
  - scene: <path>
    verdict: FAIL
    offenses:
      - <HARD/SOFT>: <one-line summary> — see <ledger:section>
      - …

warnings (in scene order):
  - scene: <path>
    verdict: WARN
    offenses:
      - …

cross-scene patterns:
  - <e.g., "character X's location ledger entries missing across
     scenes 5, 7, 9 — pattern suggests /scene-state was skipped">
  - <e.g., "knowledge ledger contradicted in 3 scenes — secret Y
     may need an earlier reveal beat">

recommended fixes (prioritized):
  1. <highest-impact fix>
  2. <…>
  3. <…>
```

### Step 6 — Save the report

Path: `notes/audit-continuity-<date>.md`. Or surface in chat
only if the user requests "in-chat" mode.

### Step 7 — Surface next steps

Report:
- Audit complete: <N> scenes, <K> failures, <J> warnings
- Saved to: <path>
- Top 3 fixes recommended
- Suggest `/revise-scene` on the worst FAIL first

## Behavior contract

- **Read-only audit.** Doesn't modify scenes or ledgers.
- **Shared ledger load.** All per-scene audits read the SAME
  ledger state — drift between scenes is detected against a
  consistent reference.
- **Calibrated.** Distinguishes HARD failures (must fix) from
  SOFT warnings (smoother if fixed).
- **Pattern-aware.** Aggregates beyond per-scene; surfaces
  cross-scene patterns the agent can't see in isolation.

## What you must NOT do

- **Don't auto-fix.** Even obvious fixes — surface; let the
  writer (or `/revise-scene`) handle them.
- **Don't audit silently when ledgers are stale.** If
  `ledgers/scene-state.md` is N scenes behind, surface that
  first — the audit will be against a stale reference and
  results will be misleading.
- **Don't grade harsher than the agent's verdicts.** Aggregate
  is faithful to per-scene findings.
- **Don't expand scope.** Voice, POV, period audits are other
  skills. Stay on continuity.

## Edge cases

- **Ledger gaps.** Surface: "X scenes in scope but only Y have
  ledger entries. Audit will be limited."
- **Whole-project too large.** Sample (head + tail per unit)
  and flag.
- **All scenes pass.** Report cleanly; don't manufacture
  concerns. Surface "🟢 — continuity is clean across scope" as
  a valid result.
- **Many fails clustered in one revision arc.** Suggest re-
  running ledger-update skills on those scenes before audit.

## What "done" looks like

- Audit report written
- Aggregate verdicts + per-dimension rollup
- Cross-scene patterns surfaced
- Top fixes prioritized
- One-line summary to the writer

## Related

- `continuity-checker` agent — the per-scene audit unit
- `continuity-discipline.md` rule — what's being audited
- `/scene-state`, `/knowledge-update`, `/negative-space-update`
  — the ledger-feeding skills (audit depends on these being
  current)
- `/revise-scene` — common follow-up for FAILs
- `/where-am-i` — broader project health (includes audit
  freshness)
