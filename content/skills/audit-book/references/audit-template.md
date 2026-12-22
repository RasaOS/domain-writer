# Book audit — <book title> (<narrator>), before Draft <n>

Auditor: <who>. Date: <YYYY-MM-DD>. Book: `<id>` (`<short>`), folders `<from .rasa/local/writer.json>`. Voice file:
`<voice_file>`. Base tag: `<tag>`. Read by range, every claim quoted with `file:line`; counts from `engine.count`.

## 1. Numbers

| Part / folder | Chapters | Words now | Proposed | Saved | Folds |
|---|---|---|---|---|---|
| … | | | | | |
| Book | | | | | |

Command and output pasted:

```
$ python3 -m engine.count <folders> --json
…
```

Mechanical rows (`engine.shapes`, `engine.style check --style <narrator>`): any OVER, any `!` row, with the chapters.

## 2. Fat: the kinds

Start from `references/fat-kinds.md`; add the kinds this narrator brings. For each kind: paragraphs found, three
verbatim examples with `file:line`, estimated words.

1. **<kind>.** "<example>" (<file:line>); "<example>" (<file:line>); "<example>" (<file:line>). ~<n> paragraphs, ~<n> words.
2. …

## 3. Later canon: present, absent, contradicted

Every fact from the other books, the bible and the rulings record that this book should carry or must not contradict,
and whatever the project's inconsistencies file lists open for it.

| Fact | Source (file:line) | Status in this book (present / absent / contradicted, with the line) | Proposed fix (one sentence) |
|---|---|---|---|
| … | | | |

Found while reading (not canon): clarity slips, stale indexes, anything for the lead that is not a finding above.

## 4. Pace through the narrator's voice: the levers

Each lever is one before/after from the text, in this narrator's register (the voice file); the appendix holds more.

1. **<lever>.** <file:line> "<before>" → "<after>"
2. …

## 5. Scenes to fold or cut whole

| Scene | The beat it carries | Where the beat lands instead |
|---|---|---|
| … | | |

## 6. Lines that must not move

From `python3 -m engine.frozen build <folders> <base-tag>` (quoted by another book, chapter closes, dialogue, the
restore owner's restores from the versioning file) plus what the reader knows a later book quotes. List the counts
and the entries that need a reader's eye (a generic six-word match is still frozen until read).

## 7. Questions only the writer can answer (CANON?)

1. **CANON?** <question>. (a) … (b) … (c) …
2. …

## 8. Appendix: per chapter

| Chapter | Words | Proposed | Kinds of fat found | Canon notes |
|---|---|---|---|---|
| … | | | | |

## Three biggest findings

1. …
2. …
3. …
