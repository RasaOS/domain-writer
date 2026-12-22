"""storykit engine — the writing domain's deterministic checks, one module each, all reading the project's
writer config through `engine.config` and one prose stripper, `engine.count.prose_lines`. No story facts live in code.

Modules: config (the writer config loader), count (the one prose counter), frozen (the frozen set of a book),
passlog (validate a pass log and total its numbers). Run one with `python3 -m engine.<module> --help`."""
from . import config  # noqa: F401

__all__ = ["config", "count", "frozen", "passlog"]
