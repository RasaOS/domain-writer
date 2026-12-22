#!/usr/bin/env python3
"""Prose word count for manuscript files: the one counter every log, plan and check quotes.

Prose = the text after every HTML comment (<!-- ... -->, including comments that span lines) and every line that
starts with '#' (a header) is removed; words = whitespace-separated tokens of what is left. frozen and passlog import
prose_lines() from here, so nobody rewrites the stripper. A '<!--' with no '-->' runs to the end of the file, as in
HTML; the counter says so on stderr, because the rest of that file is then not counted.

Usage: python3 -m engine.count <file-or-folder ...> [--at <git-ref>] [--json]
  A folder stands for its chapter files (the config's chapter_pattern, sorted; a README is not prose). --at reads each
  path from a git ref (a tag, a commit) instead of the working tree, so a log's 'before' column can be reproduced.
  Paths may be given from any directory inside the project: git refs are resolved against the project root (the
  folder holding .rasa/local/writer.json), and --at prints paths from the root.

Logic moved unchanged from a project's tools/count.py; the chapter pattern and the project root come from the writer
config (engine.config) instead of code."""
import argparse, json, os, subprocess, sys

from . import config as _config

_cfg = None


def cfg():
    """The project's writer config, loaded once (WRITER_ROOT, or walking up from the cwd)."""
    global _cfg
    if _cfg is None:
        _cfg = _config.load()
    return _cfg


def is_chapter(name):
    return bool(cfg().chapter_re.match(name))


def git(*args):
    """stdout of a git command run at the project root; RuntimeError with git's stderr on failure."""
    out = subprocess.run(['git', '-C', root(), *args], capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(f'git {" ".join(args)}: {out.stderr.strip()}')
    return out.stdout


def root():
    return cfg().root


def repo_path(p):
    """A path as git names it: relative to the project root, forward slashes, no trailing slash."""
    return os.path.relpath(os.path.abspath(p), root()).replace(os.sep, '/').rstrip('/')


def prose_lines(text):
    """[(lineno, text)] of the prose lines: 1-based line numbers of the original file, each line stripped, with
    comments (including ones that span lines) and '#' header lines removed. Blank lines are not returned."""
    out, depth = [], 0
    for n, line in enumerate(text.split('\n'), 1):
        kept = []
        i = 0
        while i < len(line):
            if depth:
                j = line.find('-->', i)
                if j < 0:
                    i = len(line); break
                depth, i = 0, j + 3
            else:
                j = line.find('<!--', i)
                if j < 0:
                    kept.append(line[i:]); break
                kept.append(line[i:j]); depth, i = 1, j + 4
        s = ''.join(kept).strip()
        if s and not s.startswith('#'):
            out.append((n, s))
    return out


def paragraphs(text):
    """[(first_lineno, text)] of the prose paragraphs: runs of consecutive prose lines (by line number) joined with
    one space; any gap (a blank line, a header, a comment-only line) starts a new paragraph. Built on prose_lines, so
    what this groups is what count counts."""
    out, last = [], None
    for n, line in prose_lines(text):
        if last is not None and n == last + 1:
            out[-1] = (out[-1][0], out[-1][1] + ' ' + line)
        else:
            out.append((n, line))
        last = n
    return out


def prose(text):
    """The prose of a manuscript file as one string, one prose line per line."""
    return '\n'.join(l for _, l in prose_lines(text))


def count(text):
    return len(prose(text).split())


def unterminated(text):
    """Line number of a '<!--' that no '-->' closes, or None."""
    depth, where = 0, None
    for n, line in enumerate(text.split('\n'), 1):
        i = 0
        while True:
            j = line.find('-->' if depth else '<!--', i)
            if j < 0:
                break
            depth, where, i = (0, None, j + 3) if depth else (1, n, j + 4)
    return where


def read(path, ref=None):
    """The text of a file in the working tree (path from any directory), or at a git ref (path from the project
    root, as expand() names them)."""
    if ref is None:
        with open(path, encoding='utf-8') as fh:
            text = fh.read()
    else:
        try:
            text = git('show', f'{ref}:{path}')
        except RuntimeError as e:
            raise FileNotFoundError(f'{ref}:{path}: {e}')
    n = unterminated(text)
    if n is not None:
        print(f'engine.count: {path}: <!-- at line {n} is never closed; the rest of the file is not counted', file=sys.stderr)
    return text


def expand(paths, ref=None):
    """Folders become their chapter files (at the ref when given, named from the project root); files pass through."""
    files = []
    for p in paths:
        p = p.rstrip('/')
        if ref is None:
            if os.path.isdir(p):
                files += sorted(os.path.join(p, f) for f in os.listdir(p) if is_chapter(f))
            else:
                files.append(p)
        else:
            rp = repo_path(p)
            try:
                listed = git('ls-tree', '--name-only', ref, '--', rp + '/').split('\n')
            except RuntimeError:
                listed = []
            names = [n for n in listed if is_chapter(os.path.basename(n))]
            files += sorted(names) if names else [rp]
    return files


def count_files(paths, ref=None):
    """[(path, words)] for the expanded paths; raises FileNotFoundError on a missing one."""
    return [(f, count(read(f, ref))) for f in expand(paths, ref)]


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python3 -m engine.count', description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('paths', nargs='+', help='manuscript files or folders')
    ap.add_argument('--at', metavar='REF', help='read the files from this git ref instead of the working tree')
    ap.add_argument('--json', action='store_true', help='print {"files": {path: words}, "total": n}')
    a = ap.parse_args(argv)
    try:
        rows = count_files(a.paths, a.at)
    except _config.ConfigError as e:
        sys.exit(f'engine.count: refused: {e}')
    except FileNotFoundError as e:
        sys.exit(f'engine.count: {e}')
    total = sum(w for _, w in rows)
    if a.json:
        print(json.dumps({'ref': a.at, 'files': {f: w for f, w in rows}, 'total': total}, indent=1))
        return
    for f, w in rows:
        print(f'{w:>8,}  {f}')
    if len(rows) > 1:
        print(f'{total:>8,}  total ({len(rows)} files)')


if __name__ == '__main__':
    main()
