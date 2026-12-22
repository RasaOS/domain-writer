#!/usr/bin/env python3
"""Tests for the storykit engine's config loader. Run from the Element root:
    python3 -m unittest tests/test_config.py -v
Uses tests/fixtures/story/ (a two-book, two-chapter story with a filled config) and seed/writer.config.json.template."""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "content", "skills", "storykit"))
from engine import config  # noqa: E402

FIXTURE = os.path.join(HERE, "fixtures", "story")
SEED = os.path.join(ROOT, "seed", "writer.config.json.template")


def fixture_data():
    with open(os.path.join(FIXTURE, config.CONFIG_REL), encoding="utf-8") as f:
        return json.load(f)


class TempStory:
    """A copy of the fixture config in a temp project, edited by a function, for one refusal test."""

    def __init__(self, edit):
        self.edit = edit

    def __enter__(self):
        self.dir = tempfile.mkdtemp(prefix="storykit-")
        os.makedirs(os.path.join(self.dir, ".rasa", "local"))
        data = fixture_data()
        self.edit(data)
        with open(os.path.join(self.dir, config.CONFIG_REL), "w", encoding="utf-8") as f:
            json.dump(data, f)
        return self.dir

    def __exit__(self, *a):
        shutil.rmtree(self.dir)


class LoadTests(unittest.TestCase):
    def setUp(self):
        self.cwd = os.getcwd()
        os.environ.pop(config.ENV_ROOT, None)

    def tearDown(self):
        os.chdir(self.cwd)

    def test_fixture_and_seed_are_json(self):
        fixture_data()
        with open(SEED, encoding="utf-8") as f:
            json.load(f)

    def test_loads_from_a_subfolder(self):
        os.chdir(os.path.join(FIXTURE, "manuscript", "book-a"))
        cfg = config.load()
        self.assertEqual(cfg.series, "Fixture Story")
        self.assertEqual(cfg.root, FIXTURE)
        self.assertEqual([b.id for b in cfg.books], ["a", "b"])

    def test_books_by_id_short_and_alias(self):
        cfg = config.load(FIXTURE)
        self.assertIs(cfg.book("a"), cfg.book("booka"))
        self.assertIs(cfg.book("a"), cfg.book("A"))
        self.assertEqual(cfg.folders("b"), ["manuscript/book-b"])
        self.assertEqual(cfg.folders(), ["manuscript/book-a", "manuscript/book-b"])
        self.assertTrue(cfg.book("a").drop_scene_headers)
        self.assertFalse(cfg.book("b").drop_scene_headers)
        self.assertEqual(cfg.book_for_folder("manuscript/book-b/").id, "b")
        with self.assertRaises(config.ConfigError) as e:
            cfg.book("c")
        self.assertIn('no book "c"', str(e.exception))

    def test_tags(self):
        cfg = config.load(FIXTURE)
        self.assertEqual(cfg.tag("a", 2, 1), "booka-draft-2.1")
        book, major, minor = cfg.parse_tag("bookb-draft-3.0")
        self.assertEqual((book.id, major, minor), ("b", 3, 0))
        self.assertIsNone(cfg.parse_tag("bookb-draft-1"))
        self.assertIsNone(cfg.parse_tag("rough-draft-v1"))

    def test_chapter_pattern_and_paths(self):
        cfg = config.load(FIXTURE)
        self.assertTrue(cfg.chapter_re.match("01-x.md"))
        self.assertFalse(cfg.chapter_re.match("README.md"))
        self.assertEqual(cfg.manifest("a"), "tools/pdf/assets-a.py")
        self.assertIsNone(cfg.manifest("b"))
        self.assertEqual(cfg.abspath(cfg.style_guide), os.path.join(FIXTURE, "voice", "style-guide.md"))

    def test_env_root(self):
        os.environ[config.ENV_ROOT] = FIXTURE
        try:
            self.assertEqual(config.find_root("/"), FIXTURE)
        finally:
            del os.environ[config.ENV_ROOT]

    def test_fixture_chapters_exist(self):
        cfg = config.load(FIXTURE)
        for folder in cfg.folders():
            files = sorted(f for f in os.listdir(os.path.join(FIXTURE, folder)) if cfg.chapter_re.match(f))
            self.assertTrue(files, folder)
        self.assertEqual(sorted(os.listdir(os.path.join(FIXTURE, "manuscript", "book-a"))), ["01-x.md", "02-y.md"])

    def test_to_dict_round_trips(self):
        cfg = config.load(FIXTURE)
        self.assertEqual(cfg.to_dict(), fixture_data())
        config.validate(cfg.to_dict())


class RefusalTests(unittest.TestCase):
    def refuses(self, edit, needle):
        with TempStory(edit) as d:
            with self.assertRaises(config.ConfigError) as e:
                config.load(d)
            self.assertIn(needle, str(e.exception))

    def test_missing_key_is_named(self):
        self.refuses(lambda d: d.pop("frozen_dir"), 'missing key "frozen_dir"')

    def test_missing_book_key_is_named(self):
        self.refuses(lambda d: d["books"][1].pop("narrator"), 'missing key "books[1].narrator"')

    def test_wrong_type_is_named(self):
        self.refuses(lambda d: d.update(books="manuscript"), '"books" must be a list, got string')

    def test_unknown_key_is_named(self):
        self.refuses(lambda d: d.update(stlye_guide="x"), 'unknown key "stlye_guide"')

    def test_todo_is_named(self):
        self.refuses(lambda d: d["books"][0].update(title="TODO the title"), '"books[0].title" is still TODO')

    def test_duplicate_name_is_named(self):
        self.refuses(lambda d: d["books"][1].update(short="booka"), 'book name "booka"')

    def test_id_equal_to_short_is_one_name(self):
        with TempStory(lambda d: d["books"][1].update(id="bookb")) as d:
            self.assertEqual(config.load(d).book("bookb").names(), ["bookb", "bookb"])

    def test_tag_pattern_needs_fields(self):
        self.refuses(lambda d: d.update(tag_pattern="{short}-draft-{major}"), "must contain {minor}")

    def test_bad_regex_is_named(self):
        self.refuses(lambda d: d.update(chapter_pattern="^(\\d{2}"), '"chapter_pattern" is not a regular expression')

    def test_manifest_for_unknown_book(self):
        self.refuses(lambda d: d["pdf"]["manifests"].update(z="x"), '"pdf.manifests.z" is not a book id')

    def test_no_config_names_the_path(self):
        d = tempfile.mkdtemp(prefix="storykit-empty-")
        try:
            os.makedirs(os.path.join(d, ".rasa"))
            with self.assertRaises(config.ConfigError) as e:
                config.load(None, start=d)
            self.assertIn(config.CONFIG_REL, str(e.exception))
        finally:
            shutil.rmtree(d)


class SeedTests(unittest.TestCase):
    def test_seed_has_exactly_the_schema_keys(self):
        with open(SEED, encoding="utf-8") as f:
            seed = json.load(f)
        self.assertEqual(set(seed), set(config.TOP) | set(config.TOP_OPTIONAL))
        self.assertEqual(set(seed["pdf"]), set(config.PDF))
        self.assertEqual(set(seed["books"][0]), set(config.BOOK_REQUIRED))

    def test_rulings_is_optional(self):
        cfg = config.load(FIXTURE)  # the fixture config has no rulings key
        self.assertIsNone(cfg.rulings)
        self.assertNotIn("rulings", cfg.to_dict())
        with open(SEED, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["rulings"], "ledgers/decisions.md")

    def test_seed_is_refused_until_filled(self):
        with open(SEED, encoding="utf-8") as f:
            seed = json.load(f)
        with self.assertRaises(config.ConfigError) as e:
            config.validate(seed)
        self.assertIn('"series" is still TODO', str(e.exception))

    def test_seed_loads_once_filled(self):
        with open(SEED, encoding="utf-8") as f:
            seed = json.load(f)
        seed["series"] = "S"
        seed["books"][0].update(title="T", narrator="n")
        seed["restore_owner"] = "R"
        seed["pdf"]["css"] = "book.css"
        cfg = config.validate(seed)
        self.assertEqual(cfg.book("book1").id, "1")


if __name__ == "__main__":
    unittest.main()
