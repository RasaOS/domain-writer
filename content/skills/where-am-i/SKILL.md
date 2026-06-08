---
name: where-am-i
description: Project-wide status briefing — word count, scene-drafted vs. planned, open questions, foreshadow chain health, voice-benchmark coverage, characters drifting off-page. Use when the user says "where does the project stand?", "give me a status", "how far am I?", or periodically to check project health. Different from /load-session (which is session-resume); this is the whole-project snapshot.
---

# /where-am-i — Project-wide status briefing

A health check for the whole project. Run periodically (weekly,
end of a unit, before a big revision) or whenever you've lost
the broader picture.

## When to invoke

- "Where does the project stand?"
- "What's my status?"
- End of a unit (chapter / episode / act); before starting the next
- Before sharing progress with anyone (collaborator, editor,
  yourself a week from now)
- Periodically — once a week is a reasonable cadence for a project
  under active drafting

## Process

### Step 1 — Confirm scope

Default: whole project. Optional: a specific unit (`Chapter 3`,
`Episode 5`), an arc, or a date range.

### Step 2 — Gather metrics in parallel

- **Word count** — total across `manuscript/`, per unit if scoped
- **Scenes drafted vs. planned**
  - Drafted: count files in `manuscript/`
  - Planned: count beats in `plot/beats.md`
  - Status per unit from `plot/structure.md`
- **Open questions** — count + recent surface from
  `ledgers/open-questions.md`
- **Decisions made** — count + recent surface from
  `ledgers/decisions.md`
- **Foreshadow chain health** — from `ledgers/foreshadow.md`:
  count of complete, planted-pending, payoff-planned-pending,
  orphan
- **Voice-benchmark coverage** — for each character file in
  `characters/`, check whether `voice/benchmarks/<name>.md` exists
  and is non-template
- **Continuity ledger freshness** — when was each ledger last
  updated? (mtime per `ledgers/*.md`)
- **Off-page coverage** — quick scan of
  `ledgers/negative-space.md`: which characters have entries for
  which units; which are missing
- **Character files** — count, last-touched per character
- **Location files** — count, vs. mentions in manuscript

### Step 3 — Compute health flags

For each metric, flag:
- **🟢 healthy** — in good shape
- **🟡 attention** — drift starting; address before it compounds
- **🔴 needs action** — load-bearing gap

Examples of health flags:
- Foreshadow has 3 orphans → 🟡
- Two characters have no voice benchmark → 🔴 if either is POV;
  🟡 otherwise
- Ledger N hasn't been touched in 10 scenes → 🟡
- Drafted/planned ratio is 100% (caught up) → 🟢

### Step 4 — Render the briefing

```
project status — <project name> — <date>

scope: <whole project | unit X | arc Y>

state:
  word count:        <total>     (target: <if known>)
  scenes drafted:    N / M       (<percent>)
  current unit:      <name>      (status: <drafting | beats-only | done>)

ledgers:
  knowledge:         🟢/🟡/🔴   (last updated: <date>)
  scene-state:       🟢/🟡/🔴   (last updated: <date>)
  timeline:          🟢/🟡/🔴   (last updated: <date>)
  negative-space:    🟢/🟡/🔴   (coverage: <%>)
  relationships:     🟢/🟡/🔴
  foreshadow:        🟢/🟡/🔴   (chains: complete/open/orphan)
  open questions:    🟢/🟡/🔴   (count: N)

voice:
  benchmarks ready:  <list of characters with validated benchmarks>
  benchmarks missing: <list of characters without> <flag POV>

continuity warnings:
  - <any specific drifts caught during the gather>

momentum:
  scenes drafted this <period>:  <count>
  decisions made this <period>:  <count>

what to focus next:
  1. <action 1 — specific>
  2. <action 2>
  3. <action 3>
```

### Step 5 — Surface

Return the briefing in chat. Optionally archive to
`memory/status-<date>.md` if user wants a trail.

## Behavior contract

- **Read-only.** This skill loads state; doesn't modify anything.
- **Honest health flags.** A 🔴 means real action needed; don't
  inflate 🟡 to 🔴 to seem rigorous.
- **Actionable next moves.** Don't end with "keep going"; end
  with 1-3 specific actions.
- **Compute, don't speculate.** Every flag should be grounded
  in a real file count, mtime, or ledger entry.

## What you must NOT do

- **Don't auto-fix.** Surface gaps; don't run `/scene-state` or
  `/knowledge-update` silently to "tidy" before reporting.
- **Don't compare to "industry standards".** The project's targets
  (word count, episode count, chapter count) come from the
  project itself, not from any external benchmark.
- **Don't pad the report.** If everything is 🟢, say so; don't
  manufacture concerns.

## Style rules

- **Numbers first.** Counts and dates beat prose.
- **One screen.** A status report longer than a screen has lost
  the user.
- **Visual hierarchy.** Use the structured shape above; don't
  drift into freeform.

## Edge cases

- **Fresh / empty project.** Report it ("project shows N
  template-state files; nothing drafted yet") — no shame in 🟢
  early.
- **Massive project with thousands of files.** Sample and flag
  ("scope too large for full audit; sampled per-unit head/tail").
- **No targets set anywhere.** Don't invent target word counts /
  episode counts. Skip the ratio; report absolute numbers.

## What "done" looks like

- A briefing rendered
- Health flags grounded
- 1-3 specific next actions
- One-line summary to writer

## Related

- `/load-session` — session-resume (different scope)
- The agents (`continuity-checker`, `negative-space-tracker`)
  for deeper audits if a 🔴 needs investigation
- `/audit-continuity` (future) — full-manuscript continuity pass
