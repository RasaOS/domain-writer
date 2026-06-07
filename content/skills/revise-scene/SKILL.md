---
name: revise-scene
description: Revise an existing scene against rules and ledgers — voice drift, POV slips, continuity errors, period anachronisms, style-guide violations. Use when the user says "revise scene X", "fix the voice in this scene", "the continuity is broken here", "tighten this scene", or hands back a draft with specific feedback. Produces a revised file plus a delta report and (if applicable) ledger-impact notes.
---

# /revise-scene — Revise an existing scene

Takes a scene and revises it against the project's rules,
ledgers, and (optionally) specific writer feedback. Produces a
revised file plus a clear delta.

## When to invoke

- "Revise scene X"
- "Fix the voice / continuity / pacing here"
- The user hands back a draft with feedback
- After `/voice-check` returned DRIFT or OFF-VOICE
- After `/knowledge-update` flagged a continuity issue
- After a canon decision that retroactively affects a prior scene

## Process

### Step 1 — Identify the scope

- **Target scene** — file path
- **Revision driver** — writer feedback, voice-check report,
  continuity issue, canon change, or pacing/structure
- **Constraint envelope** — what's allowed to change. Most
  important: are we revising prose only, or can we move beats /
  shift content to adjacent scenes?

### Step 2 — Load context

- The scene file (current draft)
- Writer feedback (if provided)
- Same load as `/draft-scene`: POV, voice benchmarks, characters
  in scene, bible touches, ledgers
- Recent ledger entries this scene CREATED (these may need to
  re-update after revision)

### Step 3 — Diagnose

Identify what specifically is broken:
- **Voice drift** — which lines, which characters, what direction
- **POV slip** — what got shown that the camera couldn't see
- **Continuity break** — what contradicts ledgers
- **Period violation** — what's anachronistic
- **Style-guide violation** — what convention got broken
- **Pacing problem** — beats out of order, too slow, too fast
- **Beat-level structure issue** — wrong open, weak close, no turn

Output a brief diagnosis before revising. Don't just rewrite
silently.

### Step 4 — Revise

Apply the fixes. Constraints:
- **Smallest change that resolves the issue.** Don't rewrite
  passages that weren't broken.
- **Preserve approved prose.** If the writer flagged a passage as
  good, don't touch it.
- **Re-apply the gates after revising.** Voice check, POV check,
  continuity check, period check, style check.

### Step 5 — Render delta

Show the user what changed:
- A summary of fixes (one per diagnosed issue)
- For each non-trivial change, a before/after pair
- Word count delta

### Step 6 — Surface ledger impact

If the revision changes what happened in the scene (who was
present, what was learned, where it ended), the ledgers that
this scene fed need to update too. Flag for the user:
- Knowledge ledger: any learning events changed?
- Scene-state ledger: end-of-scene state changed?
- Negative-space ledger: any off-page character now affected?
- Foreshadow ledger: any plant changed?

DON'T auto-update those ledgers — surface for the writer to
re-run the appropriate ledger-update skill.

## Behavior contract

- **Diagnose before revising.** Show your work.
- **Preserve approved prose by default.** Revisions are surgical
  unless the writer asks for a rewrite.
- **Surface ledger impact.** A revision that changes events has
  downstream consequences.
- **Don't make up the diagnosis.** If the scene isn't actually
  broken, say so and stop.

## What you must NOT do

- **Don't rewrite "for clarity" without instruction.** Clarity is
  the writer's judgment, not yours.
- **Don't change voice unless that's the revision's purpose.**
- **Don't expand the scope.** A voice-fix doesn't add new beats.
- **Don't auto-update ledgers.** Surface; let the writer decide.

## Edge cases

- **The "broken" thing isn't actually broken.** Surface. Don't
  revise to placate. Ask the writer what they're seeing.
- **The fix requires changes outside the scene.** Surface; the
  scene may not be the right place to fix the problem. (E.g., a
  continuity error sourced from a prior scene's mis-drafting.)
- **The writer's feedback conflicts with the ledgers.** Surface
  both; let the writer reconcile.
- **The scene needs structural rewrite, not revision.** Say so;
  re-invoke `/draft-scene` from a re-beated entry instead.

## What "done" looks like

- A revised scene file
- A delta report (what changed, why)
- Ledger-impact notes if applicable
- Gates re-passed
- One-line summary to the user with next step
