---
name: promote
description: Walk the canon-promotion chain — open-question → decision → canon. Use when the user says "let's decide X", "promote that decision", "move Y into the bible", "X has held; lock it in", or when an open question stabilizes and needs to land somewhere permanent. Writes to ledgers/decisions.md and (optionally) the appropriate bible/, characters/, voice/, or setting/ file. Prevents canon decisions from getting stranded in chat.
---

# /promote — Walk the canon-promotion chain

Canon decisions live in three places at different stages:

```
ledgers/open-questions.md   "we haven't decided yet"
        ↓ when decided
ledgers/decisions.md         "we decided X on date Y"
        ↓ when stable for ≥N scenes / sessions
bible/<file>.md              "this is canon forever"
characters/<name>.md
voice/<file>.md
setting/<file>.md
```

This skill walks an item from one stage to the next.

## When to invoke

- "Let's decide <X>" (open-question → decision)
- "Promote that decision" (decision → canon)
- "Lock in <Y>" (chat-stable item → decision OR canon, depending
  on prior path)
- After a brainstorm session when surfaced decisions need committing
- Periodically — sweep `ledgers/decisions.md` for items that have
  held long enough to promote to canon

## Process

### Step 1 — Identify the target and the move

Ask (or detect):

- **Source stage** — open-question / decision / chat (unrecorded)
- **Target stage** — decision / canon
- **The item** — paste the question or the decision, OR cite a
  line in `ledgers/open-questions.md` or `ledgers/decisions.md`

### Step 2 — For open-question → decision

1. Read the entry in `ledgers/open-questions.md`
2. Confirm the decision with the writer (the answer, not just
   "promote it")
3. Read `ledgers/decisions.md` shape
4. Append a new decision entry following the template:
   - Date
   - Category (canon / character / plot / voice / period /
     structure / process)
   - Decision (the answer)
   - Why (brief reasoning)
   - Source (chat | open-question | draft pass | etc.)
   - Promoted to (none yet, until canon promotion)
5. Update `ledgers/open-questions.md` to mark the entry as
   decided (status field, OR move to a "Decided (recent)"
   section near the bottom)
6. Cross-reference if useful (e.g., the decision affects a
   character — note in `characters/<name>.md`)

### Step 3 — For decision → canon

1. Read the entry in `ledgers/decisions.md`
2. Determine the target canon file:
   - World facts → `bible/world.md`
   - Faction facts → `bible/factions.md`
   - Mythology → `bible/mythology.md`
   - Object facts → `bible/objects.md`
   - Names / spelling → `bible/glossary.md`
   - Character facts → `characters/<name>.md`
   - Voice / style → `voice/style-guide.md` or
     `voice/pov.md`
   - Setting / period → `setting/period.md` or specific
     `setting/locations/<name>.md`
3. Confirm stability with the writer ("this has held across N
   scenes — promote to canon?")
4. Write the canonical statement into the target file. Don't
   just copy the decision text — adapt to the canon file's
   shape (declarative facts, not "we decided that…").
5. Update `ledgers/decisions.md` entry: mark "Promoted to:"
   field with the canon file path.

### Step 4 — For chat → decision (skipping open-questions)

Sometimes a decision lands in conversation without being a
pre-existing open question. That's fine — promote directly to
`ledgers/decisions.md`. Same shape, with `Source: chat` noted.

### Step 5 — Cross-references

Whenever a promotion lands, scan for places that should now
update:
- A character file might need updating if the decision is about
  them
- The glossary might need a new entry if a name was decided
- A foreshadow chain might need updating if the decision is
  about a reveal

Surface these as suggested follow-ups, don't auto-update.

### Step 6 — Surface

Report:
- What was promoted: <item>
- From: <stage> → To: <stage>
- Files touched
- Suggested follow-up cross-references (if any)

## Behavior contract

- **Don't promote without confirmation.** Even if a decision
  seems obvious, the writer's nod is the gate.
- **Adapt phrasing per stage.** Open-questions use question
  form; decisions cite the decision; canon states declaratively.
- **Preserve history.** Decisions don't disappear when promoted
  to canon — the decision entry stays, marked as promoted.
- **One step per invocation.** Open-question → decision is one
  promotion. Decision → canon is another. Don't fast-path
  unless explicit ("decided AND promoted to bible/world.md in
  one shot").

## What you must NOT do

- **Don't skip stages without explicit instruction.** Skipping
  open-questions for a complex decision is fine; skipping
  decisions for a controversial canon-write is not.
- **Don't auto-promote stale decisions.** A sweep that finds
  decisions older than N is a suggestion, not an instruction.
- **Don't promote decisions that conflict with existing canon.**
  Surface the conflict; let the writer reconcile.
- **Don't drown the canon files in process trace.** Canon is
  declarative; decision rationale lives in the decisions ledger.

## Edge cases

- **Decision conflicts with another decision.** Surface both;
  ask the writer to reconcile before either promotes.
- **Decision is provisional ("for now, let's say X").** Don't
  promote to canon yet; let it stay in decisions until it
  proves out.
- **Canon file doesn't exist for the right category.** Surface
  ("this would create a new section in bible/world.md —
  proceed?"); don't invent file structure.
- **Multiple decisions ready to promote.** Promote one at a
  time; each is its own confirmation.

## What "done" looks like

- Item promoted to its new stage
- Source file updated to reflect the promotion
- Target file updated with the new state
- Cross-references surfaced (not auto-applied)
- One-line summary to the writer

## Related

- `ledgers/open-questions.md`
- `ledgers/decisions.md`
- `bible/`, `characters/`, `voice/`, `setting/` — canon destinations
- `/brainstorm` — common upstream source of decisions
- `/load-session` — surfaces aging decisions ready for promotion
