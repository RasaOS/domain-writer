# Literary review — the professional editor's pass

The template every review of a chapter follows: any book, any narrator, by a crew editor or by a session running
`/literary-review`. Numbers come from the engine (`python3 -m engine.shapes`, `engine.prose_stats`, `engine.style
check`, `engine.grammar`); judgment comes from the reader. A finding with no `file:line` is not a finding. The
reviewer never rewrites; it names the problem and the direction of the fix.

## Before reading

Read, by range: the narrator's voice file (`voice_file` in `<styles_dir>/<narrator>.json`; the narrator is the
chapter's book's `narrator` in `.rasa/local/writer.json`), the project's sentence-shape caps (`<styles_dir>/shapes.json`
over the engine's defaults), the style guide, the chapter's spine section and continuity sheet, the pages of other
books the sheet cites, and the previous chapter's last page. Then read the chapter once straight through as a reader,
no pen. Then again with the pen.

## Pass 1 — Structure (does the chapter earn its place)

- **Promise and turn.** What does the opening promise; what has changed by the end; where is the turn? A chapter with
  no turn is a summary. Name the line where the turn happens or say there is none.
- **One center.** The chapter's confession / seen thing / day-fact is one thing. If two compete, say which the title
  is about and what the other is doing there.
- **Scene against summary.** Where does it dramatize and where does it report? A reported moment that should be a scene
  (a death, a decision, a first sight) is a structural finding. A scene that should be a sentence (travel, logistics)
  is pacing.
- **Information management.** What does the reader learn, in what order, and does each thing arrive when it should
  (the knowledge curve, reveals pinned to dates, the book's reveal-cadence rules where it has them)? Anything learned
  twice? Anything the reader needed and never got?
- **Entrances and exits.** Does the opening start in motion or clear its throat? Does the ending stop or trail? Does
  the last paragraph trust the scene or explain it?
- **Pointers.** Forward pointers ("I will come to that") counted and under the cap the narrator's voice file sets.
  Each pays a known debt or opens one the spine owns.

## Pass 2 — Character and voice

- **Register.** Is this the narrator in the voice file, line by line, or a general literary voice wearing their name?
  Quote the first line that is not them.
- **Knowledge.** Does the narrator know only what they could (the voice file's knowledge rule and the knowledge
  ledger: only what they saw or were told, with the teller named)? The frame held (the voice file's address rule: who
  is written to, and how often)?
- **Interior against exterior.** Where feeling is reported, could the body or the room carry it instead? Where feeling
  is shown, is it then also explained (telling after showing)?
- **Agency.** Does the narrator act, choose, refuse, or only observe and reflect? A chapter where they do nothing is a
  finding unless the voice file makes stillness the point and the page makes it cost something.
- **Other people.** Is each person on the page the one in `characters/`? Their quirk present without being a checkbox?
  Do they want something in the scene?
- **Dialogue.** Every line does work (advances, reveals, resists). No one says what both already know. Subtext over
  statement. Period-true (the period file; no later idiom). A line of another book quoted verbatim or not at all.

## Pass 3 — The line

- **Shapes.** The engine's shapes run pasted by the drafter; the reviewer counts by hand too. Any OVER is a reopen.
  Name the three worst lines.
- **Rhythm.** `engine.prose_stats`: sentence-length spread (a healthy page has both the five-word sentence and the
  forty-word one, and the median is not the mean); sentence openers (no single opener above a quarter of sentences;
  "I" is the usual offender in first person); paragraphs ending on a sentence of six words or fewer under a quarter.
- **Stock and cliché.** Any image you have read before in another book, or earlier in this one. The chapter's images
  come from its own furniture (its room, weather, objects), not from a drawer of likenesses.
- **Abstraction.** Nouns like *thing*, *something*, *the way*, *a kind of*, *the sense that*. Replace with the object.
- **Filtering.** "I saw / I heard / I felt / I knew" before a perception the reader could simply be given. Under three
  per thousand; a narrator whose voice file makes witnessing the register is the exception and still earns each one.
- **Hedging.** *almost, a little, something like, perhaps, rather, somehow.* Under two per thousand. Commit or cut.
- **Adverbs, intensifiers, doubled adjectives.** Under four per thousand; each one that survives is the only word.
- **Repetition at close range.** The same uncommon word twice within a page unless the repetition is a device. The
  stats tool lists words used four or more times.
- **Tense and pronoun.** The voice file's tense holds (retrospective past; present only where the file allows it).
  Every *she* and *he* has one possible referent.
- **Mechanics.** Em dashes as the style guide rules (zero where it says so); semicolons rare unless the voice file
  gives them to the narrator; italics only for a word as a word or a title; no exclamation marks in narration;
  numerals in words.

## Pass 4 — Tics of machine-drafted prose (check each by name)

1. **The aphoristic close.** Paragraph after paragraph ending on a short declarative that tells the reader what the
   paragraph meant. One per chapter earns its weight.
2. **The triad.** Lists of three where the world had two or five. Rhythmic symmetry that no one speaks in.
3. **"Not X but Y."** The mirrored correction frame. Rare in real voices.
4. **The gloss.** "That is …", "Which is to say …", "What I mean is …": the sentence explaining the sentence before it.
5. **The likeness reflex.** "The way …", "like a man who …", "as if …": a comparison reached for where the thing itself
   would do.
6. **Theme in the mouth.** A character or narrator stating the book's meaning (a line that says what the book is
   about). Allowed once, late, where the voice file says so, and nowhere else.
7. **Over-symmetry.** Openings that rhyme with closings, sections that mirror each other, callbacks every page. The
   reader feels the architecture before the story.
8. **Everything explained.** No image left to work alone; every silence named as a silence; every gesture given its
   meaning in the next clause.
9. **The portentous one-line paragraph.** Used for weight it has not earned.
10. **Uniform affect.** Every paragraph at the same emotional temperature; no plain functional sentence allowed to be
    plain.
11. **Hedged precision.** "Fourteen minutes and some seconds" is a voice; "something like an hour, perhaps less" is a
    hedge. Know which the narrator is.
12. **Catalogue as feeling.** Lists of objects standing in for an emotion the writer has not located.

## Pass 5 — Canon and continuity (the hard rules)

Reopen for: a bible-level fact invented without `CANON?`; a page of an earlier book contradicted (the books in
`.rasa/local/writer.json`, in reading order); a reveal ahead of its date (`plot/`); a narrator knowing what they could
not (`ledgers/knowledge.md`); an anachronism (the period file); a character against their file (`characters/`); a
quoted line altered; a cross-chapter contradiction (count, hour, place, who said what); the frame dropped; one
narrator's device used by another (the voice file's "how they must not sound" table). Cite both sides, `file:line`
each.

## Deliverable (the note to the lead and the drafter)

```
REVIEW <book> ch <n> <title> (<commit>)   VERDICT: PASS | REOPEN
Numbers: words; shapes OVER (which); openers "I" %; short-close %; filters /1k; hedges /1k; pointers n; style rows missed.
1. [REOPEN] <finding>, <file:line>, against <source file:line>. Fix direction: <one clause>.
2. [REOPEN] …
3. [FIX IN PLACE] <small certain errors: arithmetic, a wrong chapter cite, a missing word>
4. [NOTE] <taste, flagged as taste; lead's call where it touches canon>
Three best lines (file:line), so the drafter knows what the chapter is when it is itself.
Kept over cap (if any) and why.
```

Severity: REOPEN is a hard-rule break or an OVER; FIX IN PLACE is certain and small; NOTE is judgment. Most serious
first. Say what works, specifically, in one or two lines: a drafter revising to a list of faults with no north loses
the chapter's own voice.

## What the reviewer never does

Rewrite a line for the drafter. Grade against their own taste instead of the files. Soften a hard-rule break to avoid
a reopen. Pad with praise. Report a count without having looked at the lines behind it.
