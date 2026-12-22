---
name: tag-and-build
description: Cut an official draft of one book - the version row marked LOCKED, the annotated git tag in the config's tag pattern, the designed PDF (or the lightweight text-only one on request) under the config's size cap, the version record. Trigger phrases - "/tag-and-build <book>", "cut the tag for book 1", "official this draft", "lock and build", "make the PDF for draft 5.2". Writes the version record and the versioning row, creates a tag, writes a PDF; never pushes.
---

# /tag-and-build — lock a draft, tag it, build it

The last step of the `tighten` flow, run by the lead when the person says the
words. A tagged official version is what notes are written against, so the order
is fixed: the row first (and it says LOCKED), the tag on the commit the row names,
the build from that commit, the size checked against the cap. A locked tag is
never rebuilt, re-tagged or moved; the next change is the next minor.

**Script split:** partial. The tag name (`engine.config` `tag_pattern`, the book's
`short`), the version record (`rasa new record version`), the size cap
(`pdf.size_cap_mb`) and the build are deterministic; whether this is the moment to
cut is the person's call, relayed by the lead.

## Behavior contract

- **Only on the person's word.** The lead runs this after the writer says the draft
  is official; an agent never decides a draft is official.
- **The tree is committed first.** Every file of the pass is committed (by path);
  the tag goes on that commit, after the last change. Nothing is tagged with the
  book's files modified in the working tree.
- **The tag name comes from the config:** `tag_pattern` with the book's `short`,
  the pass's major and the next minor (`.0` for the first PDF of a pass; a new
  major opens with the pass's plan file). `engine.config.parse_tag` reads an
  existing one.
- **Row before tag, LOCKED before build.** The versioning file the config names
  gets its History row (tag, date, commit, what changed in a few lines) marked
  **LOCKED**, and a `version` record is written (`rasa new record version <tag>`,
  fields filled); only then the annotated tag (`git tag -a <tag> -m "<what>"`),
  then the build.
- **The build.** The engine's builder when it exists (`engine.build`); until then
  the project's own build step (in the project this skill came from,
  `tools/pdf/build-book.py` reads the tag for its imprint). Designed PDF with plates
  and cover by default; the lightweight text-only render when the person asks for
  it, suffixed `-light`.
- **Size and imprint checked.** The PDF is under `pdf.size_cap_mb`; its imprint
  equals the tag. Over the cap, the build is not delivered: say so and stop.
- **Locked means locked.** Never rebuild, re-tag or move a locked tag; a correction
  is the next minor with its own row.
- **Never pushes.** Tag and files stay local for the person's review.

## Process

1. Confirm the trigger: the person's words that the draft is official, and which
   render (designed or light). Take the book (`engine.config`), the pass's major,
   and the last tag for the book (`git tag -l '<short>-draft-*'`, parsed with
   `parse_tag`) to get the next minor.
2. Check the tree: the book's folders have no uncommitted changes
   (`git status --short <folders>` empty). Refuse otherwise and name the files.
3. Write the History row in the config's versioning file: tag, date, commit, what
   changed since the previous tag, **LOCKED**. Write the `version` record
   (`rasa new record version <tag>`; set `book`, `date`, `commit`, `text_changed`,
   `cover`, `plates`, `locked: true`, `note`).
4. Tag: `git tag -a <tag> -m "<the row's what, in a few lines>"` on the commit the
   row names.
5. Build from that commit with the project's build step (or `engine.build`), the
   version read from the tag; check the size against `pdf.size_cap_mb` and the
   imprint against the tag.
6. Report: the tag, the commit, the row, the PDF path and size, and that nothing was
   pushed.

## What NOT to do

- Do not tag on an agent's own judgment that the draft is "ready".
- Do not tag with the book's files modified or unstaged; commit by path first.
- Do not build before the row says LOCKED, or deliver a PDF over the size cap.
- Do not rebuild, re-tag or move a locked tag; cut the next minor instead.
- Do not invent the tag shape or the cap; both come from the writer config.
- Do not push tags or commits.

## Done when

- The versioning file has the new row marked LOCKED; `notes/`'s `version` record
  for the tag exists and validates under `rasa check`.
- `git tag -l <tag>` shows the annotated tag on the commit the row names.
- The PDF exists, its imprint names the tag, and its size is under the cap.
- The reply gives tag, commit, row, PDF path and size, and says nothing was pushed.
