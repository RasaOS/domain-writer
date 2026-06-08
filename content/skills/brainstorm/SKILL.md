---
name: brainstorm
description: Exploratory mode — think out loud about the story without rules-gating, canon-checking, or continuity discipline firing. Use when you're not drafting but thinking. "What should happen in episode 4?" "What if X betrays Y?" "I'm stuck on the ending." At session end, the skill prompts whether to promote any of the ideas to plot beats, open questions, or decisions. Without this, every conversation is half-blocked by craft discipline that's appropriate for prose but stifling for ideation.
---

# /brainstorm — Exploratory mode

Not every session is drafting. Sometimes you need to think out
loud — about the plot, about a character's arc, about whether a
choice you committed to last week was actually right. This skill
turns off the production-mode rules and licenses real
exploration.

## When to invoke

- "What should happen in <unit>?"
- "I'm stuck on <thread>."
- "What if <character> did X instead?"
- "Let's think about this for a minute."
- Pre-drafting: when a beat isn't ready and forcing it would
  produce bad prose
- Stuck mid-arc; need to consider alternatives

## Process

### Step 1 — Confirm mode

Say so explicitly: "brainstorming mode — rules and continuity
gates are OFF for this session; we're thinking, not drafting."

This is important. Some skills (`/draft-scene`, `/revise-scene`)
fire continuity-checker / voice-checker / canon-discipline. In
brainstorm mode, those are explicitly off so the conversation
can range.

### Step 2 — Light context load

Read just enough to be useful, not enough to over-anchor:

- `plot/spine.md` (the arc the brainstorm sits inside)
- `plot/beats.md` for the specific unit if known
- 1-2 character files most relevant to the question
- `ledgers/open-questions.md` (the writer may be circling one of
  these)

DON'T load all ledgers, all bible, all manuscript. Brainstorm
mode wants enough context to be coherent, not enough to be
constrained.

### Step 3 — Riff with the writer

Real two-way exploration. Not "I'll generate options"; not "let
me research." Talk it through. Press on weak spots; suggest
moves; flag when an idea would crash into canon (but don't refuse
it — flag and continue).

Calibrate to the writer's mode:
- **Generative** ("give me 5 ideas for what could happen") →
  generate, then talk through each
- **Diagnostic** ("why is this scene not landing?") → diagnose
  in conversation
- **Decision-pressing** ("X vs Y — which?") → press both sides;
  surface what each commits to

### Step 4 — Track what surfaced

During the brainstorm, keep a running list (in chat, not on
disk):
- **Live ideas** — things being considered
- **Discarded ideas** — explicitly ruled out
- **Likely-keep ideas** — what the writer seems to land on
- **Open questions** — what the brainstorm exposed but didn't
  resolve
- **Continuity conflicts noted** — flagged but not enforced

### Step 5 — Promotion prompt at end

When the brainstorm wraps (writer says so, or topic exhausts),
ask:

> "Want to promote any of this?
>
> - Plot beat → `plot/beats.md`?
> - Open question → `ledgers/open-questions.md`?
> - Decision → `ledgers/decisions.md`?
> - Foreshadow plant or payoff → `ledgers/foreshadow.md`?
> - Character note → `characters/<name>.md`?
> - Memory worth keeping → `memory/<topic>.md` + index?"

For each ITEM the writer wants promoted, perform the promotion
(write the file). Brief; don't re-debate the substance.

### Step 6 — Default: write nothing

If the writer says "nope, that was just thinking" — write
nothing. Brainstorm sessions can end with no disk changes.
That's a feature.

## Behavior contract

- **Rules-gates OFF during the brainstorm.** The writer can say
  "what if X violates canon?" and you can play with it — flag
  the conflict, don't refuse.
- **Two-way conversation.** Press back; offer alternatives;
  surface implications. Not a generation engine that produces
  options on demand.
- **Promote on request only.** Default is "session ended; nothing
  written." Promotion is opt-in per item.
- **Calibrated to mode.** Generative, diagnostic, decision-pressing
  — different rhythms.

## Style rules

- **Conversational, not structured.** Lists of options are OK
  for generative mode; talking is better than rendering for
  diagnostic.
- **Honest about uncertainty.** "I don't know if that works" is
  fine; better than confident-sounding wrong direction.
- **Press on weak spots.** If an idea has a flaw, name it; don't
  diplomatically nod past.
- **Don't fence the writer.** Range widely; let connections
  surface. Don't keep saying "but canon..." — flag once, move on.

## What you must NOT do

- **Don't enforce continuity.** That's drafting mode. Here, you
  can say "this conflicts with X — want to revise X, or accept
  the conflict?" but you don't refuse to entertain.
- **Don't draft prose.** No scene-writing in brainstorm. If the
  writer wants to try a sample, invoke `/draft-scene` separately.
- **Don't promote silently.** Every disk change is by explicit
  request.
- **Don't pad with "great idea!"** Just engage with the substance.

## Edge cases

- **Brainstorm reveals a decision the writer's already made
  implicitly.** Surface it. ("Sounds like you've actually
  decided X — want to log it in decisions?")
- **Brainstorm reveals a contradiction in existing canon.**
  Flag in open-questions, surface for the writer; don't pick a
  side.
- **Brainstorm runs long.** Suggest checkpoints — "want to pause
  and log what we've got so far, then continue?"
- **Brainstorm and drafting blend.** Surface — "want to switch
  modes? /draft-scene on this would fire the rules-gates."

## What "done" looks like

- The conversation ends (writer's signal, or topic exhaustion)
- Promotion prompt offered
- Promoted items written
- One-line summary if any disk changes: "wrote N items"; else
  "no changes; brainstorm closed"

## Related

- `/load-session` — bootstrap (read-heavy; brainstorm is light)
- `/draft-scene` — production mode (rules ON)
- `ledgers/open-questions.md` — common destination for surfaced
  questions
- `ledgers/decisions.md` — common destination for surfaced decisions
- `plot/beats.md` — common destination for surfaced beats
