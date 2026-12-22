#!/usr/bin/env python3
"""storykit engine — narrator style checks driven by a project's style files.

A style is `<styles_dir>/<narrator>.json` in the project (the writer config's `styles_dir`): the rows a narrator's
prose is measured by, each a row *kind* the engine knows (a regex count, a per-1k rate, a sentence mean, an opener
percentage, ...) with its pattern and its target (`min`, `max`, or null for a number that is only reported). A style
may inherit another (`"inherits": "base"`) and say which inherited rows it keeps or drops and which targets it
overrides, so a narrator's debt to another is written in data, not implied by code. Nothing about any narrator is in
this file; the shape of a style is `references/style.schema.json`.

    python3 engine/style.py check <chapter.md ...> [--style NAME] [--json]
        One column per file, one row per measure, a value and a ` !` where the target is missed. The style is named,
        or taken from the book the first file's folder belongs to (its `narrator` in the writer config).
    python3 engine/style.py brief <NAME> [--json]
        The style's rows after inheritance: kind, pattern, target, where each row came from.
    python3 engine/style.py list <chapter.md> [--style NAME] [--long N] [--json]
        The sentences a chapter must recast under the style's `list` block: long (>= N words), short, "I" openers,
        the other narrators' markers, feelings, shapes; the counts of the reader "you" and the style's tracked word.
    python3 engine/style.py split <chapter.md> [--style NAME] [--over N]
        Splits sentences longer than N words at the first '; ' or at ', and <subject>' when both halves are long
        enough, per the style's `split` block. Leaves dialogue alone. WRITES THE FILE when it split anything (and
        re-joins each paragraph's lines with single spaces, as the original did) and prints how many it split.

Row kinds (every row: "name", "kind", optional "target" {"min", "max"} or null, "flags" ("i"), "scope" ("file" or
"book"), "when" (a regex: the row applies to a file only when it matches), "rule" (the voice-file line it serves)):
    words            prose words of the file
    mean_sentence    mean words per sentence, dialogue stripped, one decimal
    long_sentences   sentences of at least "min_words" words
    short_rate       sentences of at most "max_words" words, per 1,000 words, one decimal
    opener_pct       percentage of sentences whose start matches "pattern", whole number
    opener_run       runs of "run" consecutive sentences whose start matches "pattern"
    sentence_match   sentences whose start matches "pattern"
    count            matches of "pattern" in the prose; "strip_quotes" true counts outside speech; "minus" subtracts
                     a second pattern's count
    rate             matches of "pattern" per 1,000 words, one decimal
    para_final_rate  paragraph-final sentences matching "has" and none of "has_not", per 1,000 words, one decimal
    sections_open_on sections (split at a line of ---) whose first sentence matches "pattern", printed n/total;
                     "first_section" true judges the chapter's opening section only (n/1)
    position         matches of "pattern" outside the file's first prose paragraph (a --- rule or a lone
                     bold/italic dateline paragraph is skipped)
    wordlist         matches of any word or phrase in "words_file" (a project file: bullet lines of items separated
                     by commas; "a / b" are alternatives; a "(note)" is dropped), whole words, case-insensitive; an
                     item that names a use ("fine as an answer") is skipped and reported; --json lists the words
                     hit and the items skipped
    by_hand          a rule with no pattern: printed as "by hand", never marked
A target is {"min", "max"} on the row's number; for sections_open_on it is {"min_ratio", "max_ratio"} on n/total.
A row with "except_files": ["^01-", "last"] is measured but never marked on files whose name matches a pattern
("last" is the last file given): the chapter the rule exempts.

Text handling is the one voice-stats.py used, kept for parity: HTML comments and lines starting '#' removed, blank
lines kept so paragraphs and sections survive; sentences are split at . ! ? before a capital, with quoted speech and
asterisks removed first. (count.prose_lines drops blank lines; a structure-keeping stripper in engine/count is the
follow-up that lets this module import it.) Exit 0 ok, 1 operational error, 2 usage, 3 refused (config or style).
"""
import argparse
import json
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import config  # noqa: E402

KINDS = ('words', 'mean_sentence', 'long_sentences', 'short_rate', 'opener_pct', 'opener_run', 'sentence_match',
         'count', 'rate', 'para_final_rate', 'sections_open_on', 'position', 'wordlist', 'by_hand')
NEEDS_PATTERN = ('opener_pct', 'opener_run', 'sentence_match', 'count', 'rate', 'sections_open_on', 'position')
TOP_KEYS = {'id': str, 'narrator': str, 'inherits': str, 'keep': list, 'drop': list, 'rows': list, 'list': dict,
            'split': dict, 'voice_file': str, 'note': str, 'book': str, 'unit': str}
ROW_KEYS = {'name': str, 'kind': str, 'pattern': str, 'target': (dict, type(None)), 'flags': str, 'scope': str,
            'when': str, 'rule': str, 'note': str, 'min_words': int, 'max_words': int, 'run': int,
            'strip_quotes': bool, 'minus': dict, 'has': str, 'has_not': list, 'inherited': str,
            'except_files': list, 'words_file': str, 'first_section': bool}
LIST_KEYS = {'long': int, 'short': int, 'body_after': str, 'opener': str, 'markers': str, 'feelings': str,
             'shapes': list, 'you': str, 'word': str}
SPLIT_KEYS = {'over': int, 'body_after': str, 'subjects': str, 'min_semicolon': int, 'min_and_left': int,
              'min_and_right': int, 'not_after_and': str}


NOT_PROSE = re.compile(r'^(-{3,}|\*{1,2}[^*\n]+\*{1,2})$')  # a rule line or a lone bold/italic dateline is not a paragraph


class StyleError(Exception):
    """A style file is missing, or a named key is missing, wrong or unknown."""


# ---- text ---------------------------------------------------------------------------------------------------------

def narration(text):
    """The prose with HTML comments and '#' header lines removed; blank lines kept."""
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    return re.sub(r'^#.*$', '', text, flags=re.M)


def sentences(text):
    """Sentences of the narration with quoted speech and asterisks removed."""
    text = re.sub(r'"[^"]*"|“[^”]*”', '', text)
    text = re.sub(r'\*', '', text)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
    return [x.strip() for x in parts if len(x.split()) > 0]


def _flags(row):
    f = 0
    for ch in (row.get('flags') or ''):
        if ch in 'iI':
            f |= re.I
        elif ch in 'sS':
            f |= re.S
        elif ch in 'mM':
            f |= re.M
        else:
            raise StyleError(f'row "{row["name"]}": unknown flag {ch!r} (i, s, m)')
    return f


def _rx(row, key='pattern'):
    try:
        return re.compile(row[key], _flags(row))
    except re.error as e:
        raise StyleError(f'row "{row["name"]}": "{key}" is not a regular expression ({e})')


# ---- the row kinds -------------------------------------------------------------------------------------------------

_WORDLISTS = {}


def wordlist(path):
    """[(phrase, regex)] from a project word-list file: bullet lines, items split at commas, '(notes)' dropped,
    'a / b' alternatives, 'x anything' reduced to x. An item qualified by a usage ('fine as an answer', 'issue for
    problem') names a use, not a word, and is skipped (see words_skipped). Cached per path."""
    if path not in _WORDLISTS:
        if not os.path.isfile(path):
            raise StyleError(f'words_file {path} not found')
        items, skipped = [], []
        with open(path, encoding='utf-8') as fh:
            for line in fh:
                if not line.lstrip().startswith(('-', '*')):
                    continue
                # a '(note)' is dropped, but a parenthesis that names a use ('(verb)', '(as a noun ...)', '(for
                # problem)') qualifies the item, as an inline 'x as y' does: such items are a use, not a word
                body = re.sub(r'\(([^)]*)\)', lambda m: ' QUALIFIED ' if re.match(r'\s*(as |for |verb)', m.group(1)) else '', line.lstrip()[1:])
                for item in body.split(','):
                    for alt in item.split('/'):
                        w = alt.strip().strip(' .;:')
                        if not w:
                            continue
                        if 'QUALIFIED' in w or re.search(r'\s(as|for)\s', w):
                            skipped.append(w.replace(' QUALIFIED', '').strip())
                            continue
                        w = re.sub(r'\s+anything$', '', w)
                        items.append((w, re.compile(r'\b' + re.escape(w) + r'\b', re.I)))
        _WORDLISTS[path] = items
        _WORDLISTS[path + '#skipped'] = skipped
    return _WORDLISTS[path]


def words_skipped(path):
    """The usage-qualified items of a word list the tool cannot check."""
    wordlist(path)
    return _WORDLISTS[path + '#skipped']


def measure(row, t, S):
    """The row's value for one file's narration t and sentences S: a number, a string (n/total), or None."""
    kind = row['kind']
    words = max(1, len(t.split()))
    if kind == 'words':
        return len(t.split())
    if kind == 'mean_sentence':
        return round(statistics.mean(len(s.split()) for s in S), 1) if S else 0
    if kind == 'long_sentences':
        return sum(len(s.split()) >= row.get('min_words', 60) for s in S)
    if kind == 'short_rate':
        return round(1000 * sum(len(s.split()) <= row.get('max_words', 6) for s in S) / words, 1)
    if kind == 'opener_pct':
        rx = _rx(row)
        return round(100 * sum(bool(rx.match(s)) for s in S) / max(1, len(S)))
    if kind == 'opener_run':
        rx, n = _rx(row), row.get('run', 3)
        return sum(1 for i in range(len(S) - n + 1) if all(rx.match(S[j]) for j in range(i, i + n)))
    if kind == 'sentence_match':
        rx = _rx(row)
        return sum(bool(rx.match(s)) for s in S)
    if kind == 'count':
        src = re.sub(r'"[^"]*"|“[^”]*”', '', t) if row.get('strip_quotes') else t
        n = len(_rx(row).findall(src))
        if row.get('minus'):
            sub = dict(row['minus'], name=row['name'] + ' (minus)')
            n -= len(_rx(sub).findall(t))
        return n
    if kind == 'rate':
        return round(1000 * len(_rx(row).findall(t)) / words, 1)
    if kind == 'para_final_rate':
        has = _rx(row, 'has')
        nots = [re.compile(p) for p in row.get('has_not', [])]
        n = 0
        for para in re.split(r'\n\s*\n', t):
            last = sentences(para)[-1:]
            if last and has.search(last[0]) and not any(rx.search(last[0]) for rx in nots):
                n += 1
        return round(1000 * n / words, 1)
    if kind == 'sections_open_on':
        rx = _rx(row)
        secs = [s.strip() for s in re.split(r'\n---\n', t) if s.strip()]
        if row.get('first_section'):
            secs = secs[:1]  # the chapter's opening only
        first = [re.sub(r'\s+', ' ', s).split('.')[0] for s in secs]
        return f'{sum(bool(rx.search(x)) for x in first)}/{len(secs)}'
    if kind == 'position':
        paras = [p.strip() for p in re.split(r'\n\s*\n', t) if p.strip() and not NOT_PROSE.match(p.strip())]
        return sum(len(_rx(row).findall(p)) for p in paras[1:])
    if kind == 'wordlist':
        if 'words_file' not in row:
            raise StyleError(f'row "{row["name"]}": kind wordlist needs "words_file"')
        return sum(len(rx.findall(t)) for _, rx in wordlist(row['_words_path']))
    if kind == 'by_hand':
        return None
    raise StyleError(f'row "{row["name"]}": unknown kind {kind!r}')


def words_hit(row, t):
    """The word-list phrases found in t (for --json)."""
    return sorted({w for w, rx in wordlist(row['_words_path']) if rx.search(t)})


def meets(target, v):
    """True when v is inside the target (or there is no target, or v is not a number); an 'n/total' value is
    judged by min_ratio / max_ratio (an empty total passes)."""
    if target is None or v is None:
        return True
    if isinstance(v, str):
        m = re.fullmatch(r'(\d+)/(\d+)', v)
        if not m or int(m.group(2)) == 0:
            return True
        ratio = int(m.group(1)) / int(m.group(2))
        if 'min_ratio' in target and ratio < target['min_ratio']:
            return False
        if 'max_ratio' in target and ratio > target['max_ratio']:
            return False
        return True
    if 'min' in target and v < target['min']:
        return False
    if 'max' in target and v > target['max']:
        return False
    return True


def exempt(row, path, files):
    """True when the row's except_files names this file ('last' = the last file given)."""
    name = os.path.basename(path)
    for pat in row.get('except_files', []):
        if pat == 'last':
            if path == files[-1]:
                return True
        elif re.search(pat, name):
            return True
    return False


# ---- styles --------------------------------------------------------------------------------------------------------

def _check_keys(obj, allowed, where, path):
    for k, v in obj.items():
        if k not in allowed:
            raise StyleError(f'style {path}: unknown key "{where}{k}"')
        t = allowed[k]
        ok = isinstance(v, t) and not (t is int and isinstance(v, bool))
        if not ok:
            name = ' or '.join(x.__name__ for x in t) if isinstance(t, tuple) else t.__name__
            raise StyleError(f'style {path}: key "{where}{k}" must be a {name}')


def _validate_row(row, i, path):
    if not isinstance(row, dict):
        raise StyleError(f'style {path}: rows[{i}] must be an object')
    _check_keys(row, ROW_KEYS, f'rows[{i}].', path)
    for k in ('name',):
        if k not in row:
            raise StyleError(f'style {path}: rows[{i}] has no "{k}"')
    if 'kind' in row:
        if row['kind'] not in KINDS:
            raise StyleError(f'style {path}: rows[{i}] "{row["name"]}": unknown kind "{row["kind"]}" ({", ".join(KINDS)})')
        if row['kind'] in NEEDS_PATTERN and 'pattern' not in row:
            raise StyleError(f'style {path}: rows[{i}] "{row["name"]}": kind {row["kind"]} needs a "pattern"')
        if row['kind'] == 'para_final_rate' and 'has' not in row:
            raise StyleError(f'style {path}: rows[{i}] "{row["name"]}": kind para_final_rate needs "has"')
    if row.get('target') is not None:
        ratio = row.get('kind') == 'sections_open_on'
        keys = ('min_ratio', 'max_ratio') if ratio else ('min', 'max', 'min_ratio', 'max_ratio') if 'kind' not in row else ('min', 'max')
        for k, v in row['target'].items():
            if k not in keys or isinstance(v, bool) or not isinstance(v, (int, float)):
                raise StyleError(f'style {path}: rows[{i}] "{row["name"]}": target keys are {", ".join(keys)}, numbers')
    for pat in row.get('except_files', []):
        if not isinstance(pat, str):
            raise StyleError(f'style {path}: rows[{i}] "{row["name"]}": except_files entries are strings')
        if pat != 'last':
            try:
                re.compile(pat)
            except re.error as e:
                raise StyleError(f'style {path}: rows[{i}] "{row["name"]}": except_files {pat!r} is not a regex ({e})')
    if row.get('kind') == 'wordlist' and 'words_file' not in row:
        raise StyleError(f'style {path}: rows[{i}] "{row["name"]}": kind wordlist needs "words_file"')
    if row.get('scope', 'file') not in ('file', 'book'):
        raise StyleError(f'style {path}: rows[{i}] "{row["name"]}": scope is "file" or "book"')
    try:
        for k in ('pattern', 'when', 'has'):
            if k in row:
                _rx(row, k)
        for p in row.get('has_not', []):
            re.compile(p)
    except (StyleError, re.error) as e:
        raise StyleError(f'style {path}: rows[{i}] "{row["name"]}": {e}')


def _read(path):
    if not os.path.isfile(path):
        raise StyleError(f'no style file {path}')
    try:
        with open(path, encoding='utf-8') as fh:
            data = json.load(fh)
    except ValueError as e:
        raise StyleError(f'style {path}: invalid JSON ({e})')
    if not isinstance(data, dict):
        raise StyleError(f'style {path}: the top level must be an object')
    _check_keys(data, TOP_KEYS, '', path)
    for k in ('id', 'rows'):
        if k not in data:
            raise StyleError(f'style {path}: missing key "{k}"')
    if data['id'] != os.path.basename(path)[:-5]:
        raise StyleError(f'style {path}: id "{data["id"]}" is not the file name')
    for i, row in enumerate(data['rows']):
        _validate_row(row, i, path)
    if 'list' in data:
        _check_keys(data['list'], LIST_KEYS, 'list.', path)
    if 'split' in data:
        _check_keys(data['split'], SPLIT_KEYS, 'split.', path)
    return data


def load(name, styles_dir, _seen=()):
    """The resolved style: its own fields plus "rows" after inheritance (each row carries "inherited": <base id> when
    it came from a base), and "chain" (the ids walked). StyleError names the file and key of anything wrong."""
    path = os.path.join(styles_dir, name + '.json')
    data = _read(path)
    if name in _seen:
        raise StyleError(f'style {path}: inherits in a circle ({" -> ".join(_seen + (name,))})')
    rows, chain = [], [name]
    if 'inherits' in data:
        base = load(data['inherits'], styles_dir, _seen + (name,))
        chain = [name] + base['chain']
        rows = [dict(r, inherited=r.get('inherited', base['id'])) for r in base['rows']]
        names = [r['name'] for r in rows]
        if 'keep' in data and 'drop' in data:
            raise StyleError(f'style {path}: give "keep" or "drop", not both')
        for k in ('keep', 'drop'):
            for n in data.get(k, []):
                if n not in names:
                    raise StyleError(f'style {path}: "{k}" names "{n}", which {base["id"]} has no row for')
        if 'keep' in data:
            rows = [r for r in rows if r['name'] in data['keep']]
        if 'drop' in data:
            rows = [r for r in rows if r['name'] not in data['drop']]
    elif 'keep' in data or 'drop' in data:
        raise StyleError(f'style {path}: "keep"/"drop" need "inherits"')
    by_name = {r['name']: i for i, r in enumerate(rows)}
    for row in data['rows']:
        if row['name'] in by_name:
            merged = dict(rows[by_name[row['name']]])
            merged.update(row)
            merged['inherited'] = merged.get('inherited', '')  # an override keeps the base's provenance
            merged['overrides'] = True
            rows[by_name[row['name']]] = merged
        else:
            if 'kind' not in row:
                raise StyleError(f'style {path}: row "{row["name"]}" overrides nothing and has no "kind"')
            rows.append(dict(row))
    out = {k: v for k, v in data.items() if k != 'rows'}
    out['rows'] = rows
    out['chain'] = chain
    return out


def style_for(cfg, files, name=None):
    """The style name to use: --style, else the narrator of the book the first file's folder belongs to."""
    if name:
        return name
    books = set()
    for f in files:
        rel = os.path.relpath(os.path.abspath(os.path.dirname(f)), cfg.root).replace(os.sep, '/')
        b = cfg.book_for_folder(rel)
        if b is None:
            raise StyleError(f'{f}: not in a book folder the writer config names; give --style')
        books.add(b.narrator)
    if len(books) != 1:
        raise StyleError(f'the files belong to {len(books)} narrators ({", ".join(sorted(books))}); give --style')
    return books.pop()


# ---- check ---------------------------------------------------------------------------------------------------------

def check(style, files):
    """[(row, {file: value}, {file: marked}, book_value, book_marked)] for the files."""
    texts = {}
    for f in files:
        with open(f, encoding='utf-8') as fh:
            texts[f] = narration(fh.read())
    sents = {f: sentences(t) for f, t in texts.items()}
    out = []
    for row in style['rows']:
        when = _rx(row, 'when') if 'when' in row else None
        values, marks = {}, {}
        for f in files:
            if when and not when.search(texts[f]):
                values[f], marks[f] = '-', False
                continue
            v = measure(row, texts[f], sents[f])
            values[f] = 'by hand' if v is None else v
            marks[f] = row.get('scope', 'file') == 'file' and not exempt(row, f, files) and not meets(row.get('target'), v)
        bv = bm = None
        if row.get('scope') == 'book':
            whole = '\n\n'.join(texts[f] for f in files if not (when and not when.search(texts[f])))
            bv = measure(row, whole, sentences(whole)) if whole.strip() else 0
            bm = not meets(row.get('target'), bv)
        out.append((row, values, marks, bv, bm))
    return out


def print_table(files, results, book_column):
    hdr = ['measure'] + [os.path.splitext(os.path.basename(f))[0][:14] for f in files] + (['book'] if book_column else [])
    rows = []
    for row, values, marks, bv, bm in results:
        cells = [row['name']] + [f'{values[f]}{" !" if marks[f] else ""}' for f in files]
        if book_column:
            cells.append('' if bv is None else f'{bv}{" !" if bm else ""}')
        rows.append(cells)
    w = [max(len(str(r[i])) for r in rows + [hdr]) for i in range(len(hdr))]
    for r in [hdr] + rows:
        print('  '.join(str(c).ljust(w[i]) for i, c in enumerate(r)))


def cmd_check(a, cfg):
    name = style_for(cfg, a.files, a.style)
    style = load(name, cfg.abspath(cfg.styles_dir))
    for row in style['rows']:
        if row.get('kind') == 'wordlist':
            row['_words_path'] = cfg.abspath(row['words_file'])
    results = check(style, a.files)
    book_column = any(r.get('scope') == 'book' for r in style['rows'])
    missed = sum(1 for _, _, marks, _, bm in results for m in list(marks.values()) + [bm] if m)
    if a.json:
        print(json.dumps({'style': name, 'chain': style['chain'], 'files': a.files, 'missed': missed, 'rows': [
            {'name': row['name'], 'kind': row['kind'], 'target': row.get('target'), 'scope': row.get('scope', 'file'),
             'values': {f: values[f] for f in a.files}, 'marked': [f for f in a.files if marks[f]],
             'exempt': [f for f in a.files if exempt(row, f, a.files)], 'book': bv, 'book_marked': bm,
             **({'words_hit': {f: words_hit(row, narration(open(f, encoding='utf-8').read())) for f in a.files},
                 'words_skipped': words_skipped(row['_words_path'])}
                if row['kind'] == 'wordlist' else {})} for row, values, marks, bv, bm in results]}, indent=1, ensure_ascii=False))
    else:
        print_table(a.files, results, book_column)
    return 0


# ---- brief ---------------------------------------------------------------------------------------------------------

def cmd_brief(a, cfg):
    style = load(a.name, cfg.abspath(cfg.styles_dir))
    if a.json:
        print(json.dumps(style, indent=1, ensure_ascii=False))
        return 0
    print(f"{style['id']}: {len(style['rows'])} rows; inherits {' -> '.join(style['chain'][1:]) or 'nothing'}"
          + (f"; voice file {style['voice_file']}" if style.get('voice_file') else ''))
    for r in style['rows']:
        t = r.get('target')
        tgt = 'reported' if t is None else ' '.join(f'{k} {v}' for k, v in t.items())
        src = ('from ' + r['inherited'] + (', overridden' if r.get('overrides') else '')) if r.get('inherited') else 'own'
        extra = ''.join(f'; {k} {r[k]}' for k in ('scope', 'when', 'except_files', 'words_file', 'rule') if k in r)
        print(f"  {r['name']:58} {r['kind']:16} {tgt:14} {src}{extra}")
    return 0


# ---- list and split -----------------------------------------------------------------------------------------------

def _body(text, block):
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    if block.get('body_after'):
        m = re.search(block['body_after'], text, re.M)
        if m:
            return text[:m.end()], text[m.end():]
    return '', text


def cmd_list(a, cfg):
    name = style_for(cfg, [a.file], a.style)
    style = load(name, cfg.abspath(cfg.styles_dir))
    blk = style.get('list')
    if blk is None:
        raise StyleError(f'style {name} has no "list" block')
    N = a.long or blk.get('long', 55)
    with open(a.file, encoding='utf-8') as fh:
        _, body = _body(fh.read(), blk)
    sents = [x for x in re.split(r'(?<=[.!?])\s+', body) if x.strip()]
    long_ = [x for x in sents if len(x.split()) >= N]
    short = [x for x in sents if len(x.split()) <= blk.get('short', 6)]
    opener = re.compile(blk.get('opener', r'^"?I\b'))
    iopen = [x for x in sents if opener.match(x)]
    mark = [x for x in sents if blk.get('markers') and re.search(blk['markers'], x)]
    feel = [x for x in sents if blk.get('feelings') and re.search(blk['feelings'], x)]
    shapes = [(k, x) for x in sents for k in blk.get('shapes', []) if k in x]
    you = sum(1 for x in sents if re.search(blk.get('you', r'\b[Yy]ou\b|\byour\b'), x))
    word = blk.get('word')
    wcount = sum(x.lower().count(word) for x in sents) if word else None
    if a.json:
        print(json.dumps({'style': name, 'file': a.file, 'sentences': len(sents), 'long': [(len(x.split()), x) for x in long_],
                          'short': short, 'i_openers': iopen, 'markers': mark, 'feelings': feel, 'shapes': shapes,
                          'you': you, 'word': word, 'word_count': wcount}, indent=1, ensure_ascii=False))
        return 0
    print(len(sents), 'sentences')
    for x in long_:
        print('LONG', len(x.split()), x[:110])
    for x in short:
        print('SHORT', x)
    print('I-OPEN', [x[:45] for x in iopen])
    print('MARK', [x[:70] for x in mark])
    print('FEEL', [x[:70] for x in feel])
    print('SHAPE', [(k, x[:60]) for k, x in shapes])
    print('YOU', you)
    if word:
        print(word.upper(), wcount)
    return 0


def cmd_split(a, cfg):
    name = style_for(cfg, [a.file], a.style)
    style = load(name, cfg.abspath(cfg.styles_dir))
    blk = style.get('split')
    if blk is None:
        raise StyleError(f'style {name} has no "split" block')
    if 'subjects' not in blk:
        raise StyleError(f'style {name}: "split" needs "subjects" (the words a second clause may start with)')
    N = a.over or blk.get('over', 40)
    with open(a.file, encoding='utf-8') as fh:
        raw = fh.read()
    if blk.get('body_after'):
        m = re.search(blk['body_after'], raw, re.M)
        if not m:
            raise StyleError(f'{a.file}: no line matches split.body_after; nothing split')
        head, body = raw[:m.end()], raw[m.end():]
    else:
        head, body = '', raw
    subj = blk['subjects']
    min_semi = blk.get('min_semicolon', 9)
    min_l, min_r = blk.get('min_and_left', 14), blk.get('min_and_right', 11)
    not_after = re.compile(blk.get('not_after_and', r'(that|which|who)\b'))
    n, out = 0, []
    for para in body.split('\n\n'):
        new = []
        for x in re.split(r'(?<=[.!?])\s+', para):
            if len(x.split()) > N and not x.lstrip().startswith('"') and '"' not in x:
                done = False
                if '; ' in x:
                    i = x.index('; ')
                    left, right = x[:i], x[i + 2:]
                    if len(left.split()) >= min_semi and len(right.split()) >= min_semi:
                        x = left + '. ' + right[0].upper() + right[1:]
                        done = True
                        n += 1
                if not done:
                    for mm in re.finditer(r', and (?=%s\b)' % subj, x, flags=re.I):
                        left, right = x[:mm.start()], x[mm.end():]
                        if len(left.split()) >= min_l and len(right.split()) >= min_r and not not_after.match(right):
                            x = left + '. ' + right[0].upper() + right[1:]
                            n += 1
                            break
            new.append(x)
        out.append(' '.join(new))
    if n:  # the paragraphs' lines are re-joined with single spaces, as the original did; a no-op writes nothing
        with open(a.file, 'w', encoding='utf-8') as fh:
            fh.write(head + '\n\n'.join(out))
    print('split', n)
    return 0


# ---- main ----------------------------------------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', help='the project root (default: walk up from the cwd, or WRITER_ROOT)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check', help='measure chapter files against a style')
    c.add_argument('files', nargs='+')
    c.add_argument('--style', metavar='NAME', help='style id (default: the narrator of the files\' book)')
    c.add_argument('--json', action='store_true')
    b = sub.add_parser('brief', help='the rows of a style after inheritance')
    b.add_argument('name')
    b.add_argument('--json', action='store_true')
    l = sub.add_parser('list', help='the sentences a chapter must recast (the style\'s list block)')
    l.add_argument('file')
    l.add_argument('--style', metavar='NAME')
    l.add_argument('--long', type=int, metavar='N', help='long-sentence threshold (default: the style\'s)')
    l.add_argument('--json', action='store_true')
    s = sub.add_parser('split', help='split over-long sentences in place (the style\'s split block)')
    s.add_argument('file')
    s.add_argument('--style', metavar='NAME')
    s.add_argument('--over', type=int, metavar='N', help='split sentences longer than N words (default: the style\'s)')
    a = ap.parse_args(argv)
    try:
        cfg = config.load(a.root)
    except config.ConfigError as e:
        print(f'refused: {e}', file=sys.stderr)
        return 3
    try:
        return {'check': cmd_check, 'brief': cmd_brief, 'list': cmd_list, 'split': cmd_split}[a.cmd](a, cfg)
    except StyleError as e:
        print(f'refused: {e}', file=sys.stderr)
        return 3
    except FileNotFoundError as e:
        print(f'style.py: {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
