# <Book> Draft <n> fixes (<who>, <YYYY-MM-DD>)

Report applied: `<path of the reader's or reviewer's report>`. Frozen set: `<path>`. Files touched: `<list>`.
Applied <n> (plus <n> whitespace), declined <n>. Shapes: <no new OVER | which, and why kept>. Grammar: <nothing new |
what>. Frozen check: <pass | the anchors and what was done>.

## Applied (old -> new)

- <ch>:<line> "<old>" -> "<new>" (<reason, and what was verified: the other line, the grep>).
- <ch>:<line> cut "<old>" (<reason>).
- …

## Declined

- <ch>:<line> <the claim>: <the line that refutes it, file:line>; <the voice-file rule or the writer's call>. No change.
- …

## Checks

```
$ python3 -m engine.count <files> --json     (before)
…
$ python3 -m engine.count <files> --json     (after)
…
$ python3 -m engine.frozen check <files> <frozen.md>
…
$ python3 -m engine.shapes <files>
…
$ python3 -m engine.grammar <files>
…
```

## For the lead / the writer

- <a fix the lead may want to revert, with the line>; <a CANON? the report raised>.
