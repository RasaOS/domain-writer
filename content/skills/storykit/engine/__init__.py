"""storykit engine — the writing domain's deterministic checks, one module each, all reading the project's
writer config through `engine.config` and one prose stripper, `engine.count.prose_lines`. No story facts live in code.

Modules: config (the writer config loader), count (the one prose counter), frozen (the frozen set of a book),
passlog (validate a pass log and total its numbers), shapes (constructions against caps), prose_stats (the
literary-review numbers), grammar (objective errors), style (a narrator's measurable rows against a style file).
Run one with `python3 -m engine.<module> --help`."""
__all__ = ["config", "count", "frozen", "passlog", "shapes", "prose_stats", "grammar", "style"]
