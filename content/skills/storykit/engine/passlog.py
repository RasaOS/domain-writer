#!/usr/bin/env python3
"""Validate a pass log (an editor's or a fixer's) and total its numbers.

  python3 -m engine.passlog <log.md> [--book FOLDER] [--at REF] [--before REF] [--no-count] [-v] [--json]

An entry is a top-level bullet in a chapter or Applied section that starts with a cite (`NN:LINE`, optionally
`**bold**` or after a `**KEYWORD**`). Each must carry: the cite, an old string, a new string (or a cut), and the rule
or test it serves (in [brackets] or (parentheses) on the head line). Accepted shapes:

  - **02:5** [fat (1) narrating the narration]          - 01:11 [four years (rule 7)] CHANGE:
    - old: ...                                             - old: "..."
    - new: ...                                             - new: "..."
  - **CUT** 01:17 (kind 7 in-me):                        - 01:21 "old" -> "new" (reason)
    - old: "..."                                           - 01:37 cut "old" (reason)
    - new: "..."

Sections by heading: `## Numbers` holds the tables; a heading with "declin" holds declines (counted, not validated);
`## Chapter N ...`, `### NN-slug.md ...` and any heading that says applied, fixed or fixes (`## Applied`, `## Also
fixed`) hold entries; every other heading is informational and its bullets are neither counted nor validated (listed
with -v). Inside an entry a blank line or another sub-bullet (`- source:`, `- reason:`) does not end it; the next
top-level line does.

Numbers: in every table under Numbers, a row whose first filled cell starts with a chapter number is a chapter row
(first numeric cell = before, second = after, third = cut if present); a row whose first cell says Book or total is
the total row. A chapter number is `NN`, or `<part_prefix>N/NN` for a book whose config gives it a part_prefix and
several folders (each Part restarts at 01): a bare `NN` in such a book's table is reported as ambiguous. Checked:
cut = before - after; totals = the column sums; and the after column against engine.count on the book's chapter files
(--book, or inferred from "Book N" / "Book One" in the title via the config's book ids; --at REF counts them at a git
ref, normally the commit the pass landed in; --before REF also checks the before column). Exit 1 on any malformed
entry or any number that does not agree. Run from any directory in the project.

Logic moved unchanged from a project's tools/passlog.py; the books, their folders and the part-cite prefix come from
the writer config (engine.config) instead of code."""
import argparse, json, os, re, sys

from . import count
from . import config as _config

HEAD = re.compile(r'^- (?:\*\*(?P<kw>[A-Z][A-Z ]*)\*\*\s+)?\**(?P<cite>(?:[\w./-]+/)?\d{2}:\d+(?:[-–]\d+)?)\**(?P<rest>.*)$')
FIELD = re.compile(r'^\s+- (old|new):\s*(.*)$')
QUOTE = re.compile(r'"[^"]*"')
BOOK_WORDS = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9'}


def chapter_cell():
    """`^((?:<prefix>\\d/)?\\d{2})\\b` over every part_prefix the config declares."""
    prefixes = sorted({b.part_prefix for b in count.cfg().books if b.part_prefix})
    alt = '(?:' + '|'.join(re.escape(p) for p in prefixes) + r')\d/' if prefixes else r'(?!x)x'
    return re.compile(rf'^((?:{alt})?\d{{2}})\b')


def section_kind(heading):
    h = heading.lower()
    if h.startswith('numbers'):
        return 'numbers'
    if 'declin' in h:
        return 'declined'
    if re.match(r'(chapter \d|\d{2}[\w-]*\.md|\d{2}-)', h) or re.search(r'\b(applied|fixed|fixes)\b', h):
        return 'entries'
    return 'other'


def parse_log(path):
    """Walk the log once: entries by section, declined bullets, Numbers tables, the title."""
    title, kind, heading = '', 'other', '(top)'
    entries, declined, other, tables, cur, table = [], [], [], [], None, None
    for n, raw in enumerate(open(path, encoding='utf-8'), 1):
        line = raw.rstrip('\n')
        if line.startswith('# ') and not title:
            title = line[2:]
        if re.match(r'^#{2,3} ', line):
            heading = line.lstrip('# ').strip(); kind = section_kind(heading); cur = None; table = None
            continue
        if kind == 'numbers':
            if line.startswith('|'):
                cells = [c.strip() for c in line.strip().strip('|').split('|')]
                if table is None:
                    table = {'header': cells, 'rows': [], 'line': n}; tables.append(table)
                elif not all(set(c) <= set('-: ') for c in cells):
                    table['rows'].append((n, cells))
            else:
                table = None
            continue
        m = HEAD.match(line)
        if m:
            cur = {'line': n, 'section': heading, 'kw': m.group('kw'), 'cite': m.group('cite'), 'head': m.group('rest').strip(),
                   'old': None, 'new': None, 'field': None}
            one_line(cur)
            (entries if kind == 'entries' else declined if kind == 'declined' else other).append(cur)
            continue
        if kind == 'declined' and line.startswith('- '):
            declined.append({'line': n, 'section': heading, 'cite': None, 'head': line[2:]}); cur = None
            continue
        f = FIELD.match(line)
        if f and cur is not None:
            cur[f.group(1)] = f.group(2).strip(); cur['field'] = f.group(1)
        elif cur is not None and re.match(r'^\s+- ', line):
            cur['field'] = None  # another sub-bullet (source:, reason:): kept out of old/new
        elif cur is not None and line.startswith('  ') and line.strip() and cur['field']:
            cur[cur['field']] += ' ' + line.strip()  # a wrapped old/new string
        elif not line.strip():
            if cur is not None:
                cur['field'] = None  # a blank line inside an entry: the entry goes on, the wrap does not
        elif not line.startswith(' '):
            cur = None
    return title, entries, declined, other, tables


def one_line(e):
    """Fill old/new from a one-line entry: "old" -> "new", cut "old", or -> "new"."""
    rest = e['head']
    quotes = [q[1:-1] for q in QUOTE.findall(rest)]
    if '->' in rest:
        before, after = rest.split('->', 1)
        qb, qa = QUOTE.findall(before), QUOTE.findall(after)
        if qb:
            e['old'] = qb[-1][1:-1]
        if qa:
            e['new'] = qa[0][1:-1]
    elif re.search(r'\bcut\b', rest) and quotes:
        e['old'], e['new'] = quotes[0], '(cut)'
    if e['kw'] and e['old'] is None and quotes and rest.lower().startswith(('cut', 'drop')):
        e['old'] = quotes[0]


def rule_of(e):
    head = QUOTE.sub('""', e['head'])
    m = re.search(r'\[[^\]]+\]|\([^)]+\)', head)
    return m.group() if m else None


def validate(entries):
    bad = []
    for e in entries:
        missing = [k for k, v in (('old', e['old']), ('new', e['new'])) if not v]
        if not rule_of(e):
            missing.append('rule')
        if missing:
            bad.append((e, missing))
    return bad


def numeric(cell):
    m = re.match(r'^\**\s*([-−]?[\d,]+)', cell.replace('→', ''))
    return int(m.group(1).replace(',', '').replace('−', '-')) if m else None


def check_numbers(tables, files_after, files_before):
    """Return (problems, chapter rows seen). files_*: {chapter key: [(path, words)]} from book_files(), or None."""
    problems, seen = [], 0
    cell_re = chapter_cell()
    for t in tables:
        chapters, total = [], None
        for n, cells in t['rows']:
            cells = [c for c in cells if c]  # a total row may leave the chapter cell empty
            if not cells:
                continue
            nums = [x for x in (numeric(c) for c in cells[1:]) if x is not None]
            first = cells[0].strip('* ')
            cm = cell_re.match(first)
            if cm and len(nums) >= 2:
                chapters.append((n, cm.group(1), first, nums))
            elif re.search(r'\bbook\b|\btotal\b', first, re.I) and len(nums) >= 2:
                total = (n, nums)
        if not chapters:
            continue
        seen += len(chapters)
        for n, ch, name, nums in chapters:
            before, after = nums[0], nums[1]
            if len(nums) >= 3 and abs(nums[2]) != abs(before - after):
                problems.append(f'line {n}: {name}: cut {nums[2]} but before - after = {before - after}')
            for files, col, want in ((files_after, 'after', after), (files_before, 'before', before)):
                if files is None:
                    continue
                hits = files.get(ch, [])
                if len(hits) > 1:
                    prefix = part_key(hits[0][0]).split('/')[0][:-1] or 'p'
                    problems.append(f'line {n}: {name}: chapter {ch} is in {len(hits)} Parts ('
                                    + ', '.join(part_key(p) for p, _ in hits) + f'): write it as {prefix}N/{ch}')
                elif not hits:
                    if col == 'after':
                        problems.append(f'line {n}: {name}: no chapter file with prefix {ch}')
                elif hits[0][1] != want:
                    got = hits[0][1]
                    problems.append(f'line {n}: {name}: {col} {want:,} but the count says {got:,} ({got - want:+,})')
        if total:
            n, nums = total
            sb, sa = sum(c[3][0] for c in chapters), sum(c[3][1] for c in chapters)
            if (nums[0], nums[1]) != (sb, sa):
                problems.append(f'line {n}: total row {nums[0]:,} / {nums[1]:,} but the chapter rows sum to {sb:,} / {sa:,}')
        else:
            problems.append(f'table at line {t["line"]}: no Book/total row')
    return problems, seen


def part_key(path):
    """'p2/03' for <part-2 folder>/03-slug.md when the book's config gives part_prefix 'p' (the Part's number is the
    folder's 1-based position in the book's folders); '03' for a chapter outside a Part."""
    folder = count.repo_path(os.path.dirname(path))
    nn = os.path.basename(path)[:2]
    book = count.cfg().book_for_folder(folder)
    if book and book.part_prefix:
        idx = [f.rstrip('/') for f in book.folders].index(folder) + 1
        return f'{book.part_prefix}{idx}/{nn}'
    return nn


def book_files(folders, ref):
    """{chapter key: [(path, words)]}: every chapter under both its bare 'NN' and, inside a Part, its 'pN/NN'. A bare
    key that two Parts share lists both, and check_numbers reports the row as ambiguous instead of guessing."""
    out = {}
    for f, w in count.count_files(folders, ref):
        key = part_key(f)
        out.setdefault(key, []).append((f, w))
        if '/' in key:
            out.setdefault(key.split('/')[1], []).append((f, w))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python3 -m engine.passlog', description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('log')
    ap.add_argument('--book', action='append', help='book folder(s) the Numbers table counts (default: from "Book N" in the title)')
    ap.add_argument('--at', metavar='REF', help='count the files at this git ref (default: working tree)')
    ap.add_argument('--before', metavar='REF', help='also check the before column against the files at this ref')
    ap.add_argument('--no-count', action='store_true', help='check the table arithmetic only, not against the count')
    ap.add_argument('-v', '--verbose', action='store_true', help='list sections, counts per chapter, informational bullets')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    try:
        cfg = count.cfg()
    except _config.ConfigError as e:
        sys.exit(f'engine.passlog: refused: {e}')
    title, entries, declined, other, tables = parse_log(a.log)
    bad = validate(entries)
    folders = a.book
    if not folders and not a.no_count:
        m = re.search(r'\bBook (\d+|' + '|'.join(BOOK_WORDS) + r')\b', title, re.I)
        key = BOOK_WORDS.get(m.group(1).lower(), m.group(1)) if m else None
        book = next((b for b in cfg.books if key in b.names()), None) if key else None
        folders = [cfg.abspath(f) for f in book.folders] if book else None  # the config names them from the root
    files_after = files_before = None
    note = None
    if tables and not a.no_count:
        if folders:
            try:
                files_after = book_files(folders, a.at)
                files_before = book_files(folders, a.before) if a.before else None
            except FileNotFoundError as e:
                sys.exit(f'engine.passlog: {e}')
        else:
            note = 'no --book and no "Book N" in the title: table arithmetic checked, the count not run'
    problems, rows = check_numbers(tables, files_after, files_before)
    per_section = {}
    for e in entries:
        per_section[e['section']] = per_section.get(e['section'], 0) + 1
    result = {'log': a.log, 'title': title, 'applied': len(entries), 'declined': len(declined), 'informational': len(other),
              'malformed': [{'line': e['line'], 'cite': e['cite'], 'missing': miss} for e, miss in bad],
              'numbers': {'tables': len(tables), 'chapter_rows': rows, 'problems': problems, 'counted_at': a.at if files_after else None},
              'note': note, 'ok': not bad and not problems}
    if a.json:
        print(json.dumps(result, indent=1)); sys.exit(0 if result['ok'] else 1)
    print(f'{a.log}: {len(entries)} applied, {len(declined)} declined' + (f', {len(other)} bullets with cites in informational sections' if other else ''))
    if a.verbose:
        for s, c in per_section.items():
            print(f'  {c:4d}  {s}')
        for e in other:
            print(f'  info line {e["line"]} ({e["section"]}): {e["cite"]}')
    if bad:
        print(f'malformed entries: {len(bad)}')
        for e, miss in bad:
            print(f'  line {e["line"]} {e["cite"]}: missing {", ".join(miss)}  | {e["head"][:90]}')
    if tables:
        where = f' against the count at {a.at}' if files_after and a.at else ' against the count (working tree)' if files_after else ''
        print(f'numbers: {len(tables)} table(s), {rows} chapter rows{where}: ' + ('agree' if not problems else f'{len(problems)} problem(s)'))
        for p in problems:
            print(f'  {p}')
    else:
        print('numbers: no Numbers table in this log')
    if note:
        print(f'note: {note}')
    sys.exit(0 if result['ok'] else 1)


if __name__ == '__main__':
    main()
