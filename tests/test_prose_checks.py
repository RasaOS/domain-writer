#!/usr/bin/env python3
"""Tests for the storykit engine's shapes, prose_stats and grammar modules. Run from the Element root:
    python3 -m unittest tests/test_prose_checks.py -v
Uses tests/fixtures/story/ (two books, three chapters, a filled config) and temp copies for the override tests."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STORYKIT = os.path.join(ROOT, "content", "skills", "storykit")
sys.path.insert(0, STORYKIT)
from engine import config, grammar, prose_stats, shapes  # noqa: E402

FIXTURE = os.path.join(HERE, "fixtures", "story")
ENGINE = os.path.join(STORYKIT, "engine")


def fixture_chapters():
    cfg = config.load(FIXTURE)
    out = []
    for folder in cfg.folders():
        d = os.path.join(FIXTURE, folder)
        out += sorted(os.path.join(d, f) for f in os.listdir(d) if cfg.chapter_re.match(f))
    return out


def run(module, *args, env=None):
    e = dict(os.environ)
    e.pop(config.ENV_ROOT, None)
    e.update(env or {})
    return subprocess.run([sys.executable, "-m", "engine." + module, *args], capture_output=True, text=True, env=e, cwd=STORYKIT)


class ShapesTests(unittest.TestCase):
    def test_default_caps_file_is_the_shape(self):
        rows = shapes.read_caps(shapes.DEFAULT_CAPS)
        self.assertEqual(len(rows), 16)
        self.assertEqual(rows[0][0], "the way")
        self.assertEqual(rows[0][2], 0.6)

    def test_load_caps_without_override_is_the_default(self):
        self.assertEqual(shapes.load_caps(root=FIXTURE), shapes.merge(shapes.read_caps(shapes.DEFAULT_CAPS), []))

    def test_override_replaces_appends_and_drops(self):
        d = tempfile.mkdtemp(prefix="storykit-shapes-")
        try:
            shutil.copytree(FIXTURE, os.path.join(d, "story"))
            root = os.path.join(d, "story")
            cfg = config.load(root)
            os.makedirs(cfg.abspath(cfg.styles_dir), exist_ok=True)
            with open(cfg.abspath(os.path.join(cfg.styles_dir, shapes.OVERRIDE_NAME)), "w", encoding="utf-8") as f:
                json.dump({"shapes": [{"name": "the way", "regex": r"\bthe way\b", "cap": 9.0},
                                      {"name": "the sort of", "regex": r"\bthe sort of\b", "cap": 0.1},
                                      {"name": "I think", "cap": None}]}, f)
            caps = dict((n, (rx, c)) for n, rx, c in shapes.load_caps(root=root))
            self.assertEqual(caps["the way"][1], 9.0)
            self.assertEqual(caps["the sort of"][1], 0.1)
            self.assertNotIn("I think", caps)
            self.assertEqual(len(caps), 16)  # 16 defaults - 1 dropped + 1 appended
        finally:
            shutil.rmtree(d)

    def test_check_counts_and_lists(self):
        text = "# H\n\n<!-- c -->\nShe did it the way he did. The way out.\n"
        r = shapes.check(text, [("the way", r"\bthe way\b", 0.1)], listing=True)
        self.assertEqual(r["words"], 10)
        self.assertEqual(r["shapes"]["the way"]["hits"], 2)
        self.assertTrue(r["shapes"]["the way"]["over"])
        self.assertEqual(len(r["shapes"]["the way"]["lines"]), 2)

    def test_cli_refuses_without_config_or_caps(self):
        p = run("shapes", fixture_chapters()[0], env={config.ENV_ROOT: tempfile.gettempdir()})
        self.assertEqual(p.returncode, 3, p.stderr)
        self.assertIn("refused", p.stderr)

    def test_cli_json_on_the_fixture(self):
        files = fixture_chapters()
        p = run("shapes", "--json", *files, env={config.ENV_ROOT: FIXTURE})
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertEqual(sorted(data["files"]), sorted(files))
        self.assertEqual(len(data["caps"]), 16)
        with open(files[0], encoding="utf-8") as f:
            self.assertIn("the sort of", f.read())  # the fixture's own shape, uncounted today

    def test_cli_bad_caps_file_is_refused_by_name(self):
        d = tempfile.mkdtemp(prefix="storykit-caps-")
        try:
            bad = os.path.join(d, "caps.json")
            with open(bad, "w", encoding="utf-8") as f:
                json.dump({"shapes": [{"name": "x", "regex": "(", "cap": 1}]}, f)
            p = run("shapes", "--caps", bad, fixture_chapters()[0])
            self.assertEqual(p.returncode, 3)
            self.assertIn('"x" regex', p.stderr)
        finally:
            shutil.rmtree(d)


class ProseStatsTests(unittest.TestCase):
    def test_stats_on_the_fixture(self):
        with open(fixture_chapters()[0], encoding="utf-8") as f:
            r = prose_stats.stats(f.read(), listing=True)
        self.assertGreater(r["words"], 40)
        self.assertEqual(r["paragraphs"], 4)
        self.assertGreaterEqual(r["sentences"], 6)
        self.assertEqual(len(r["longest_sentences"]), 3)
        for k in ("adverbs_per_1k", "filters_per_1k", "hedges_per_1k", "dialogue_share_pct", "short_close_pct"):
            self.assertIn(k, r)

    def test_cli_json(self):
        files = fixture_chapters()
        p = run("prose_stats", "--json", "-l", *files)
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertEqual(sorted(data["files"]), sorted(files))
        self.assertIn("one_line_paragraphs", data["files"][files[0]])


class GrammarTests(unittest.TestCase):
    def test_findings_by_code_and_line(self):
        text = ('# Title\n\n<!-- a header comment with "straight" quotes -->\n\n'
                '“She came back,” he said. the dock was was dark .\n\nAn hour later an book fell on a apple.\n'
                'Nothing untill morning.\n')
        codes = {(r["line"], r["code"]) for r in grammar.sweep(text)}
        self.assertIn((5, "DOUBLED"), codes)
        self.assertIn((5, "SPACE-BEFORE-PUNCT"), codes)
        self.assertIn((5, "LOWER-AFTER-STOP"), codes)
        self.assertIn((7, "AN-BEFORE-CONSONANT"), codes)
        self.assertIn((7, "A-BEFORE-VOWEL"), codes)
        self.assertIn((7, "SPELL until"), codes)
        self.assertFalse(any(c == "STRAIGHT-QUOTE" for _, c in codes))  # the comment's quotes are not prose

    def test_prose_under_a_header_without_a_blank_line_is_checked(self):
        rows = grammar.sweep("# Title\nthe the dock.\n")
        self.assertEqual([(r["line"], r["code"]) for r in rows], [(2, "DOUBLED")])

    def test_clean_text_has_no_findings(self):
        self.assertEqual(grammar.sweep("“Fine,” she said. He did not answer.\n"), [])

    def test_cli_json_on_the_fixture(self):
        files = fixture_chapters()
        p = run("grammar", "--json", *files)
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertEqual(sorted(data["files"]), sorted(files))
        for rows in data["files"].values():
            for r in rows:
                self.assertEqual(set(r), {"line", "code", "excerpt"})


class HygieneTests(unittest.TestCase):
    def test_no_story_facts_in_engine(self):
        for name in os.listdir(ENGINE):
            if name.endswith(".py"):
                with open(os.path.join(ENGINE, name), encoding="utf-8") as f:
                    self.assertNotIn("nevermere", f.read().lower(), name)


if __name__ == "__main__":
    unittest.main()
