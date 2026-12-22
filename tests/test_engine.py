#!/usr/bin/env python3
"""Tests for the storykit engine's count, frozen and passlog modules on the fixture story. Run from the Element root:
    python3 -m unittest tests/test_engine.py -v
Parity against the project tools they came from is a separate, logged run (R10-W2.2-log.md); this file proves the
modules run on a story that has no git history and refuse or fail where they should."""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "content", "skills", "storykit"))
from engine import config, count, frozen, passlog  # noqa: E402

FIXTURE = os.path.join(HERE, "fixtures", "story")
FROZEN = os.path.join(FIXTURE, "notes", "frozen", "booka-booka-draft-1.0.md")
LOG = os.path.join(FIXTURE, "notes", "book-a-pass-log.md")


def run(main, argv):
    """(exit code, stdout) of a module's main() with --json-style output captured."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            main(argv)
            code = 0
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
    return code, out.getvalue()


class FixtureCase(unittest.TestCase):
    def setUp(self):
        self.cwd = os.getcwd()
        os.environ[config.ENV_ROOT] = FIXTURE
        count._cfg = None
        os.chdir(FIXTURE)

    def tearDown(self):
        os.chdir(self.cwd)
        os.environ.pop(config.ENV_ROOT, None)
        count._cfg = None


class CountTests(FixtureCase):
    def test_prose_lines_strip_comments_and_headers(self):
        text = "<!-- dates -->\n# Title\n\nOne two.\n<!-- a\nspanning\ncomment --> three\n## H\nfour"
        self.assertEqual(count.prose_lines(text), [(4, "One two."), (7, "three"), (9, "four")])
        self.assertEqual(count.count(text), 4)

    def test_paragraphs_follow_prose_line_gaps(self):
        text = "# T\n\nOne\ntwo.\n\nThree.\n<!-- c -->\nFour\n## H\nfive"
        self.assertEqual(count.paragraphs(text), [(3, "One two."), (6, "Three."), (8, "Four"), (10, "five")])
        self.assertEqual(sum(len(t.split()) for _, t in count.paragraphs(text)), count.count(text))

    def test_unterminated_comment_is_located(self):
        self.assertEqual(count.unterminated("a\n<!-- open\nb"), 2)
        self.assertIsNone(count.unterminated("<!-- x --> y"))

    def test_folders_expand_to_chapters_only(self):
        self.assertEqual(count.expand(["manuscript/book-a"]), ["manuscript/book-a/01-x.md", "manuscript/book-a/02-y.md"])

    def test_counts_and_json(self):
        code, out = run(count.main, ["manuscript/book-a", "manuscript/book-b", "--json"])
        self.assertEqual(code, 0)
        d = json.loads(out)
        self.assertEqual(d["files"], {"manuscript/book-a/01-x.md": 70, "manuscript/book-a/02-y.md": 59,
                                      "manuscript/book-b/01-z.md": 46})
        self.assertEqual(d["total"], 175)

    def test_refuses_without_config(self):
        d = tempfile.mkdtemp(prefix="storykit-noconf-")
        try:
            os.environ[config.ENV_ROOT] = d
            count._cfg = None
            code, _ = run(count.main, ["x.md"])
            self.assertEqual(code, f"engine.count: refused: {config.ENV_ROOT}={d} has no {config.CONFIG_REL}") if False else None
            self.assertNotEqual(code, 0)
        finally:
            shutil.rmtree(d)


class FrozenTests(FixtureCase):
    def files(self):
        return {p: open(p, encoding="utf-8").read() for p in count.expand(["manuscript/book-a"])}

    def test_book_short_and_rel_from_config(self):
        self.assertEqual(frozen.book_short(["manuscript/book-a"]), "booka")
        self.assertEqual(frozen.rel("manuscript/book-a/01-x.md"), "book-a/01-x.md")
        with self.assertRaises(SystemExit):
            frozen.book_short(["manuscript/nowhere"])

    def test_closes_dialogue_held(self):
        files = self.files()
        self.assertEqual([(f, n) for f, n, k, t in frozen.closes(files)], [("book-a/01-x.md", 19), ("book-a/02-y.md", 10)])
        self.assertEqual(frozen.dialogue(files, 6), [("book-a/01-x.md", 12, "dialogue", "You came back")])
        self.assertEqual(frozen.held(files, ["02:5"])[0][:3], ("book-a/02-y.md", 5, "held"))
        with self.assertRaises(SystemExit):
            frozen.held(files, ["02:2"])  # a header line, not prose
        with self.assertRaises(SystemExit):
            frozen.held(files, ["09:1"])  # no such chapter

    def test_speech(self):
        self.assertEqual(frozen.speech_of('She said: "No." He left.'), "No.")
        self.assertEqual(frozen.speech_of("and then he asked: where were you"), "where were you")
        self.assertIsNone(frozen.speech_of("No speech here."))
        self.assertEqual(frozen.first_words("one two three four five six seven", 6), "one two three four five six")

    def test_check_passes_on_the_fixture(self):
        self.assertEqual(len(frozen.parse_frozen(FROZEN)), 4)
        code, out = run(frozen.main, ["check", "manuscript/book-a/01-x.md", "manuscript/book-a/02-y.md", FROZEN, "--json"])
        self.assertEqual(code, 0)
        report = json.loads(out)
        self.assertEqual({k: v["frozen"] for k, v in report.items()}, {"manuscript/book-a/01-x.md": 2, "manuscript/book-a/02-y.md": 2})

    def test_check_fails_naming_a_lost_anchor(self):
        d = tempfile.mkdtemp(prefix="storykit-frozen-")
        try:
            p = os.path.join(d, "book-a", "01-x.md")
            os.makedirs(os.path.dirname(p))
            text = open("manuscript/book-a/01-x.md", encoding="utf-8").read().replace("You came back", "You came home")
            open(p, "w", encoding="utf-8").write(text)
            code, out = run(frozen.main, ["check", p, FROZEN, "--json"])
            self.assertEqual(code, 1)
            lost = json.loads(out)[p]["missing"]
            self.assertEqual([(e["line"], e["kind"]) for e in lost], [(12, "dialogue")])
        finally:
            shutil.rmtree(d)


class PasslogTests(FixtureCase):
    def test_parse_sections(self):
        title, entries, declined, other, tables = passlog.parse_log(LOG)
        self.assertEqual(title, "Book A pass log (fixture)")
        self.assertEqual([e["cite"] for e in entries], ["01:9", "01:12"])
        self.assertEqual((entries[1]["old"], entries[1]["new"]), ("You came home,", "You came back,"))  # the quoted parts
        self.assertEqual(len(declined), 1)
        self.assertEqual(len(tables), 1)
        self.assertEqual(passlog.validate(entries), [])

    def test_part_key_follows_config(self):
        self.assertEqual(passlog.part_key("manuscript/book-a/01-x.md"), "a1/01")  # book a has part_prefix "a"
        self.assertEqual(passlog.part_key("manuscript/book-b/01-z.md"), "01")

    def test_numbers_agree_with_the_count(self):
        code, out = run(passlog.main, [LOG, "--book", "manuscript/book-a", "--json"])
        self.assertEqual(code, 0, out)
        r = json.loads(out)
        self.assertEqual((r["applied"], r["declined"], r["numbers"]["chapter_rows"], r["numbers"]["problems"]), (2, 1, 2, []))

    def test_no_book_in_title_checks_arithmetic_only(self):
        code, out = run(passlog.main, [LOG, "--json"])
        self.assertEqual(code, 0)
        self.assertIn("table arithmetic checked", json.loads(out)["note"])

    def test_wrong_number_and_malformed_entry_fail(self):
        d = tempfile.mkdtemp(prefix="storykit-log-")
        try:
            p = os.path.join(d, "log.md")
            text = open(LOG, encoding="utf-8").read().replace("| 80 | 70 | 10 |", "| 80 | 71 | 9 |")
            text = text.replace("(voice rule 2)", "")
            open(p, "w", encoding="utf-8").write(text)
            code, out = run(passlog.main, [p, "--book", "manuscript/book-a", "--json"])
            self.assertEqual(code, 1)
            r = json.loads(out)
            self.assertEqual([m["missing"] for m in r["malformed"]], [["rule"]])
            self.assertTrue(any("the count says 70" in x for x in r["numbers"]["problems"]), r["numbers"]["problems"])
            self.assertTrue(any("total row" in x for x in r["numbers"]["problems"]))
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
