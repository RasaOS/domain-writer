---
name: plan-revision
description: Turn a writer's literary brief for a finished book (deepen a character, let a quality cost something, add one disagreement) into a scene-level revision plan built only from beats the book already holds, before any editor touches prose. Trigger phrases - "/plan-revision <book>", "plan the revision for book 2", "turn this brief into a plan", "where can this thread grow", "find the beats for the brief". Writes one plan file under the project's notes and nothing else; never edits prose, never commits.
---

# /plan-revision — a brief becomes a plan, from what the book already contains

The first step of the `tighten` flow. It reads the whole book and returns one plan
file: where each thread of the brief already lives (quoted, with `file:line`), two or
three options per thread with drafted lines in the narrator's voice and their cost,
one recommended, the order of the edits, a word budget, the frozen list and the
canon questions. The judgment is literary (which existing beat can carry the thread
without a new subplot); the facts (counts, the frozen set, the book's folders and
files) come from the engine and the writer config.

**Script split:** partial. Counting (`engine.count`), the frozen set
(`writer-frozen-check` / `engine.frozen`), the shape lint on drafted lines
(`engine.shapes`) and the book's folders (`engine.config`) are the engine's; the
plan is written by hand from them.

## Behavior contract

- **One file, nothing else.** The deliverable is `notes/<short>-draft-<n>-plan.md`
  (`short` is the book's short name in the writer config, `n` the pass this plan
  opens). Claim it by name. No prose, canon, voice or ledger file is edited.
- **The brief is quoted verbatim at the top,** in the writer's words.
- **No new subplots, no twists.** A thread is carried by beats already on the page:
  re-angled, extended by a sentence or a paragraph, or by one short new scene only
  where a chapter already has a gap it would fill. Say which of these each option is.
- **Every claim about the book cites `file:line` and quotes the line.** A beat not
  quoted is not in the plan.
- **Frozen is a tool's answer, not a hand grep.** The frozen list comes from the
  frozen set built at the base tag (`writer-frozen-check` / `engine.frozen`), plus
  what the versioning file names as restored by the person the config names as
  `restore_owner`. Anything in it is left or listed with the ruling that releases it.
- **Canon is never invented.** A fact no file holds becomes a `CANON?` question with
  options, never a line in a drafted beat.
- **Drafted lines obey the narrator's style file and the shape caps.** Run
  `python3 -m engine.shapes` on a scratch file of the drafted lines and record the result.
- **Writes a file, never commits.** The plan lands in the working tree for the lead.

## Process

1. **Take the brief** (the request in the writer's words) and the book (id or short
   name; `engine.config` gives its folders, narrator and style file).
2. **Read, in this order:** the book whole, chapter by chapter, by range (the files
   are hard-wrapped); the narrator's style file (`styles_dir`); the character files
   of the people the brief names; the versioning file's rows for the book (what
   `restore_owner` restored by name is frozen); the rulings the item cites.
3. **For each thread of the brief:**
   - *Where it already lives:* every beat, line or object the thread can grow from,
     `file:line`, the line quoted.
   - *Two or three options,* each with the chapters touched, the exact beats changed
     or added (old line quoted, new line drafted in the narrator's voice), the cost in
     words, what it must not disturb (frozen lines, cross-book facts, the ending) and
     the risk (sentiment, explaining, a twist by accident). Recommend one in two sentences.
   - *The reader's experience:* one line each on what the reader feels at the beat and
     what they question.
4. **Then the frame:** the sequence (chapter by chapter, the order the edits go in);
   the word budget (`python3 -m engine.count <folders>` now, the plan's net change;
   the book must not grow by more than five percent); the frozen list for this plan;
   the `CANON?` questions, each with options.
5. **Lint the drafted lines:** put them in a scratch file, run
   `python3 -m engine.shapes <scratch>`, paste the result in the plan.
6. **Write the plan file** and report in one line per thread: the recommended option.

## What NOT to do

- Do not propose a subplot, a new character, a new object or a reveal the book does
  not already contain; the brief forbids them and so does this skill.
- Do not summarise a beat from memory: quote it at `file:line` or leave it out.
- Do not edit prose, canon, voice files or ledgers "while you are there".
- Do not grep for the frozen set by hand; use the frozen set the engine built.
- Do not fill a canon gap with a plausible fact; write the `CANON?` question.
- Do not commit, tag or push.

## Done when

- `notes/<short>-draft-<n>-plan.md` exists with: the brief verbatim; per thread the
  quoted sites, the options with drafted lines, costs, risks and one recommendation,
  the reader's line; the sequence; the word budget with the engine's count; the frozen
  list; the `CANON?` questions with options; the shapes result on the drafted lines.
- Nothing else in the working tree changed.
- The reply names the plan file and the recommended option per thread, one line each.
