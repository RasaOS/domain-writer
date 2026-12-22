---
name: tighten
description: Apply one revision plan to one book as a prose pass - the five-part sentence test, a naming or register rule carried through, cuts and recasts - leaving a pass log the engine validates; facts, dates, quirks, dialogue and frozen lines untouched. Trigger phrases - "/tighten <book> <plan>", "apply the plan to book 3", "run the tightening pass", "tighten part 2 from the plan". Edits manuscript files and writes the pass log; never commits.
---

# /tighten — one plan, one book, one log

The editor's step of the `tighten` flow. Reads the plan, the audit it came from, the
narrator's style file and the frozen set built at the base tag, then works chapter by
chapter: every sentence either passes the five-part test or goes, every change is
exact-match and logged at once, and every file is run through the engine's checks
before the next. The judgment is the test; the gates are the engine's.

**Script split:** partial. Counting (`engine.count`), the frozen check
(`writer-frozen-check` / `engine.frozen check`), the shape, grammar and style sweeps
(`writer-checks` / `engine.shapes`, `engine.grammar`, `engine.style`) and the log
validation (`writer-passlog` / `engine.passlog`) are functions; the edits are by hand.

## Behavior contract

- **Change nothing the plan does not name.** The plan (a file or a note) names the
  files, the rules, the numbers and the protected list; this skill applies it and
  no more.
- **Claim files by name, never a folder.** Read a paragraph by range before touching
  it; the files are hard-wrapped and a sentence may cross a line break.
- **Exact-match replacement, asserting the old string occurs once in the file.**
- **Frozen is checked, not guessed.** Before the pass, the frozen set for the base
  tag exists (the plan's precondition); after each file, `writer-frozen-check` runs
  clean, or every missing line is named under *For the lead* with the ruling or plan
  line that releases it. Dialogue is frozen unless the plan says otherwise; closes
  are frozen unless a ruling moves one; what the config's `restore_owner` restored
  by name is frozen.
- **The five-part test.** A sentence stays if it carries a fact used later, a turn, a
  working gesture, a line that matters, or a rhythm beat. Prefer a cut to an added
  explanation. Never a fact without a ruling.
- **Facts follow the story date.** A hindsight line may carry tone, never a fact from
  a later day. No invented canon: where the plan needs a fact no file holds, leave the
  line and write the question under `CANON?` in the log.
- **No synonym swap for a shape.** A shape over its cap is recast with a verb or an
  apposition; `engine.shapes` counts the swaps.
- **Log at once, in the pass-log grammar** `writer-passlog` validates: `file:line`,
  old, new, the rule or test it serves; declines under `## Declined` with one line of
  reason. Line numbers are the base tag's, said once at the top.
- **Edits files, never commits.** No stash, checkout, add or commit; the lead commits
  by path. Own scratch directory.

## Process

1. **Before the first edit:** read the plan, the audit, the narrator's style file,
   the project's narration rules, and the frozen file for the base tag. Run
   `python3 -m engine.count <files>` and keep the numbers (the before column if the
   plan has none).
2. **Each edit:** read the paragraph by range; apply the five-part test; check the
   frozen file (the six-word grep already done); replace by exact match; log the
   entry at once (`- NN:LINE [rule] CUT|CHANGE:` with `old:` and `new:`).
3. **Each file:** run the checks and act on them:
   - `writer-checks` (or `python3 -m engine.shapes <file>`, `engine.grammar <file>`,
     `engine.style check <file> --narrator <name>` where the narrator has targets):
     no new OVER outside dialogue, no grammar finding introduced, no `!` row left
     from your own cut.
   - `writer-frozen-check` on the file against the base tag's frozen file: clean, or
     every MISSING line named under *For the lead* with its release.
4. **At the end:** `python3 -m engine.count <folders>` for the after column; the
   Numbers table with a Book row equal to the column sums; `writer-passlog <log>`
   clean against the working tree.
5. **Report:** the log path, applied and declined counts, the frozen-check result,
   and anything for the lead to look at.

## What NOT to do

- Do not touch a file, a line or a kind of edit the plan does not name, however
  tempting the sentence.
- Do not rewrite "for clarity"; clarity is the writer's judgment.
- Do not swap a synonym to get under a shape cap.
- Do not move a fact across the knowledge curve or add one without a ruling.
- Do not grep the frozen set by hand or skip the frozen check because the line
  "looked safe".
- Do not leave an edit unlogged until later; the log is written as the edit is made.
- Do not run git in a shared worktree.

## Done when

- Every edit the plan names is applied or declined with a reason, and nothing else
  changed.
- The pass log exists in the grammar, `writer-passlog` runs clean on it, its Numbers
  table's after column equals `engine.count` on the files and the Book row equals
  the sums.
- `writer-checks` shows no new OVER outside dialogue and no new grammar finding;
  `writer-frozen-check` is clean or every miss is named under *For the lead* with
  its ruling.
- The reply names the log, the counts and what the lead must look at.
