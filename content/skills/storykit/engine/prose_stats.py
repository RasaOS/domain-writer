#!/usr/bin/env python3
"""storykit engine — prose statistics for a literary review's Numbers section.

Sentence lengths (mean, median, spread, very short, very long), the commonest sentence openers, dialogue share,
paragraphs closing on a short sentence, -ly adverbs, filter verbs (I saw / felt / knew), "not X but Y" frames,
triads, rhetorical questions in narration, hedges, italics, dashes, semicolons, exclamation marks, and uncommon
words used four or more times. Headers and <!-- --> comments are stripped first (`count.prose_lines`, the one
stripper; a paragraph is `count.paragraphs`, a run of consecutive prose lines). The bracketed guides are a
reviewer's rules of thumb; the numbers are evidence for an editor's judgment, not a verdict.

Usage: python3 -m engine.prose_stats <file.md> [more files] [-l] [--json]
  -l lists the three longest sentences and counts one-line paragraphs. Exit 0 ok, 1 a file could not be read, 2 usage.
From a skill or function:
    from engine import prose_stats
    prose_stats.stats(text) -> {"words", "paragraphs", "sentences", "sentence_length": {...}, "openers": [...], ...}
"""
import argparse
import json
import re
import statistics as st
import sys
from collections import Counter

from . import count

FILTER = re.compile(r'\bI (saw|heard|felt|knew|watched|noticed|realized|realised|could see|could hear|could feel|remember|remembered)\b')
ADV = re.compile(r'\b[a-z]+ly\b')
HEDGE = re.compile(r'\b(a little|almost|something like|a kind of|somehow|perhaps|rather)\b')
NOTBUT = re.compile(r'\bnot\b[^.;]{1,60}\bbut\b')
TRIAD = re.compile(r'\b\w+, \w+(?: \w+)?,? and \w+\b')
ITAL = re.compile(r'(?<!\*)\*[^*\n]+\*(?!\*)')
QUOTE = re.compile(r'"[^"]*"|“[^”]*”')
QMARK_IN_DIAL = re.compile(r'\?["”]')
STOP = set('the a an and or but of to in on at by for with from as is was were be been it its that this these those i you '
           'he she we they me him her them my your his our their not no so if then than when where which who what how there '
           'here out up down over under into back one two'.split())
GUIDES = {"opener_share": "no opener above ~25% of sentences", "short_close": "under 25%; past that the aphoristic close is a tic",
          "adverbs": "under 4", "filters": "under 3", "hedges": "under 2"}


def paragraphs(text):
    """count.paragraphs (runs of consecutive prose lines) minus a lone '---', which is a scene break, not a paragraph."""
    return [(n, p) for n, p in count.paragraphs(text) if p != '---']


def sentences(t):
    t = re.sub(r'\s+', ' ', t)
    return [p.strip() for p in re.split(r'(?<=[.!?])["”’]?\s+(?=[A-Z"“‘])', t) if p.strip()]


def pct(n, d):
    return 100 * n // max(1, d)


def stats(text, listing=False):
    """Every number the report prints, as one dict (rates are per 1,000 prose words)."""
    t = count.prose(text)
    words = t.split()
    W = max(1, len(words))
    per = lambda n: 1000 * n / W  # noqa: E731
    paras = [p for _, p in paragraphs(text)]
    S = sentences(t)
    L = [len(s.split()) for s in S] or [0]
    short = sum(1 for x in L if x <= 5)
    long_ = sum(1 for x in L if x >= 35)
    starts = Counter(s.split()[0].strip('"“‘') for s in S if s.split())
    dial = sum(len(m) for m in QUOTE.findall(t))
    short_end = sum(1 for p in paras if len(sentences(p)[-1].split()) <= 6) if paras else 0
    toks = [w.lower().strip('"“”‘’.,;:!?()') for w in words]
    rep = [(w, n) for w, n in Counter(w for w in toks if len(w) >= 6 and w not in STOP).most_common(40) if n >= 4]
    out = {
        "words": W, "paragraphs": len(paras), "sentences": len(S),
        "sentence_length": {"mean": st.mean(L), "median": st.median(L), "sd": st.pstdev(L),
                            "short_le5": short, "short_le5_pct": pct(short, len(L)), "long_ge35": long_},
        "openers": starts.most_common(5),
        "dialogue_share_pct": pct(dial, len(t)),
        "short_close": short_end, "short_close_pct": pct(short_end, len(paras)),
        "adverbs_per_1k": per(len(ADV.findall(t))), "filters_per_1k": per(len(FILTER.findall(t))),
        "not_but": len(NOTBUT.findall(t)), "triads": len(TRIAD.findall(t)),
        "rhetorical_questions": t.count("?") - len(QMARK_IN_DIAL.findall(t)),
        "hedges_per_1k": per(len(HEDGE.findall(t))),
        "italics": len(ITAL.findall(t)), "em_dashes": t.count(chr(8212)), "semicolons": t.count(";"), "exclamations": t.count("!"),
        "repeats": rep[:15],
    }
    if listing:
        out["longest_sentences"] = [s[:200] for s in sorted(S, key=lambda s: -len(s.split()))[:3]]
        out["one_line_paragraphs"] = sum(1 for p in paras if len(sentences(p)) == 1)
    return out


def report(path, r, listing):
    sl = r["sentence_length"]
    print(f'== {path}  ({r["words"]:,} prose words, {r["paragraphs"]} paragraphs, {r["sentences"]} sentences)')
    print(f'  sentence length: mean {sl["mean"]:.1f}  median {sl["median"]:.0f}  sd {sl["sd"]:.1f}   '
          f'<=5 words {sl["short_le5"]} ({sl["short_le5_pct"]}%)   >=35 words {sl["long_ge35"]}')
    print('  sentence openers (top 5): ' + ', '.join(f'{w} {n}' for w, n in r["openers"]) + f'   [guide: {GUIDES["opener_share"]}]')
    print(f'  dialogue share: {r["dialogue_share_pct"]}% of characters')
    print(f'  paragraphs ending on a sentence of <=6 words: {r["short_close"]} ({r["short_close_pct"]}%)   [guide: {GUIDES["short_close"]}]')
    print(f'  -ly adverbs: {r["adverbs_per_1k"]:.1f}/1k   filter verbs (I saw/felt/knew...): {r["filters_per_1k"]:.1f}/1k   '
          f'[guides: adverbs {GUIDES["adverbs"]}; filters {GUIDES["filters"]}]')
    print(f'  "not X but Y" frames: {r["not_but"]}   triads (a, b and c): {r["triads"]}   rhetorical questions in narration: {r["rhetorical_questions"]}')
    print(f'  hedges (a little, almost, something like, a kind of, somehow, perhaps, rather): {r["hedges_per_1k"]:.1f}/1k   [guide: {GUIDES["hedges"]}]')
    print(f'  italics: {r["italics"]}   em dashes: {r["em_dashes"]}   semicolons: {r["semicolons"]}   exclamation marks: {r["exclamations"]}')
    print('  uncommon words used 4+ times: ' + ', '.join(f'{w} {n}' for w, n in r["repeats"]))
    if listing:
        print('  longest sentences:')
        for s in r["longest_sentences"]:
            print('     ', s)
        print('  one-line paragraphs:', r["one_line_paragraphs"])


def main(argv=None):
    ap = argparse.ArgumentParser(description="Prose statistics for a literary review (numbers, not verdicts).")
    ap.add_argument("files", nargs="+", help="manuscript files")
    ap.add_argument("-l", "--list", action="store_true", help="list the longest sentences and count one-line paragraphs")
    ap.add_argument("--json", action="store_true", help='print {"files": {path: stats}}')
    a = ap.parse_args(argv)
    results = {}
    for f in a.files:
        try:
            with open(f, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as e:
            print(f"prose_stats: {f}: {e.strerror}", file=sys.stderr)
            return 1
        results[f] = stats(text, a.list)
    if a.json:
        print(json.dumps({"files": results}, indent=1, ensure_ascii=False))
    else:
        for f, r in results.items():
            report(f, r, a.list)
    return 0


if __name__ == "__main__":
    sys.exit(main())
