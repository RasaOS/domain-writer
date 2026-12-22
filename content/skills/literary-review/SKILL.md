---
name: literary-review
description: The professional editor's pass over one chapter of prose - five passes (structure, character and voice, the line, machine-drafted tics, canon and continuity) against the narrator's voice file, the style guide and the project's canon, with the engine's numbers as evidence, ending in a verdict (PASS or REOPEN) and findings each with file:line. Trigger phrases - "/literary-review <chapter>", "review this chapter", "give chapter 4 the editor's pass", "is this chapter ready", "do a literary review of <file>". Report-only - it writes one findings note and never edits the prose.
---

# /literary-review — the professional editor's pass

One chapter, read as an editor reads it: once straight through as a reader, then with
the pen, through the five passes in `references/review-template.md`. Numbers come from
the engine (`storykit`); judgment comes from the reader. A finding with no `file:line`
is not a finding. The reviewer never rewrites; it names the problem and the direction
of the fix, and says what works, specifically, so the drafter keeps the chapter's own
voice while fixing it.

**Script split:** partial. The numbers (shapes, prose statistics, the narrator's style
rows, grammar) are the engine's and are run, never estimated; every pass's judgment
is the reviewer's.

## Behavior contract

- **The files are the standard, not the reviewer's taste.** Every finding is held
  against a named source: the narrator's voice file, the style guide, the shape caps,
  the spine, a continuity sheet, a character file, a page of another book. A finding
  that cannot name its source is marked `[NOTE]` (taste) and says so.
- **Every finding carries `file:line`**; a canon finding carries both sides, the
  chapter's line and the source's.
- **Story facts come from the project, never from this skill.** The narrator is
  `books[].narrator` for the chapter's folder in `.rasa/local/writer.json`; the
  voice file is `voice_file` in `<styles_dir>/<narrator>.json`; the style guide and
  the period file are the config's `style_guide` and `period_file`; canon is
  `bible/`, `characters/`, `plot/` and `ledgers/`. If any of these is missing the
  review says so and reviews without it; it does not invent a rule.
- **Report-only.** The deliverable is one note (to the lead and the drafter, or into
  the chapter's pass log). The skill never edits the chapter, never rewrites a line
  for the drafter, never commits.
- **Severity is defined, not felt.** `[REOPEN]` is a hard-rule break (the voice
  file's hard rules, canon, a shape OVER its cap); `[FIX IN PLACE]` is certain and
  small (arithmetic, a wrong cite, a missing word); `[NOTE]` is judgment. Most
  serious first.

## Process

1. **Place the chapter.** `python3 -m engine.config` for the project; the chapter's
   folder gives the book and the narrator (`cfg.book_for_folder`). Read, by range:
   the narrator's voice file, the project's shape caps (`<styles_dir>/shapes.json`
   over the engine's defaults), the style guide, the chapter's spine section in
   `plot/` and its continuity sheet in `ledgers/`, the pages of other books the
   sheet cites, and the previous chapter's last page.
2. **Read once as a reader**, no pen. Then again with the pen.
3. **Run the engine** on the chapter and paste the lines you will cite:
   `python3 -m engine.shapes <chapter> -l` (any OVER is a reopen),
   `python3 -m engine.prose_stats <chapter> -l`,
   `python3 -m engine.style check <chapter> --style <narrator>` (the `!` rows),
   `python3 -m engine.grammar <chapter>`. Look at the lines behind every number
   before you report it.
4. **The five passes**, in order, from `references/review-template.md`: structure;
   character and voice; the line; the tics of machine-drafted prose, each checked by
   name; canon and continuity (the hard rules, both sides cited).
5. **Write the deliverable** in the template's block: header with book, chapter,
   title, commit and verdict; the Numbers line; findings by severity; the three best
   lines; anything kept over a cap and why. One note, saved where the project keeps
   reviews (the crew's files folder or the chapter's pass log), path reported.

## What NOT to do

- Do not rewrite a line for the drafter; name the problem and the direction.
- Do not grade against your own taste where a file speaks; do not mark taste as
  anything but `[NOTE]`.
- Do not soften a hard-rule break to avoid a reopen, and do not pad with praise;
  "what works" is one or two specific lines, not a paragraph.
- Do not report a count without having looked at the lines behind it, and do not
  estimate a number the engine can give.
- Do not invent a cap, a rule or a canon fact the project's files do not hold; say
  the file is silent.
- Do not edit the chapter, the voice file, the ledgers or canon; log what needs
  fixing.

## Done when

- One findings note exists, in the template's deliverable shape, with a verdict,
  the Numbers line from the engine's actual runs, every finding carrying
  `file:line` (canon findings both sides), severities in order, and the three best
  lines cited.
- The chapter and every file read are unchanged on disk.
- The lead and the drafter can act on each finding without asking what it means or
  where it is.
