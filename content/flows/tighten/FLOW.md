---
name: tighten
description: Take a finished book through one revision pass end to end - a plan from the writer's brief, the prose tightened from the plan, a read, the verified findings applied, the lead's verify with the person's approval, then the official tag and build. Start it when a pass is requested - "/flow tighten", "start the tightening pass for book 2", "run the revision flow on book 3", "take the book through a draft", "new draft pass".
---

# tighten flow

One revision pass on one book, from the writer's brief to the locked tag. The lead
runs it; one editor per book or part does step 2, one reader step 3, the editor or a
fixer step 4. Complete means the pass is committed, the version row says LOCKED,
the annotated tag is on that commit and the PDF is built under the config's cap.
Every gate below is a thing the engine's functions can refuse (`writer-checks`,
`writer-passlog`, `writer-frozen-check`), except the lead's verify, which a person
approves.

Run it with `/flow tighten`. Every step is closed with
`.rasa/bin/rasa flow done <run> <step> --evidence "…"`; the CLI refuses a step
whose `needs` aren't closed, one without evidence, and `verify` without
`--approved-by <person>`.

Before the run (the lead, and `plan-revision`'s preconditions): the base tag is
named; `python3 -m engine.count <folders>` at the base tag is the before column;
the frozen set is built at the base tag (`engine.frozen build`, held lines by
ruling) and committed with the plan; the rulings are recorded (a question nobody
answered is a `CANON?` question, not a guess); claims are by file name, never a
folder; each member has its own scratch directory.

## Steps

### 1. plan-revision
- skill: /plan-revision
- done when: the plan file exists with the brief verbatim, every thread's quoted sites and options with one recommended, the sequence, the word budget from `engine.count`, the frozen list and the `CANON?` questions; the frozen set for the base tag exists beside it
- evidence: required

Evidence: the plan path and the frozen file path.

### 2. tighten
- skill: /tighten
- done when: every plan edit is applied or declined with a reason; `writer-passlog` is valid on the pass log and its Numbers table equals `engine.count` on the files; `writer-checks` is clean (no new OVER outside dialogue, no new grammar finding, no `!` row from a cut); `writer-frozen-check` is clean or every miss is named under For the lead with the ruling that releases it
- evidence: required

Evidence: the log path and the three functions' result lines.

### 3. read-book
- skill: /read-book
- done when: the report exists with every finding re-read in place, `file:line` and the line verbatim, in Seams / Voice / Grammar order with `CANON?` apart; `writer-checks` run on the files and reported; nothing fixed
- evidence: required

### 4. apply-findings
- skill: /apply-findings
- done when: every finding is verified in the file and applied or declined with a reason in the fixes log; `writer-passlog` is valid on the fixes log; `writer-frozen-check` is clean on the files
- evidence: required

### 5. verify
- needs: apply-findings
- done when: the lead has run `writer-passlog` with the pass commit and the base tag on every log and they agree; `writer-frozen-check` on every chapter is clean or every miss is restored or released by a named ruling; restores are decided; the pass's `CANON?` list is handed to canon propagation; the person has approved the pass
- evidence: required
- approval: person

The lead's step, no skill: the checks are the functions; the approval is the
person's, recorded with `--approved-by <name>` after they actually approve.

### 6. tag-and-build
- skill: /tag-and-build
- done when: the versioning row says LOCKED, the `version` record validates, the annotated tag is on the committed pass, and the PDF is built under `pdf.size_cap_mb` with the tag in its imprint
- evidence: required

Evidence: the tag, the commit and the PDF path with its size.
