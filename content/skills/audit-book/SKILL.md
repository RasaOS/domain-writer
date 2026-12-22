---
name: audit-book
description: Audit one finished book end to end before a tightening draft - fat by kind with verbatim examples, later canon present/absent/contradicted, pace levers in the narrator's own voice, scenes to fold, lines that must not move, CANON? questions, a per-chapter appendix - every claim quoted with file:line and every number from the engine. Trigger phrases - "/audit-book <book>", "audit book 2", "what fat is in the Fairway", "is book 3 ready for a tightening pass", "run the book audit". Writes one audit file outside the manuscript; edits nothing else.
---

# /audit-book — the book audit before a tightening draft

One reader, one finished book, one audit file in eight sections, from the template in
`references/audit-template.md`. The audit is the plan's evidence: an applier tightens
from its appendix, a canon editor works from its canon table, the writer answers its
questions. Rough is allowed; a claim without a quote and a `file:line` is not a
finding. Counts come from the engine, never from the reader's head.

**Script split:** partial. Numbers (`engine.count`, `engine.shapes`, `engine.style
check`, `engine.frozen build` for the lines that must not move) are run, never
estimated; the kinds of fat, the pace levers and the fold proposals are the reader's.

## Behavior contract

- **Read the whole book, by range** (`sed -n a,bp`), and the pages of the other books
  it must agree with; never a whole directory at once. Quote verbatim; re-read the
  line in place before writing it down (readers before you were wrong about one
  claim in five).
- **Story facts from the project.** The book, its folders and narrator come from
  `.rasa/local/writer.json` (`books[]`); the voice file from `voice_file` in
  `<styles_dir>/<narrator>.json`; canon from `bible/`, `characters/`, `plot/`,
  `ledgers/`; the rulings record from the config's `rulings` path (when set) and the
  project's inconsistencies file where it has one; restores from the config's
  `versioning` file and `restore_owner`. The fat kinds start from
  `references/fat-kinds.md` and grow by what this narrator adds.
- **Every number from a script.** Words per chapter and for the book are
  `python3 -m engine.count <folders> --json`; the command and its output are pasted.
- **No new canon.** A fact the files do not hold is a `CANON?` question with two or
  three options, never a proposal stated as fact.
- **Writes one file**, outside the manuscript (the crew's files folder, or
  `notes/audits/` by the project's convention), path reported. Edits nothing else;
  never commits.

## Process

1. Place the book: `python3 -m engine.config`; `cfg.book(<id|short>)` gives folders,
   narrator, title. Read the voice file, the style guide, the spine for this book in
   `plot/`, the open items for it in the project's inconsistencies file, the rulings
   record if the config names one.
2. Numbers: `engine.count` per chapter and total; `engine.shapes` and `engine.style
   check --style <narrator>` over the folders for the mechanical rows the template's
   Numbers section asks for. Paste commands and output.
3. Read the book end to end with the pen, noting fat by kind (three verbatim examples
   each with `file:line`, paragraphs counted, words estimated), later canon (every
   fact from the other books, the bible and the rulings this book should carry or
   must not contradict), pace levers (before and after in the narrator's register),
   scenes to fold or cut whole (the beat each carries and where it lands).
4. Lines that must not move: `python3 -m engine.frozen build <folders> <base-tag>`
   (quoted by another book, chapter closes, dialogue, the restore owner's restores)
   plus what the reader knows a later book quotes; grep a six-word phrase across the
   config's folders before calling a line unquoted.
5. Questions only the writer can answer, marked `CANON?`, with options.
6. Appendix: the per-chapter table (chapter, words, proposed words, kinds of fat,
   canon notes). Write the file from the template; report the path and the three
   biggest findings in one line each.

## What NOT to do

- Do not claim a line you have not re-read in place; do not count in your head.
- Do not propose canon; ask it as `CANON?`.
- Do not edit the manuscript, the bible, the characters, the plot or the voice files;
  the audit is evidence for others' items.
- Do not read a directory whole or paste a chapter into the audit; by range, quoted
  lines only.
- Do not borrow another narrator's levers: pace is proposed in this narrator's voice
  file's register.
- Do not run git.

## Done when

- One audit file exists in the template's eight sections, every claim quoted with
  `file:line`, the count commands and their output pasted, the canon table with
  source and status per fact, `CANON?` questions with options, the per-chapter
  appendix complete for every chapter of the book.
- The manuscript and canon files are unchanged on disk.
- The three biggest findings are reported in one line each with the file's path.
