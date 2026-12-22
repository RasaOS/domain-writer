---
name: apply-findings
description: Verify a reader's or reviewer's findings in the file and apply or decline each with a reason - the one role that touches prose after a read. Checks every claim in place before changing a line, keeps the frozen set and the restore owner's restores untouched, runs the engine's checks after, and writes a fixes log of applied (old -> new) and declined with reasons. Trigger phrases - "/apply-findings <report>", "apply the reader's findings", "fix what the review found", "work the seam report on book 3", "apply or decline these notes". Edits manuscript files it has claimed; writes the fixes log; never commits.
---

# /apply-findings — the fixer

A reader's report is a list of claims; about one in five has been wrong. The fixer
reads each claim in the file first, then applies it (verbatim old → new, logged) or
declines it with the reason, and runs the engine's checks after so a fix does not
open a shape, break a frozen line or move a number the log does not record. The log
follows `references/fixes-log-template.md`.

**Script split:** partial. `engine.frozen check`, `engine.shapes`, `engine.grammar`
and `engine.count` run before done; the decision on each claim is the fixer's, held
against the files.

## Behavior contract

- **Verify in place before applying.** `sed -n` the cited line; read the paragraph
  round it; grep the phrase across the config's folders when the claim is about a
  callback, a quote or a repeated beat. A claim the file does not support is
  declined, with the line that shows why.
- **Apply or decline, never ignore.** A reopen-level finding (a contradiction, a fact
  ahead of its date, a hard rule of the voice file or canon) is applied, or declined
  only with the opposing line cited; a voice or taste finding may be declined on the
  voice file or the writer's recorded call. Every outcome is in the log.
- **The frozen set and the restores are not touched.** Before done, `python3 -m
  engine.frozen check <touched files> <frozen.md>` passes; a line the restore owner
  (config `restore_owner`) restored by name in the config's `versioning` file is never
  changed; a line another book quotes is changed verbatim in neither.
- **Exact replacement, once.** Each applied fix replaces the old text with the new
  text exactly, asserting one match; a fix that matches twice is narrowed, not applied
  twice.
- **Story facts from the project.** Books, folders, narrator and voice file from
  `.rasa/local/writer.json` and `<styles_dir>/<narrator>.json`; the rulings record from
  the config's `rulings` path when set; no fix invents canon (a needed fact is a
  `CANON?` left for the writer).
- **Edits only files it holds**; writes the fixes log; never commits.

## Process

1. Read the report and the pass's frozen set; `python3 -m engine.count <files>
   --json` for the before numbers.
2. For each finding, in the report's severity order: read the line in place; decide;
   apply by exact replacement (old → new, asserting one match) or decline with the
   reason and the line that shows it. Log each as it happens.
3. After the last fix: `engine.frozen check` on every touched file; `engine.shapes` on
   them (no new OVER); `engine.grammar`; `engine.count --json` for the after numbers.
   Anything the checks show is fixed or logged.
4. Write the fixes log from the template: counts, Applied (old → new, one line each
   with `file:line`), Declined (with reasons), Checks (commands and output pasted),
   anything left for the lead or the writer.

## What NOT to do

- Do not apply a claim you have not read in place; do not decline one without the
  line that refutes it.
- Do not touch a frozen line, a restore, or a line another book quotes; do not
  rewrite a paragraph where the finding names a clause.
- Do not fix by synonym swap where a shape is capped (the cap counts the swaps).
- Do not add canon to make a fix work; leave a `CANON?`.
- Do not edit a file you have not claimed, and do not run git.

## Done when

- Every finding in the report has one outcome in the fixes log: applied (old → new,
  `file:line`) or declined (reason, opposing line where there is one).
- `engine.frozen check` passes on every touched file; `engine.shapes` shows no new
  OVER; `engine.grammar` shows nothing new; before and after counts are in the log
  with the commands pasted.
- The log's path and the counts (applied, declined) are reported.
