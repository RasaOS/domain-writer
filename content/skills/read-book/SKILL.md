---
name: read-book
description: A fresh read of one book (or a named set of chapters) after an editing pass, in three passes - seams (continuity inside the book and against the other books, dangling callbacks), voice (the narrator's voice file rule by rule), grammar (objective errors) - every finding with file:line, the line quoted verbatim, the rule or the other line it disagrees with, and a proposed recast or "cut". Trigger phrases - "/read-book <book>", "read book 2 after the pass", "fresh read for seams", "check the Fairway for dangling callbacks", "reader pass on chapters 4 to 7". Writes one report; edits no manuscript file.
---

# /read-book — the reader after a pass

A pass has just cut and recast; something later may have leaned on a line that is
gone. One reader reads the book (or the chapters the item names) as a fresh reader
with the voice file open and writes one report in three sections, from
`references/read-template.md`. The reader never edits; `/apply-findings` verifies and
applies. Readers before you were wrong about one claim in five: re-read the line in
place before you write it down, and grep before you call a callback dangling.

**Script split:** partial. The grammar pass starts from `engine.grammar`; the voice
rows from `engine.style check`; the cross-book grep runs over the config's folders.
Seams and voice are the reader's.

## Behavior contract

- **Report only.** One report file (the project's reviews folder, `notes/reviews/`
  by convention, or the crew's files folder), path reported; no manuscript file is
  touched; never commits.
- **Story facts from the project.** The book, its folders and narrator from
  `.rasa/local/writer.json` (`books[]`); the voice file from `voice_file` in
  `<styles_dir>/<narrator>.json`; the other books' folders (`cfg.folders()`) are
  what the cross-book grep covers, since the project's books quote one another.
- **Every finding:** `file:line`, the line quoted verbatim, the rule or the other line
  it disagrees with (`file:line` too), and a proposed recast in the narrator's voice
  or "cut". Severity first: reopen-level (a contradiction, a fact ahead of its date),
  then voice, then grammar.
- **No new canon.** A question goes under `## CANON?`, never into a finding.
- **Verified before written.** Re-read the cited line in place; grep the phrase
  across the config's folders before calling a callback dangling.

## Process

1. Place the book: `python3 -m engine.config`; folders and narrator from the config;
   read the voice file by range, the pass's log (what was cut and why) and its frozen
   set if the item names them.
2. **Seams.** Read the chapters in order as a reader. Note every fact, time, place,
   name or object that disagrees with another line of the same book, and every
   dangling reference ("as I said", "the second time", a callback with no origin);
   grep the config's folders for the name or phrase before writing it down. Check
   against the other books where this one quotes them.
3. **Voice.** The narrator's voice file rule by rule: register, tense frame, banned
   words and shapes (`python3 -m engine.shapes <chapters>`), the knowledge curve (no
   fact ahead of its date; another narrator's interior never in this one's mouth),
   the measurable rows (`python3 -m engine.style check <chapters> --style
   <narrator>`; look at the lines behind each `!`).
4. **Grammar.** `python3 -m engine.grammar <chapters>` first, then the eye: doubled
   words, broken sentences, stray spaces, tense slips, unmatched quotes. Objective
   errors only.
5. Write the report from the template; finish by naming the path, the counts per
   section and the three worst findings in one line each.

## What NOT to do

- Do not edit a manuscript file, the voice file or canon; the report is the
  deliverable.
- Do not write a finding you have not re-read in place, and do not call a callback
  dangling without the grep.
- Do not grade voice against your own ear where the voice file speaks; cite the rule.
- Do not propose new canon in a finding; ask under `## CANON?`.
- Do not read a directory whole or paste chapters into the report; by range, quoted
  lines only.
- Do not run git.

## Done when

- One report exists in the template's three sections, every finding with `file:line`,
  the verbatim line, the rule or opposing line, and a recast or "cut"; severities in
  order; `## CANON?` holds the questions.
- Every manuscript file is unchanged on disk.
- The path, the counts per section and the three worst findings are reported in one
  line each.
