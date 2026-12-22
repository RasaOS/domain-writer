#!/usr/bin/env python3
"""storykit engine — sentence-shape lint: recurring constructions per 1,000 prose words, against caps.

A synonym swap keeps the shape ("the way" -> "as/like"; "That is" -> "There is"; "the only" -> "the one";
"I know now" -> "Now I know"), so the swaps are capped too and a pass cannot hide one shape under another.

The caps are data, not code. `references/shapes.default.json` beside this package ships the defaults; a project
overrides or extends them with `<styles_dir>/shapes.json` (styles_dir from the writer config), the same shape
({"shapes": [{"name", "regex", "cap"}, ...]}), merged by name: a project's entry replaces the default of the same
name, a new name is appended, and a cap of null drops that shape. `--caps FILE` uses one file alone (an A/B, a test).
Headers and <!-- --> comments are stripped first (`count.prose`, the one stripper); a construction counts
case-insensitively.

Usage: python3 -m engine.shapes <file.md> [more files] [-l] [--json] [--caps FILE] [--root DIR]
  -l lists the lines of every over-cap pattern. Exit 0 ok, 1 a file could not be read, 2 usage, 3 refused (no
  writer config and no --caps; a caps file that is not the shape above).
From a skill or function:
    from engine import shapes
    caps = shapes.load_caps()                 # defaults + the project's override, through the config
    shapes.check(text, caps)                  # -> {"words": W, "shapes": {name: {"hits", "rate", "cap", "over", "lines"}}}
"""
import argparse
import json
import os
import re
import sys

from . import config, count

DEFAULT_CAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "shapes.default.json")
OVERRIDE_NAME = "shapes.json"


class CapsError(Exception):
    """A caps file is missing or not {"shapes": [{"name", "regex", "cap"}, ...]}."""


def read_caps(path):
    """[(name, regex, cap)] from one caps file; CapsError naming the path and the fault."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except OSError as e:
        raise CapsError(f"caps file {path}: {e.strerror}")
    except ValueError as e:
        raise CapsError(f"caps file {path}: invalid JSON ({e})")
    rows = data.get("shapes") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise CapsError(f'caps file {path}: expected {{"shapes": [...]}}')
    out = []
    for i, r in enumerate(rows):
        if not isinstance(r, dict) or not isinstance(r.get("name"), str):
            raise CapsError(f'caps file {path}: shapes[{i}] needs a "name"')
        cap = r.get("cap")
        if cap is not None and (isinstance(cap, bool) or not isinstance(cap, (int, float))):
            raise CapsError(f'caps file {path}: shapes[{i}] "{r["name"]}" cap must be a number or null')
        rx = r.get("regex")
        if cap is not None:
            if not isinstance(rx, str):
                raise CapsError(f'caps file {path}: shapes[{i}] "{r["name"]}" needs a "regex"')
            try:
                re.compile(rx)
            except re.error as e:
                raise CapsError(f'caps file {path}: shapes[{i}] "{r["name"]}" regex: {e}')
        out.append((r["name"], rx, cap))
    return out


def merge(base, override):
    """base rows with override rows applied by name: replace, append, or drop (cap null)."""
    rows = list(base)
    for name, rx, cap in override:
        idx = next((i for i, r in enumerate(rows) if r[0] == name), None)
        if cap is None:
            if idx is not None:
                del rows[idx]
        elif idx is None:
            rows.append((name, rx, cap))
        else:
            rows[idx] = (name, rx, cap)
    return [r for r in rows if r[2] is not None]


def load_caps(caps_file=None, root=None):
    """The caps in force: `caps_file` alone when given; else the defaults merged with the project's
    <styles_dir>/shapes.json when the project has one. Needs the writer config for the second path (ConfigError)."""
    if caps_file:
        return merge(read_caps(caps_file), [])
    base = read_caps(DEFAULT_CAPS)
    cfg = config.load(root)
    override = cfg.abspath(os.path.join(cfg.styles_dir, OVERRIDE_NAME))
    if os.path.isfile(override):
        return merge(base, read_caps(override))
    return merge(base, [])


def check(text, caps, listing=False):
    """Hits, rate per 1,000 prose words and over/under for each shape; `lines` filled for over-cap shapes with listing."""
    txt = count.prose(text)
    w = max(1, len(txt.split()))
    out = {}
    for name, rx, cap in caps:
        hits = list(re.finditer(rx, txt, re.I))
        rate = 1000 * len(hits) / w
        row = {"hits": len(hits), "rate": rate, "cap": cap, "over": rate > cap}
        if listing and row["over"]:
            lines = []
            for m in hits:
                s = txt.rfind('\n', 0, m.start()) + 1
                e = txt.find('\n', m.end())
                e = len(txt) if e < 0 else e
                lines.append(txt[s:e].strip()[:160])
            row["lines"] = lines
        out[name] = row
    return {"words": w, "shapes": out}


def report(path, result, listing):
    print(f'== {path}  ({result["words"]:,} prose words)')
    for name, row in result["shapes"].items():
        flag = 'OVER' if row["over"] else 'ok  '
        print(f'  {flag} {name:36s} {row["hits"]:4d}  {row["rate"]:5.2f}/1k  (cap {row["cap"]})')
        if listing and row["over"]:
            for line in row.get("lines", []):
                print('        ' + line)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Recurring sentence shapes per 1,000 prose words, against caps.")
    ap.add_argument("files", nargs="+", help="manuscript files")
    ap.add_argument("-l", "--list", action="store_true", help="list the lines of every over-cap shape")
    ap.add_argument("--json", action="store_true", help='print {"files": {path: {"words", "shapes"}}, "caps": [...]}')
    ap.add_argument("--caps", metavar="FILE", help="use this caps file alone (no defaults, no project override)")
    ap.add_argument("--root", help="the project root (default: walk up from the cwd, or WRITER_ROOT)")
    a = ap.parse_args(argv)
    try:
        caps = load_caps(a.caps, a.root)
    except (CapsError, config.ConfigError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 3
    results = {}
    for f in a.files:
        try:
            with open(f, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as e:
            print(f"shapes: {f}: {e.strerror}", file=sys.stderr)
            return 1
        results[f] = check(text, caps, a.list)
    if a.json:
        print(json.dumps({"files": results, "caps": [{"name": n, "regex": rx, "cap": c} for n, rx, c in caps]},
                         indent=1, ensure_ascii=False))
    else:
        for f, r in results.items():
            report(f, r, a.list)
    return 0


if __name__ == "__main__":
    sys.exit(main())
