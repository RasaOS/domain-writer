# Reader's report — <book title> (<narrator>), after <pass / tag>

Reader: <who>. Date: <YYYY-MM-DD>. Chapters read: <all | NN-NN>. Voice file: `<voice_file>`. Pass log read:
`<path>`. Frozen set: `<path or none>`. Engine runs pasted at the end.

Counts: seams <n> (reopen-level <n>), voice <n>, grammar <n>. Three worst findings:
1. …
2. …
3. …

## 1. Seams

Severity first: a contradiction or a fact ahead of its date, then the rest.

- **<file:line>** "<the line, verbatim>" — disagrees with <file:line> "<the other line>". Recast: "<in the
  narrator's voice>" | cut.
- **<file:line>** "<a callback>" — origin cut at <pass log cite>; grep `<phrase>` across the books: <n> hits. Recast | cut.

## 2. Voice

Against `<voice_file>`, rule by rule.

- **<file:line>** "<verbatim>" — rule <n> (<rule text, short>). Recast: "…".
- Measured rows (`engine.style check`): <row> <value> ! (target <t>), lines: <file:line>, …
- Shapes (`engine.shapes`): <shape> <n>/1k (cap <c>): <file:line>, …

## 3. Grammar

Objective errors only.

- **<file:line>** "<verbatim>" — <doubled word | broken sentence | stray space | tense slip | unmatched quote>. Recast: "…".

## CANON?

- <question the reading raised that only the writer can answer; options>

## Engine runs

```
$ python3 -m engine.style check <chapters> --style <narrator>
…
$ python3 -m engine.shapes <chapters>
…
$ python3 -m engine.grammar <chapters>
…
```
