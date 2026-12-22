#!/usr/bin/env python3
"""storykit engine — mechanical checks for objective errors in manuscript prose. Reports, never edits.

Doubled words, double spaces, a space before punctuation, unbalanced double quotes in a paragraph, straight quotes
where the file uses curly (or the reverse), a stray lowercase after a sentence end inside narration, common
misspellings, and 'a' / 'an' mismatches. Headers and <!-- --> comments are skipped (`count.prose_lines`, the one
stripper). Some files are hard-wrapped, so quotes balance per paragraph (`count.paragraphs`: a run of consecutive
prose lines), not per line; a finding is reported at the paragraph's first line.

Usage: python3 -m engine.grammar <file.md> [more files] [--json]
  Each finding: file:line: CODE: excerpt. Exit 0 ok (findings or none), 1 a file could not be read, 2 usage.
From a skill or function:
    from engine import grammar
    grammar.sweep(text) -> [{"line": n, "code": "DOUBLED", "excerpt": "..."}]
"""
import argparse
import json
import re
import sys

from . import count

MISS = {'recieve': 'receive', 'seperate': 'separate', 'occured': 'occurred', 'definately': 'definitely', 'untill': 'until',
        'alot': 'a lot', 'wierd': 'weird', 'accross': 'across', 'thier': 'their', 'truely': 'truly', 'grammer': 'grammar',
        'neccessary': 'necessary', 'occassion': 'occasion', 'recomend': 'recommend', 'embarass': 'embarrass',
        'existance': 'existence', 'acheive': 'achieve', 'begining': 'beginning', 'beleive': 'believe', 'calender': 'calendar',
        'cemetary': 'cemetery', 'concious': 'conscious', 'enviroment': 'environment', 'goverment': 'government',
        'harrass': 'harass', 'independant': 'independent', 'judgement?': 'judgment', 'liason': 'liaison',
        'millenium': 'millennium', 'noticable': 'noticeable', 'occurence': 'occurrence', 'persistant': 'persistent',
        'posession': 'possession', 'priviledge': 'privilege', 'publically': 'publicly', 'refered': 'referred',
        'relevent': 'relevant', 'rythm': 'rhythm', 'sieze': 'seize', 'suprise': 'surprise', 'tommorow': 'tomorrow',
        'wich': 'which', 'writting': 'writing', 'lenght': 'length', 'strenght': 'strength', 'heighth': 'height',
        'greatful': 'grateful', 'dissapoint': 'disappoint', 'alright': 'all right'}
VOWEL = re.compile(r"\b(a) ([aeio][a-z]+)\b")
AN = re.compile(r"\b(an) ([b-df-hj-np-tv-z][a-z]+)\b")
AN_OK = {'hour', 'honest', 'honor', 'heir', 'herb', 'honour'}
A_OK = {'one', 'once', 'unit', 'united', 'use', 'used', 'useful', 'user', 'usual', 'uniform', 'union', 'unique', 'university',
        'european', 'eulogy', 'euphoria', 'utility', 'ubiquitous'}
DOUBLED_OK = ('that', 'had', 'is', 'do', 'no', 'very', 'so', 'long', 'far', 'well')
ABBREV = re.compile(r'\b(Mr|Mrs|Ms|Dr|St|Jr|Sr|vs|etc|a\.m|p\.m)\.$')


def quote_style(prose):
    """'curly' or 'straight': whichever double-quote style the prose uses more."""
    curly = prose.count('“') + prose.count('”')
    straight = prose.count('"')
    return 'curly' if curly >= straight else 'straight'


def sweep(text):
    """Every finding in the text: [{"line", "code", "excerpt"}] in file order."""
    paras = count.paragraphs(text)
    style = quote_style(count.prose(text))
    found = []

    def out(i, code, ex):
        found.append({"line": i, "code": code, "excerpt": ex.strip()[:90]})

    for i, line in paras:
        for m in re.finditer(r"\b([A-Za-z]+) \1\b", line):
            if m.group(1).lower() not in DOUBLED_OK:
                out(i, 'DOUBLED', line[max(0, m.start() - 30):m.end() + 30])
        if '  ' in line:
            out(i, 'DOUBLE-SPACE', line[max(0, line.find('  ') - 30):line.find('  ') + 30])
        for m in re.finditer(r"\w [,.;:?!]", line):
            out(i, 'SPACE-BEFORE-PUNCT', line[max(0, m.start() - 30):m.end() + 30])
        q = line.count('“') - line.count('”')
        if q != 0 and not (q == 1 and line.rstrip().endswith(('“',))):
            out(i, 'QUOTES-UNBALANCED', line)
        if style == 'curly' and '"' in line:
            out(i, 'STRAIGHT-QUOTE', line[max(0, line.find('"') - 30):line.find('"') + 30])
        if style == 'straight' and ('“' in line or '”' in line):
            out(i, 'CURLY-QUOTE', line[:80])
        if line.count('"') % 2 == 1 and style == 'straight':
            out(i, 'QUOTES-UNBALANCED', line)
        for w, fix in MISS.items():
            for m in re.finditer(r'\b' + w + r'\b', line, flags=re.I):
                out(i, 'SPELL ' + fix, line[max(0, m.start() - 30):m.end() + 30])
        for m in VOWEL.finditer(line):
            if m.group(2).lower() not in A_OK:
                out(i, 'A-BEFORE-VOWEL', line[max(0, m.start() - 30):m.end() + 30])
        for m in AN.finditer(line):
            if m.group(2).lower() not in AN_OK:
                out(i, 'AN-BEFORE-CONSONANT', line[max(0, m.start() - 30):m.end() + 30])
        for m in re.finditer(r"[.!?]”? ([a-z])", line):
            pre = line[max(0, m.start() - 12):m.start() + 1]
            if not ABBREV.search(pre):
                out(i, 'LOWER-AFTER-STOP', line[max(0, m.start() - 30):m.end() + 30])
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description="Objective grammar and typography findings in manuscript prose (reports only).")
    ap.add_argument("files", nargs="+", help="manuscript files")
    ap.add_argument("--json", action="store_true", help='print {"files": {path: [{"line", "code", "excerpt"}]}}')
    a = ap.parse_args(argv)
    results = {}
    for f in a.files:
        try:
            with open(f, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as e:
            print(f"grammar: {f}: {e.strerror}", file=sys.stderr)
            return 1
        results[f] = sweep(text)
    if a.json:
        print(json.dumps({"files": results}, indent=1, ensure_ascii=False))
    else:
        for f, rows in results.items():
            for r in rows:
                print(f'{f}:{r["line"]}: {r["code"]}: {r["excerpt"]}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
