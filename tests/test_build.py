#!/usr/bin/env python3
"""Tests for engine/build.py, the designed reader PDF. Run from the Element root:
    python3 -m unittest tests/test_build.py -v
The text pipeline, the assembly (parts, chapters, episodes, plates, gallery), the version string, the notice and the
imprint are tested without any external tool. The pandoc step runs when pandoc is installed; the browser step when
Google Chrome and pdfinfo are; the text-only build when reportlab is. The project is tests/fixtures/story/ or a
temporary copy of it."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ENGINE = os.path.join(ROOT, "content", "skills", "storykit")
FIXTURE = os.path.join(HERE, "fixtures", "story")
sys.path.insert(0, ENGINE)
from engine import build, config  # noqa: E402

PANDOC = shutil.which("pandoc") is not None
CHROME = os.path.isfile(build.DEFAULT_CHROME) and shutil.which("pdfinfo") is not None
try:
    import reportlab  # noqa: F401
    REPORTLAB = True
except ImportError:
    REPORTLAB = False


def run(*argv, root=FIXTURE):
    env = dict(os.environ, PYTHONPATH=ENGINE)
    return subprocess.run([sys.executable, "-m", "engine.build", *argv], cwd=root, env=env, capture_output=True, text=True)


def png(path, w=40, h=60):
    from PIL import Image
    Image.new("RGB", (w, h), (120, 90, 60)).save(path)
    return path


class TempProject:
    """A copy of the fixture story to edit, with a manifest, a cover and a plate image."""

    def __init__(self, extra_book=None, pdf_extra=None):
        self.dir = tempfile.mkdtemp(prefix="build-")
        self.root = os.path.join(self.dir, "story")
        shutil.copytree(FIXTURE, self.root)
        cfgp = os.path.join(self.root, ".rasa", "local", "writer.json")
        with open(cfgp, encoding="utf-8") as fh:
            d = json.load(fh)
        d["books"][0].update(subtitle="A fixture, told by Ann", parts=[["manuscript/book-a", "Part One", "The Water"]],
                             notice="<p>A draft of <i>{title}</i>, {label_lower} of <i>{series}</i>.</p>")
        d["books"][1].update(parts=[[1, "Movement One", ""]])
        if extra_book:
            d["books"].append(extra_book)
        d["pdf"]["imprint"] = "Reading copy · {version} · {built}"
        d["pdf"]["manifests"]["b"] = "tools/pdf/assets-b.py"
        if pdf_extra:
            d["pdf"].update(pdf_extra)
        with open(cfgp, "w", encoding="utf-8") as fh:
            json.dump(d, fh, indent=2)
        img = os.path.join(self.dir, "img")
        os.makedirs(img)
        self.cover = png(os.path.join(img, "cover.png"), 60, 90)
        self.plate = png(os.path.join(img, "plate.png"), 80, 50)
        self.face = png(os.path.join(img, "face.png"), 40, 60)
        os.makedirs(os.path.join(self.root, "tools", "pdf"))
        self.manifest = os.path.join(self.root, "tools", "pdf", "assets-b.py")
        with open(self.manifest, "w", encoding="utf-8") as fh:
            fh.write(f"PLATES={{0:[({self.face!r},'The narrator.')],1:[({self.plate!r},'The far shore.'),('/nowhere/missing.png','Lost.')]}}\n"
                     f"GALLERY=[('The People','people',[({self.face!r},'Bo','Waiting.')])]\nGALLERY_TITLE='The Faces'\nCOVER={self.cover!r}\n")

    def cfg(self):
        return config.load(self.root)

    def close(self):
        shutil.rmtree(self.dir)


class TextTests(unittest.TestCase):
    def test_number_words(self):
        self.assertEqual([build.number_word(n) for n in (1, 2, 10, 19, 20, 21, 30, 99)],
                         ["One", "Two", "Ten", "Nineteen", "Twenty", "Twenty-One", "Thirty", "Ninety-Nine"])

    def test_body_md_scene_headers_and_markers(self):
        t = "# Title\n\n## Morning\n\nThe porch.\n\n---\n\n### Later\n\n*End scene.*\n\nEnd scene\n\nThe dock."
        kept = build.body_md(t)
        self.assertIn('<p class="scene">Morning</p>', kept)
        self.assertIn('<p class="sub">Later</p>', kept)
        self.assertNotIn("End scene", kept)
        self.assertNotIn("# Title", kept)
        self.assertEqual(kept.count(build.ORN), 1)
        dropped = build.body_md(t, drop_scene_headers=True)
        self.assertNotIn('class="scene"', dropped)
        self.assertEqual(dropped.count(build.ORN), 2)   # the header and the rule
        self.assertIn('<p class="sub">Later</p>', dropped)  # sub lines stay

    def test_finish_wraps_the_first_prose_paragraph_and_dedupes_ornaments(self):
        md = f'{build.ORN}\n\n<p class="scene">Morning</p>\n\n**Day one.**\n\nThe porch.\n\n{build.ORN}\n\n{build.ORN}\n\nThe dock.'
        out = build.finish(md)
        paras = out.split("\n\n")
        self.assertEqual(paras[0], '<p class="scene">Morning</p>')  # the leading ornament is dropped
        self.assertEqual(paras[1], "**Day one.**")                   # a dateline is not the first paragraph
        self.assertEqual(paras[2:5], ['<div class="first">', "The porch.", "</div>"])
        self.assertEqual(out.count(build.ORN), 1)

    def test_chapter_title_from_h1_or_filename(self):
        self.assertEqual(build.chapter_title("# Chapter One — *The Porch*\n\nx", "01-x.md"), "Chapter One — The Porch")
        self.assertEqual(build.chapter_title("no heading", "/a/07-the-lake-road.md"), "The Lake Road")

    def test_fill_notice_and_imprint(self):
        self.assertEqual(build.fill("{version} · {built}", version="Draft 2.0", built="May 2027"), "Draft 2.0 · May 2027")
        cfg = config.load(FIXTURE)
        self.assertEqual(build.notice_html(cfg, cfg.book("b")),
                         "<p>This is a working draft of <i>The Second Fixture</i>, book b of <i>Fixture Story</i>.</p>")


class AssembleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = TempProject(extra_book={
            "id": "e", "short": "booke", "label": "Book E", "title": "The Episodes", "narrator": "ann",
            "folders": ["manuscript/book-e"], "drop_scene_headers": True,
            "parts": [["manuscript/book-e", "Part One", "Days"]],
            "episodes": {"unit": "Episode", "day_pattern": r"dec-(\d\d)", "date": "2002-12-{day}", "join_previous": ["22"],
                         "titles": {"2": "The last two days"}}})
        d = os.path.join(cls.p.root, "manuscript", "book-e")
        os.makedirs(d)
        for name, text in (("01-dec-01-a.md", "# Scene 1\n\n## Scene 1\n\nFirst morning.\n"),
                           ("02-dec-01-b.md", "# Scene 2\n\n## Scene 2\n\nFirst night.\n\n*End scene.*\n"),
                           ("03-dec-21-c.md", "# Scene 3\n\nThe last day.\n"),
                           ("04-dec-22-d.md", "# Coda\n\n## Coda\n\nAnd the morning after.\n"),
                           ("README.md", "not a chapter\n")):
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(text)

    @classmethod
    def tearDownClass(cls):
        cls.p.close()

    def assemble(self, key, manifest=None):
        cfg = self.p.cfg()
        images = build.Images(os.path.join(self.p.dir, "work"), "plates")
        plates = build.Plates(images, 200, 50)
        man = build.load_manifest(manifest) if manifest else {"plates": {}}
        chapters, toc = build.assemble(cfg, cfg.book(key), plates, man["plates"])
        return chapters, toc, images, plates

    def test_folder_part_and_chapters(self):
        chapters, toc, _, _ = self.assemble("a")
        self.assertEqual(toc, [("part", "Part One", "The Water"), ("ch", "One", "Chapter One — The Porch"), ("ch", "Two", "Chapter Two — The Lake Road")])
        self.assertEqual(len(chapters), 3)
        self.assertEqual(chapters[0], '<section class="part"><p class="partnum">Part One</p><h1>The Water</h1></section>\n')
        self.assertIn('<p class="chnum">One</p><h2>Chapter One — The Porch</h2>', chapters[1])
        self.assertIn(build.ORN, chapters[1])            # book a drops scene headers: "## Morning" became an ornament
        self.assertNotIn('class="scene"', chapters[1])
        self.assertNotIn("CANON?", chapters[1])          # comments stripped
        self.assertIn('<div class="first">\n\nThe porch faced', chapters[1])

    def test_chapter_number_part_and_plates(self):
        chapters, toc, images, plates = self.assemble("b", self.p.manifest)
        self.assertEqual(toc, [("part", "Movement One", ""), ("ch", "One", "One")])
        self.assertEqual(chapters[0], '<section class="part"><p class="partnum">Movement One</p></section>\n')  # no h1 for an empty title
        self.assertIn('<span class="platenum">Plate 1</span>The far shore.', chapters[1])
        self.assertEqual(plates.n, 1)
        self.assertEqual(images.missing, ["/nowhere/missing.png"])
        self.assertTrue(os.path.isdir(images.cache))
        self.assertIn('<p class="chnum">One</p><h2>One</h2>', chapters[2])

    def test_episodes_group_files_by_day(self):
        chapters, toc, _, _ = self.assemble("e")
        self.assertEqual(toc, [("part", "Part One", "Days"), ("ch", "Episode One", "Sunday, December 1, 2002"), ("ch", "Episode Two", "The last two days")])
        self.assertEqual(len(chapters), 3)
        ep1, ep2 = chapters[1], chapters[2]
        self.assertIn('<p class="chnum">Episode One</p><h2 class="date">Sunday, December 1, 2002</h2>', ep1)
        self.assertIn("First morning.", ep1)
        self.assertIn("First night.", ep1)                # two files, one episode
        self.assertEqual(ep1.count(build.ORN), 1)         # the second scene header, between the files; the first is dropped as leading
        self.assertNotIn("End scene", ep1)
        self.assertIn("The last day.", ep2)
        self.assertIn("And the morning after.", ep2)      # dec-22 joins the episode before it
        self.assertNotIn("not a chapter", ep1 + ep2)      # README skipped by chapter_pattern

    def test_frontispiece_and_gallery(self):
        images = build.Images(os.path.join(self.p.dir, "work"), "plates")
        plates = build.Plates(images, 200, 50)
        man = build.load_manifest(self.p.manifest)
        front = plates.html(man["plates"][0], front=True)
        self.assertIn('<span class="platenum">Frontispiece</span>The narrator.', front)
        self.assertIn("rotate(-0.5deg)", front)
        self.assertEqual(plates.n, 0)                     # the frontispiece is not numbered
        g = build.gallery_html(man["gallery"], man["gallery_title"], images, 100, 50)
        self.assertIn('<p class="partnum">The Faces</p>', g)
        self.assertIn('<section class="gallery people"><p class="chnum">The People</p>', g)
        self.assertIn('<span class="gname">Bo</span>Waiting.', g)
        self.assertEqual(build.gallery_html([], "x", images, 100, 50), "")

    def test_manifest_refusals(self):
        with self.assertRaises(build.BuildError):
            build.load_manifest(os.path.join(self.p.dir, "none.py"))
        bad = os.path.join(self.p.dir, "bad.py")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write("PLATES=[]\n")
        with self.assertRaises(build.BuildError):
            build.load_manifest(bad)


class VersionTests(unittest.TestCase):
    def test_version_from_tags(self):
        d = tempfile.mkdtemp(prefix="tags-")
        try:
            shutil.copytree(FIXTURE, d, dirs_exist_ok=True)
            g = lambda *a: subprocess.run(["git", *a], cwd=d, capture_output=True, text=True, check=True)
            g("init", "-q")
            g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "one")
            cfg = config.load(d)
            self.assertEqual(build.version_string(cfg, cfg.book("a")), "untagged")
            g("tag", "booka-draft-2.3")
            self.assertEqual(build.version_string(cfg, cfg.book("a")), "Draft 2.3")
            self.assertEqual(build.version_string(cfg, cfg.book("b")), "untagged")   # another book's tag does not count
            g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "two")
            self.assertEqual(build.version_string(cfg, cfg.book("a")), "Draft 2.4 working (1 commits past 2.3)")
        finally:
            shutil.rmtree(d)


class ConfigKeysTests(unittest.TestCase):
    def base(self):
        with open(os.path.join(FIXTURE, ".rasa", "local", "writer.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def refuses(self, edit, text):
        d = self.base()
        edit(d)
        with self.assertRaises(config.ConfigError) as e:
            config.validate(d)
        self.assertIn(text, str(e.exception))

    def test_new_keys_load_and_round_trip(self):
        d = self.base()
        d["books"][0].update(subtitle="s", parts=[["manuscript/book-a", "Part One", ""]], notice="<p>n</p>",
                             episodes={"day_pattern": r"dec-(\d\d)", "date": "2002-12-{day}"})
        d["pdf"].update(imprint="x {version}", work_dir="build", chrome="/bin/false")
        cfg = config.validate(d)
        b = cfg.book("a")
        self.assertEqual((b.subtitle, b.parts, b.notice), ("s", [["manuscript/book-a", "Part One", ""]], "<p>n</p>"))
        self.assertEqual(b.episodes["date"], "2002-12-{day}")
        self.assertEqual((cfg.imprint, cfg.work_dir, cfg.chrome), ("x {version}", "build", "/bin/false"))
        self.assertEqual(cfg.to_dict()["books"][0]["parts"], [["manuscript/book-a", "Part One", ""]])
        self.assertEqual(cfg.to_dict()["pdf"]["imprint"], "x {version}")
        plain = config.validate(self.base())
        self.assertEqual((plain.imprint, plain.work_dir, plain.chrome), ("{version} · {built}", os.path.join(".rasa", "local", "build"), None))
        self.assertIsNone(plain.book("a").subtitle)
        self.assertEqual(plain.book("a").parts, [])

    def test_bad_parts_and_episodes_are_refused(self):
        self.refuses(lambda d: d["books"][0].update(parts=[["Part One", "x"]]), 'parts[0]" must be [key, label, title]')
        self.refuses(lambda d: d["books"][0].update(parts=[["manuscript/elsewhere", "Part One", ""]]), "names a folder not in")
        self.refuses(lambda d: d["books"][0].update(parts=[[0, "Part One", ""]]), "chapter number from 1")
        self.refuses(lambda d: d["books"][0].update(episodes={"day_pattern": "x"}), 'missing key "books[0].episodes.date"')
        self.refuses(lambda d: d["books"][0].update(episodes={"day_pattern": "dec-\\d\\d", "date": "2002-12-{day}"}), "exactly one group")
        self.refuses(lambda d: d["books"][0].update(episodes={"day_pattern": "(\\d\\d)", "date": "2002-12-01"}), "must contain {day}")
        self.refuses(lambda d: d["books"][0].update(episodes={"day_pattern": "(\\d\\d)", "date": "2002-12-{day}", "days": []}), 'unknown key "books[0].episodes.days"')
        self.refuses(lambda d: d["pdf"].update(imprnt="x"), 'unknown key "pdf.imprnt"')


class CommandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = TempProject()

    @classmethod
    def tearDownClass(cls):
        cls.p.close()

    def test_refusals_exit_3(self):
        r = run("nobody", "x.pdf", root=self.p.root)
        self.assertEqual(r.returncode, 3)
        self.assertIn('no book "nobody"', r.stderr)
        r = run("a", "x.pdf", "--html-only", root=self.p.root)   # book a's manifest (tools/pdf/assets-a.py) does not exist
        self.assertEqual(r.returncode, 3)
        self.assertIn("manifest", r.stderr)
        r = run("b", "x.pdf", root=FIXTURE)
        self.assertEqual(r.returncode, 3)                          # the fixture itself: no manifest for b
        r = run("b", "x.pdf", "--chrome", "/nowhere/browser", root=self.p.root)
        self.assertEqual(r.returncode, 3)
        self.assertIn("no headless browser", r.stderr)

    @unittest.skipUnless(PANDOC, "pandoc is not installed")
    def test_html_only_builds_the_front_matter_and_the_text(self):
        work = os.path.join(self.p.dir, "work")
        r = run("b", "unused.pdf", "--html-only", "--work", work, "--version-string", "Draft 9.9", "--json", root=self.p.root)
        self.assertEqual(r.returncode, 1, r.stderr)                # a plate image named by the manifest is missing
        self.assertIn("MISSING PLATE /nowhere/missing.png", r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["imprint"].split(" · ")[:2], ["Reading copy", "Draft 9.9"])
        self.assertEqual(d["missing"], ["/nowhere/missing.png"])
        self.assertEqual(d["plates"], 1)
        self.assertTrue(d["css"].endswith("book.default.css"))   # the fixture's pdf.css path does not exist: the default
        self.assertTrue(os.path.isfile(d["html"]))
        with open(d["markdown"], encoding="utf-8") as fh:
            md = fh.read()
        self.assertIn('<p class="series">Fixture Story</p>', md)
        self.assertIn('<p class="booknum">Book B</p><h1>The Second Fixture</h1>', md)
        self.assertIn('<p class="sub"></p>', md)                 # no subtitle for b
        self.assertIn("<i>The Second Fixture</i>, book b of <i>Fixture Story</i>", md)
        self.assertIn('<p class="tpart">Movement One</p><p class="tch"><span>One</span> One</p>', md)
        self.assertIn('<p class="partnum">The Faces</p>', md)
        self.assertIn("Bo saw the lamp come on", md)
        self.assertTrue(os.path.isfile(os.path.join(work, "covers", "bookb-used.jpg")))
        with open(d["html"], encoding="utf-8") as fh:
            h = fh.read()
        self.assertIn("The Second Fixture", h)
        self.assertIn("data:image/jpeg", h)                       # resources embedded

    @unittest.skipUnless(PANDOC and CHROME, "Google Chrome or pdfinfo is not installed")
    def test_pdf_build_with_pages_and_cap(self):
        work = os.path.join(self.p.dir, "work2")
        out = os.path.join(self.p.dir, "b.pdf")
        good = os.path.join(self.p.dir, "good.py")
        with open(good, "w", encoding="utf-8") as fh:
            fh.write(f"PLATES={{1:[({self.p.plate!r},'The far shore.')]}}\nCOVER={self.p.cover!r}\n")
        r = run("b", out, "--work", work, "--manifest", good, "--version-string", "Draft 1.0", root=self.p.root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"^b\.pdf \d+ pages \d+ KB\n$")
        info = subprocess.run(["pdfinfo", out], capture_output=True, text=True).stdout
        self.assertIn("Pages:", info)
        pages = int(info.split("Pages:")[1].split()[0])
        self.assertGreaterEqual(pages, 6)                         # cover, half, title, notice, toc, part, plate, chapter
        if shutil.which("pdftotext"):
            txt = subprocess.run(["pdftotext", out, "-"], capture_output=True, text=True).stdout
            self.assertIn("Reading copy", txt)
            self.assertIn("Draft 1.0", txt)
            self.assertIn("saw the lamp come on", txt)   # the drop cap separates the B in pdftotext
        # the cap: a project whose cap is tiny reports over_cap and exits 1
        p2 = TempProject(pdf_extra={"size_cap_mb": 0.001})
        try:
            r = run("b", os.path.join(p2.dir, "b.pdf"), "--work", os.path.join(p2.dir, "w"), "--manifest", good, "--json", root=p2.root)
            self.assertEqual(r.returncode, 1)
            self.assertTrue(json.loads(r.stdout)["over_cap"])
        finally:
            p2.close()

    @unittest.skipUnless(REPORTLAB, "reportlab is not installed")
    def test_text_only(self):
        out = os.path.join(self.p.dir, "text.pdf")
        r = run("a", out, "--text-only", "--author", "Ann", root=self.p.root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"^text\.pdf \d+ KB\n$")
        self.assertTrue(os.path.getsize(out) > 1000)
        if shutil.which("pdftotext"):
            txt = subprocess.run(["pdftotext", out, "-"], capture_output=True, text=True).stdout
            self.assertIn("One. Chapter One", txt)
            self.assertIn("Two. Chapter Two", txt)
            self.assertNotIn("CANON?", txt)


if __name__ == "__main__":
    unittest.main()
