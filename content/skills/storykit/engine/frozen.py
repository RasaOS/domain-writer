#!/usr/bin/env python3
"""The frozen set of a book: the lines an editing pass must not change, built once from the base tag and checked by
text (not by line number) after the pass.

  python3 -m engine.frozen build <book-folder ...> <base-tag> [--others-at HEAD] [--out PATH] [--window 6] [--json]
      Reads the book's chapter files at the git tag and writes <frozen_dir>/<book>-<tag>.md with these sections:
        Quoted by another book   every span of the book that another manuscript folder repeats, found by sliding a
                                 six-word window (--window) over every prose line and looking it up in the other
                                 books; overlapping windows are merged into one span. The other books are read at
                                 --others-at (default HEAD, the books as they stand now), not at the base tag: a
                                 base tag can be days and three drafts behind, with scenes folded and renamed
                                 since, and a line another book has quoted from this one since the tag is frozen too.
                                 The cites on these entries are line numbers at --others-at.
        Chapter closes           the last prose line of every chapter
        Dialogue                 every line that carries speech ("..." or `said: ...`): the anchor is the first six
                                 words of the speech, so a trim of the narration round it passes and a change to the
                                 words spoken fails
        <restore_owner> restores lines the restore owner restored by name in the versioning file (History rows for
                                 this book whose note says "restored"), found in the files at the tag
        Held                     whole lines a ruling or the plan holds, given as --hold NN:LINE (chapter prefix or
                                 file name, and the tag's line number), e.g. --hold 06:67 --hold 20:179
      Every entry: path:line at the tag, the kind in brackets, and the anchor text on a `>` line. A six-word match is
      often a generic phrase two narrators share; --min-words 8 keeps only the longer spans, at the cost of missing a
      short quoted line. The default is six.
  python3 -m engine.frozen check <file ...> <frozen.md> [--json]
      For each file, every entry of the frozen set for it is searched in the file's current text (whitespace
      normalised). Exit 1 and name each anchor no longer present.

Prose lines come from engine.count (the one counter), so what this freezes is what that counts. The book's short
name, the manuscript root, the versioning file, the frozen folder and the restore owner come from the writer config
(engine.config). Run from any directory in the project. Logic moved unchanged from a project's tools/frozen.py."""
import argparse, datetime, json, os, re, sys

from . import count
from . import config as _config

TOKEN = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?")
QUOTED = re.compile(r'"([^"]+)"|“([^”]+)”')
SAID = re.compile(r'\b(?:said|says|say|asked|asks|answered|answers|wrote|whispered|shouted|called|told (?:him|her|me|you|them))'
                  r'(?: [a-z]+){0,3}: (\S.*)$')
ENTRY = re.compile(r'^- (\S+?):(\d+) \[([^\]]*)\]')


def git(*args):
    try:
        return count.git(*args)
    except RuntimeError as e:
        sys.exit(f'engine.frozen: {e}')


def show(path, ref):
    try:
        return count.read(path, ref)
    except FileNotFoundError as e:
        sys.exit(f'engine.frozen: {e}')


def chapters_at(ref, folders):
    """Chapter files (project-root paths) under the folders at the ref."""
    return [p for p in count.expand(folders, ref) if count.is_chapter(os.path.basename(p))]


prose_lines = count.prose_lines


def norm(s):
    return ' '.join(s.split())


def book_short(folders):
    """The config's short name for the book these (project-relative) folders belong to."""
    book = count.cfg().book_for_folder(folders[0])
    if book is None:
        sys.exit(f'engine.frozen: {folders[0]} is not a folder of any book in {count.cfg().path}')
    return book.short


def rel(path):
    prefix = count.cfg().manuscript_root.rstrip('/') + '/'
    return path[len(prefix):] if path.startswith(prefix) else path


def quoted_spans(book_files, other_files, ref, window, min_words):
    """Spans of the book's prose that another folder (read at ref) repeats, by six-word (window) lookup."""
    index = {}
    for path in other_files:
        for n, line in prose_lines(show(path, ref)):
            toks = [t.lower().replace('’', "'") for t in TOKEN.findall(line)]
            for i in range(len(toks) - window + 1):
                index.setdefault(tuple(toks[i:i + window]), []).append(f'{rel(path)}:{n}')
    entries = []
    for path, text in book_files.items():
        for n, line in prose_lines(text):
            ms = list(TOKEN.finditer(line))
            toks = [m.group().lower().replace('’', "'") for m in ms]
            hit = [None] * len(toks)
            for i in range(len(toks) - window + 1):
                src = index.get(tuple(toks[i:i + window]))
                if src:
                    for k in range(i, i + window):
                        hit[k] = (hit[k] or set()) | set(src)
            i = 0
            while i < len(toks):
                if hit[i] is None:
                    i += 1; continue
                j, src = i, set()
                while j < len(toks) and hit[j] is not None:
                    src |= hit[j]; j += 1
                anchor = line[ms[i].start():ms[j - 1].end()]
                if j - i >= min_words:
                    entries.append((rel(path), n, 'quoted by ' + ', '.join(sorted(src)[:4]) + (' ...' if len(src) > 4 else ''), anchor))
                i = j
    return entries


def closes(book_files):
    out = []
    for path, text in book_files.items():
        pl = prose_lines(text)
        if pl:
            n, line = pl[-1]
            out.append((rel(path), n, 'close', line))
    return out


def speech_of(line):
    """The spoken text of a line, or None."""
    parts = [a or b for a, b in QUOTED.findall(line)]
    if parts:
        return ' '.join(parts)
    m = SAID.search(line)
    return m.group(1) if m else None


def first_words(s, k=6):
    ms = list(TOKEN.finditer(s))
    if not ms:
        return s.strip()
    end = ms[min(k, len(ms)) - 1].end()
    return s[ms[0].start():end]


def dialogue(book_files, window):
    out = []
    for path, text in book_files.items():
        for n, line in prose_lines(text):
            sp = speech_of(line)
            if sp:
                out.append((rel(path), n, 'dialogue', first_words(sp, window)))
    return out


def restores(book_files, short, versioning=None):
    """Lines the restore owner restored by name: quoted strings after 'restored' in versioning History rows for this
    book. The versioning file is the config's unless given."""
    found, missing = [], []
    versioning = os.path.join(count.root(), versioning or count.cfg().versioning)
    if not os.path.exists(versioning):
        return found, missing
    for row in open(versioning, encoding='utf-8'):
        cells = [c.strip() for c in row.strip().strip('|').split('|')]
        if len(cells) < 4 or not cells[0].startswith(short + '-'):
            continue
        note = cells[3]
        m = re.search(r'restor', note, re.I)
        if not m:
            continue
        for a, b in QUOTED.findall(note[m.start():]):
            q = (a or b).rstrip('.').rstrip('…').strip()
            if q.endswith('...'):
                q = q[:-3].rstrip()
            if not q:
                continue
            where = None
            for path, text in book_files.items():
                for n, line in prose_lines(text):
                    if q in line:
                        where = (rel(path), n); break
                if where:
                    break
            if where:
                found.append((where[0], where[1], f'restored at {cells[0]}', q))
            else:
                missing.append((cells[0], q))
    return found, missing


def held(book_files, holds):
    """Whole lines named NN:LINE (chapter prefix or file name) at the tag."""
    out = []
    for h in holds:
        name, _, ln = h.rpartition(':')
        if not ln.isdigit():
            sys.exit(f'engine.frozen: --hold wants NN:LINE, got {h!r}')
        paths = [p for p in book_files if os.path.basename(p).startswith(name) or os.path.basename(p) == name]
        if len(paths) != 1:
            sys.exit(f'engine.frozen: --hold {h}: {len(paths)} chapter files match {name!r}')
        lines = {n: t for n, t in prose_lines(book_files[paths[0]])}
        if int(ln) not in lines:
            sys.exit(f'engine.frozen: --hold {h}: line {ln} of {paths[0]} is not a prose line at this tag')
        out.append((rel(paths[0]), int(ln), 'held', lines[int(ln)]))
    return out


def build(a):
    cfg = count.cfg()
    tag = a.tag
    commit = git('rev-parse', '--short', tag).strip()
    others_commit = git('rev-parse', '--short', a.others_at).strip()
    folders = [count.repo_path(f) for f in a.folders]
    short = book_short(folders)
    book_paths = chapters_at(tag, a.folders)
    if not book_paths:
        sys.exit(f'engine.frozen: no chapter files under {folders} at {tag}')
    book_files = {p: show(p, tag) for p in book_paths}
    others = [n for n in git('ls-tree', '-r', '--name-only', a.others_at, '--', cfg.manuscript_root.rstrip('/') + '/').split('\n')
              if count.is_chapter(os.path.basename(n)) and os.path.dirname(n) not in folders]
    sections = [('Quoted by another book', quoted_spans(book_files, others, a.others_at, a.window, a.min_words)),
                ('Chapter closes', closes(book_files)),
                ('Dialogue', dialogue(book_files, a.window))]
    found, missing = restores(book_files, short)
    sections.append((f'{cfg.restore_owner} restores', found))
    if a.hold:
        sections.append(('Held by ruling or plan', held(book_files, a.hold)))
    out = a.out or os.path.join(cfg.root, cfg.frozen_dir, f'{short}-{tag}.md')
    if a.json:
        print(json.dumps({'book': short, 'tag': tag, 'commit': commit, 'others_at': a.others_at, 'others_commit': others_commit, 'out': out,
                          'sections': {name: [{'file': f, 'line': n, 'kind': k, 'anchor': t} for f, n, k, t in rows]
                                       for name, rows in sections},
                          'restores_not_found': [{'tag': t, 'text': q} for t, q in missing]}, indent=1))
    lines = [f'# Frozen lines: {short} at {tag}', '',
             f'Built {datetime.date.today().isoformat()} by `python3 -m engine.frozen build {" ".join(folders)} {tag} --others-at {a.others_at}` '
             f'from the files at tag `{tag}` (commit {commit}); the other books read at `{a.others_at}` (commit {others_commit}), '
             f'whose line numbers the "quoted by" cites carry; window {a.window} words, spans of {a.min_words}+ words kept'
             + (f'; held: {", ".join(a.hold)}' if a.hold else '') + '. Each entry is a text anchor at the tag\'s line '
             f'number; `python3 -m engine.frozen check <file> {out}` fails naming any anchor no longer in the file. '
             'Dialogue anchors are the first six words of the speech, not of the line. Generic six-word matches under '
             '"Quoted by another book" are still frozen: read the source cited before you touch one.', '']
    for name, rows in sections:
        lines.append(f'## {name} ({len(rows)})'); lines.append('')
        for f, n, k, t in rows:
            lines.append(f'- {f}:{n} [{k}]'); lines.append(f'  > {t}')
        lines.append('')
    if missing:
        lines.append(f'## Restores named in {cfg.versioning} but not found at this tag ({len(missing)})'); lines.append('')
        for t, q in missing:
            lines.append(f'- {t}: "{q}"')
        lines.append('')
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines))
    if not a.json:
        print(f'wrote {out}: ' + ', '.join(f'{len(rows)} {name.lower()}' for name, rows in sections)
              + (f'; {len(missing)} restores not found' if missing else ''))


def parse_frozen(path):
    entries, cur = [], None
    for line in open(path, encoding='utf-8'):
        m = ENTRY.match(line)
        if m:
            cur = {'file': m.group(1), 'line': int(m.group(2)), 'kind': m.group(3), 'anchor': ''}
            entries.append(cur)
        elif cur is not None and line.startswith('  > '):
            cur['anchor'] = line[4:].rstrip('\n')
            cur = None
    return entries


def check(a):
    *files, frozen = a.paths
    if not files:
        sys.exit('engine.frozen check: give at least one file and the frozen.md last')
    entries = parse_frozen(frozen)
    missing, report = [], {}
    for f in files:
        mine = [e for e in entries if f.replace('\\', '/').endswith(e['file'])]
        text = norm(open(f, encoding='utf-8').read())
        lost = [e for e in mine if norm(e['anchor']) not in text]
        report[f] = {'frozen': len(mine), 'missing': lost}
        missing += [(f, e) for e in lost]
    if a.json:
        print(json.dumps(report, indent=1))
    else:
        for f, r in report.items():
            if r['frozen'] == 0:
                print(f'{f}: no frozen lines in {frozen}')
            else:
                print(f'{f}: {r["frozen"]} frozen, {len(r["missing"])} missing')
        for f, e in missing:
            print(f'  MISSING {e["file"]}:{e["line"]} [{e["kind"]}]\n    > {e["anchor"]}')
    sys.exit(1 if missing else 0)


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python3 -m engine.frozen', description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build', help='build <frozen_dir>/<book>-<tag>.md from the book at a tag')
    b.add_argument('folders', nargs='+', help='book folder(s) under the manuscript root, then the base tag')
    b.add_argument('--others-at', default='HEAD', metavar='REF',
                   help='read the OTHER books at this ref for the cross-book grep (default HEAD, not the base tag)')
    b.add_argument('--out', help='output path (default <frozen_dir>/<book>-<tag>.md under the project root)')
    b.add_argument('--window', type=int, default=6, help='words per window for the cross-book grep (default 6)')
    b.add_argument('--min-words', type=int, default=6, help='keep only quoted spans of at least this many words (default 6)')
    b.add_argument('--hold', action='append', default=[], metavar='NN:LINE',
                   help='a whole line a ruling or the plan holds, by chapter prefix and the tag\'s line number; repeatable')
    b.add_argument('--json', action='store_true', help='also print the set as JSON')
    c = sub.add_parser('check', help='fail if a frozen anchor is no longer in the file')
    c.add_argument('paths', nargs='+', help='file(s) to check, then the frozen.md')
    c.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'build':
            if len(a.folders) < 2:
                ap.error('build needs <book-folder ...> <base-tag>')
            a.tag = a.folders.pop()
            build(a)
        else:
            check(a)
    except _config.ConfigError as e:
        sys.exit(f'engine.frozen: refused: {e}')


if __name__ == '__main__':
    main()
