#!/usr/bin/env python3
"""Tests for the storykit engine's style checks. Run from the Element root:
    python3 -m unittest tests/test_style.py -v
Uses tests/fixtures/story/ (two chapters of book-a by Ann, one of book-b by Bo, and voice/styles/{bo,ann}.json:
ann inherits bo, drops a row, overrides two targets and adds a when/scope row and a position row)."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "content", "skills", "storykit"))
from engine import config, style  # noqa: E402

FIXTURE = os.path.join(HERE, "fixtures", "story")
STYLES = os.path.join(FIXTURE, "voice", "styles")
A1 = os.path.join(FIXTURE, "manuscript", "book-a", "01-x.md")
A2 = os.path.join(FIXTURE, "manuscript", "book-a", "02-y.md")
B1 = os.path.join(FIXTURE, "manuscript", "book-b", "01-z.md")


def run(argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = style.main(["--root", FIXTURE] + argv)
    return code, out.getvalue()


class LoadTests(unittest.TestCase):
    def test_fixture_styles_and_schema_are_json(self):
        for f in ("bo", "ann"):
            with open(os.path.join(STYLES, f + ".json"), encoding="utf-8") as fh:
                json.load(fh)
        with open(os.path.join(ROOT, "content", "skills", "storykit", "references", "style.schema.json"), encoding="utf-8") as fh:
            json.load(fh)

    def test_inheritance_keeps_order_drops_and_overrides(self):
        bo = style.load("bo", STYLES)
        ann = style.load("ann", STYLES)
        self.assertEqual(ann["chain"], ["ann", "bo"])
        bo_names = [r["name"] for r in bo["rows"]]
        ann_names = [r["name"] for r in ann["rows"]]
        self.assertNotIn('"That is" opener', ann_names)
        self.assertEqual(ann_names[: len(bo_names) - 1], [n for n in bo_names if n != '"That is" opener'])
        self.assertEqual(ann_names[-2:], ["the brother on the page", "Ann outside the opening paragraph"])
        mean = next(r for r in ann["rows"] if r["name"] == "mean sentence")
        self.assertEqual(mean["target"], {"min": 10, "max": 30})
        self.assertEqual(mean["inherited"], "bo")
        self.assertTrue(mean["overrides"])
        self.assertIsNone(next(r for r in ann["rows"] if r["name"] == "quotation marks")["target"])
        self.assertEqual(next(r for r in bo["rows"] if r["name"] == "mean sentence")["target"], {"max": 12})

    def test_refusals_name_file_and_key(self):
        d = tempfile.mkdtemp(prefix="style-")
        try:
            def write(name, data):
                with open(os.path.join(d, name + ".json"), "w", encoding="utf-8") as fh:
                    json.dump(data, fh)
            write("base", {"id": "base", "rows": [{"name": "words", "kind": "words", "target": None}]})
            cases = [
                ({"id": "wrong", "rows": []}, 'id "wrong" is not the file name'),
                ({"id": "t", "rows": [{"name": "x", "kind": "count"}]}, 'needs a "pattern"'),
                ({"id": "t", "rows": [{"name": "x", "kind": "count", "pattern": "("}]}, "not a regular expression"),
                ({"id": "t", "rows": [{"name": "x", "kind": "nope"}]}, "unknown kind"),
                ({"id": "t", "rows": [{"name": "x", "kind": "words", "target": {"eq": 1}}]}, 'target keys are min, max'),
                ({"id": "t", "rows": [{"name": "x", "kind": "sections_open_on", "pattern": "a", "target": {"max": 1}}]}, 'target keys are min_ratio, max_ratio'),
                ({"id": "t", "rows": [{"name": "x", "kind": "words", "except_files": ["("]}]}, "except_files '(' is not a regex"),
                ({"id": "t", "rows": [{"name": "x", "kind": "wordlist"}]}, 'kind wordlist needs "words_file"'),
                ({"id": "t", "rows": [{"name": "x", "kind": "words", "colour": 1}]}, 'unknown key "rows[0].colour"'),
                ({"id": "t", "inherits": "base", "keep": ["nothing"], "rows": []}, '"keep" names "nothing"'),
                ({"id": "t", "inherits": "base", "keep": ["words"], "drop": ["words"], "rows": []}, 'not both'),
                ({"id": "t", "keep": ["words"], "rows": []}, 'need "inherits"'),
                ({"id": "t", "inherits": "base", "rows": [{"name": "new", "target": None}]}, 'overrides nothing and has no "kind"'),
                ({"id": "t", "inherits": "t", "rows": []}, "in a circle"),
            ]
            for data, text in cases:
                write("t", data)
                with self.assertRaises(style.StyleError) as e:
                    style.load("t", d)
                self.assertIn(text, str(e.exception), msg=json.dumps(data))
            with self.assertRaises(style.StyleError) as e:
                style.load("missing", d)
            self.assertIn("no style file", str(e.exception))
        finally:
            shutil.rmtree(d)


class CheckTests(unittest.TestCase):
    def test_measures_on_the_fixture(self):
        bo = style.load("bo", STYLES)
        [(row_words, v, m, _, _), *rest] = style.check(bo, [B1])
        self.assertEqual(row_words["name"], "words")
        self.assertEqual(v[B1], 46)  # 21 + 8 + 5 + 12 words in four sentences
        by = {r["name"]: (vals[B1], marks[B1]) for r, vals, marks, _, _ in [(row_words, v, m, None, None)] + rest}
        self.assertEqual(by["the lamp"], (1, False))
        self.assertEqual(by['"That is" opener'], (1, True))
        self.assertEqual(by["long sentences"], (1, True))  # the first sentence has 21 words
        self.assertEqual(by["sections opening on a time"], ("0/1", False))  # one section; it opens on Bo, not a time
        self.assertEqual(by["by hand"], ("by hand", False))
        self.assertEqual(by["quotation marks"], (0, False))
        self.assertIsInstance(by["mean sentence"][0], float)

    def test_dialogue_is_stripped_for_sentence_rows_only(self):
        bo = style.load("bo", STYLES)
        res = {r["name"]: vals[A1] for r, vals, _, _, _ in style.check(bo, [A1])}
        self.assertEqual(res["quotation marks"], 2)  # the regex row sees the speech
        self.assertEqual(res['"That is" opener'], 0)
        self.assertEqual(res["words"], 70)

    def test_sections_and_position_on_made_text(self):
        text = "**Monday.**\n\nAt six the lamp came on. Ann saw it.\n\n---\n\nNobody came. Ann waited and Ann counted.\n"
        t = style.narration(text)
        row = {"name": "s", "kind": "sections_open_on", "pattern": r"\b(six|morning)\b", "flags": "i"}
        # two sections at the --- line; the first's opening sentence (up to its first '.') is the dateline, as voice-stats read it
        self.assertEqual(style.measure(row, t, style.sentences(t)), "0/2")
        t2 = style.narration(text.split("\n\n", 1)[1])
        self.assertEqual(style.measure(row, t2, style.sentences(t2)), "1/2")  # without the dateline the six opens section one
        row = {"name": "p", "kind": "position", "pattern": r"\bAnn\b"}
        self.assertEqual(style.measure(row, t, style.sentences(t)), 2)  # the dateline is skipped; Ann once in the opener, twice after

    def test_when_scope_and_position(self):
        ann = style.load("ann", STYLES)
        res = {r["name"]: (vals, bv, bm) for r, vals, _, bv, bm in style.check(ann, [A1, A2])}
        vals, bv, bm = res["the brother on the page"]
        self.assertEqual(vals[A1], 1)      # the porch is in 01-x
        self.assertEqual(vals[A2], "-")    # no porch in 02-y: the row does not apply
        self.assertEqual((bv, bm), (1, False))
        vals, _, _ = res["Ann outside the opening paragraph"]
        self.assertEqual(vals[A1], 0)      # Ann is named in the first prose paragraph only
        self.assertEqual(vals[A2], 0)      # 02-y names her in its first paragraph too

    def test_ratio_targets_exceptions_and_wordlist(self):
        text = "At six the lamp came on. Ann saw it.\n\n---\n\nNobody came. Ann waited.\n"
        t = style.narration(text)
        row = {"name": "s", "kind": "sections_open_on", "pattern": r"\bsix\b", "target": {"min_ratio": 0.5}}
        self.assertTrue(style.meets(row["target"], style.measure(row, t, [])))          # 1/2 >= 0.5
        self.assertFalse(style.meets({"min_ratio": 0.75}, "1/2"))
        self.assertFalse(style.meets({"max_ratio": 0}, "1/2"))
        self.assertTrue(style.meets({"max_ratio": 0}, "0/2"))
        self.assertTrue(style.meets({"min_ratio": 1}, "0/0"))                          # no sections: nothing to judge
        files = ["/x/01-a.md", "/x/02-b.md", "/x/03-c.md"]
        row = {"name": "t", "except_files": ["^01-", "last"]}
        self.assertEqual([style.exempt(row, f, files) for f in files], [True, False, True])
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
            fh.write("# words\n\nA note line.\n\n- okay / OK (reads modern), weekend (as a noun: avoid), hello as a greeting, electric anything, keg party, process (verb)\n")
            path = fh.name
        try:
            words = [w for w, _ in style.wordlist(path)]
            self.assertEqual(words, ["okay", "OK", "electric", "keg party"])
            self.assertEqual(style.words_skipped(path), ["weekend", "hello as a greeting", "process"])  # uses, not words: not checked
            row = {"name": "w", "kind": "wordlist", "words_file": path, "_words_path": path, "target": {"max": 0}}
            t2 = "It was okay, an electric weekend; hello. A Keg Party, she said; okayness aside."
            self.assertEqual(style.measure(row, t2, []), 3)          # okay, electric, keg party; not okayness, hello or weekend
            self.assertEqual(style.words_hit(row, t2), ["electric", "keg party", "okay"])
        finally:
            os.remove(path)

    def test_command_line_infers_the_style_from_the_book(self):
        code, out = run(["check", B1])
        self.assertEqual(code, 0)
        lines = out.splitlines()
        self.assertEqual(lines[0].split(), ["measure", "01-z"])
        self.assertIn("the lamp", out)
        self.assertIn('"That is" opener', out)
        self.assertTrue(any(l.startswith('"That is" opener') and l.rstrip().endswith("1 !") for l in lines))
        code, out = run(["check", A1, B1])
        self.assertEqual(code, 3)  # two narrators, no --style
        code, out = run(["check", A1, "--style", "ann", "--json"])
        d = json.loads(out)
        self.assertEqual(d["style"], "ann")
        self.assertEqual(d["chain"], ["ann", "bo"])
        self.assertIn("book", d["rows"][-2])
        code, out = run(["check", A1, "--style", "nobody"])
        self.assertEqual(code, 3)

    def test_brief(self):
        code, out = run(["brief", "ann"])
        self.assertEqual(code, 0)
        self.assertIn("inherits bo", out)
        self.assertIn("from bo, overridden", out)
        code, out = run(["brief", "ann", "--json"])
        self.assertEqual(json.loads(out)["id"], "ann")


class ListSplitTests(unittest.TestCase):
    def test_list(self):
        code, out = run(["list", A2])
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("6 sentences") or out.startswith("5 sentences"), out.splitlines()[0])
        self.assertIn("LONG", out)
        self.assertIn("SHAPE", out)
        self.assertIn("LAMP 0", out)
        code, out = run(["list", B1])
        self.assertEqual(code, 3)  # bo has no list block

    def test_split_writes_a_copy_and_counts(self):
        d = tempfile.mkdtemp(prefix="split-")
        try:
            shutil.copytree(FIXTURE, os.path.join(d, "story"))
            target = os.path.join(d, "story", "manuscript", "book-a", "02-y.md")
            before = open(target, encoding="utf-8").read()
            out = io.StringIO()
            with redirect_stdout(out):
                code = style.main(["--root", os.path.join(d, "story"), "split", target])
            self.assertEqual(code, 0)
            self.assertRegex(out.getvalue().strip(), r"^split \d+$")
            after = open(target, encoding="utf-8").read()
            self.assertEqual(out.getvalue().strip(), "split 0")  # nothing over 15 words splits cleanly here
            self.assertEqual(after, before)                      # a no-op writes nothing
            one_line = "Ann walked the long way and arrived late, as everyone always did, and nobody remarked on it. She sat.\n"
            with open(target, "w", encoding="utf-8") as fh:
                fh.write(one_line)
            out = io.StringIO()
            with redirect_stdout(out):
                code = style.main(["--root", os.path.join(d, "story"), "split", target, "--over", "10"])
            self.assertEqual(code, 0)
            self.assertEqual(out.getvalue().strip(), "split 1")
            after = open(target, encoding="utf-8").read()
            # the file's final newline becomes a trailing space, as the original did (the split at `\s+` leaves an empty tail)
            self.assertEqual(after, "Ann walked the long way and arrived late, as everyone always did. Nobody remarked on it. She sat. ")
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
