#!/usr/bin/env python3
"""storykit engine — the writer config loader.

Finds and validates the project-owned writer config, `.rasa/local/writer.json`: the one place a story's values live.
The series name, the manuscript root, the chapter filename pattern, the books (id, short name, label, title,
narrator, folders), the tag pattern, and the paths the checks read (styles, versioning, frozen sets, the period
file, the style guide, the rulings record, the PDF css and manifests, and what the PDF build prints: each book's subtitle, parts,
notice and episode grouping, the imprint line). Every engine module takes its story facts from here, never from code. Python because the file is JSON and the loader walks the tree (script-rules.md "Shape").

From a skill or a function:
    from engine import config
    cfg = config.load()               # from the cwd, walking up to the folder that holds .rasa/local/writer.json
    cfg = config.load(root="/path")   # an explicit project root; WRITER_ROOT in the environment does the same
    cfg.book("book2").folders         # a book by id, short name or alias -> ['manuscript/book-2-entropy']
    cfg.parse_tag("book2-draft-3.0")  # -> (Book, 3, 0), or None

Command line:  python3 engine/config.py [--root DIR] [--json]
    Prints the validated config as JSON, or a one-line summary. Exit 0 ok, 2 usage, 3 refused.

Refusals name the key: `writer config <path>: missing key "frozen_dir"`. A wrong type, an unknown key, a TODO left
from the seed, a duplicate book id or short name, a tag pattern without its three fields and a chapter pattern that
is not a regular expression refuse too. Paths are not checked for existence here: the module that reads a path says
so when it is missing.
"""
import argparse
import json
import os
import re
import sys

CONFIG_REL = os.path.join(".rasa", "local", "writer.json")
ENV_ROOT = "WRITER_ROOT"
TAG_FIELDS = ("{short}", "{major}", "{minor}")

# key -> type. Every key is required; the seed template ships all of them.
TOP = {
    "series": str,
    "manuscript_root": str,
    "chapter_pattern": str,
    "books": list,
    "tag_pattern": str,
    "styles_dir": str,
    "versioning": str,
    "restore_owner": str,
    "frozen_dir": str,
    "period_file": str,
    "style_guide": str,
    "pdf": dict,
}
# Optional top-level keys: present in the seed, allowed to be absent.
TOP_OPTIONAL = {
    "rulings": str,  # the project's rulings record (a path, relative to the root or absolute); audit-book and apply-findings read it
}
BOOK_REQUIRED = {"id": str, "short": str, "label": str, "title": str, "narrator": str, "folders": list}
BOOK_OPTIONAL = {
    "part_prefix": str,
    "drop_scene_headers": bool,  # the build turns every `## ` header into a section ornament (a journal has days, not scenes)
    "aliases": list,
    "subtitle": str,  # the title page's line under the title
    "parts": list,  # [[key, label, title], ...]: key = a folder of the book (each folder a part) or a chapter number; title may be ""
    "notice": str,  # the notice page's HTML; {title}, {series}, {label} and {label_lower} are filled in
    "episodes": dict,  # chapters grouped from several files by a filename pattern (see EPISODES)
}
# books[].episodes: the chapter unit is an episode made of every consecutive file whose name carries the same match.
EPISODES = {
    "day_pattern": str,  # regex with one group, matched against the filename; its match is the day
    "date": str,  # an ISO date with {day} for the match, e.g. "2002-12-{day}"; the episode's title is that date
    "date_format": str,  # strftime format for the title (default "%A, %B %-d, %Y")
    "join_previous": list,  # matches whose files join the episode before them (strings)
    "titles": dict,  # episode number (string) -> a title that replaces the date
    "unit": str,  # the word before the number ("Episode" -> "Episode One"); default none
}
EPISODES_REQUIRED = {"day_pattern": str, "date": str}
PDF = {"css": str, "manifests": dict, "size_cap_mb": (int, float)}
PDF_OPTIONAL = {
    "imprint": str,  # the title page's bottom line; {version} and {built} are filled in (default "{version} · {built}")
    "work_dir": str,  # where the build keeps its intermediates (markdown, html, thumbnails, the cover jpeg); default .rasa/local/build
    "chrome": str,  # the headless browser that prints the PDF; default the macOS Google Chrome
}


class ConfigError(Exception):
    """The config is missing, or a named key is missing, wrong or unfilled."""


def _tname(t):
    if isinstance(t, tuple):
        return " or ".join(x.__name__ for x in t)
    return {str: "string", list: "list", dict: "object", bool: "boolean"}.get(t, t.__name__)


def _is(v, t):
    if t is bool:
        return isinstance(v, bool)
    if t in (int, float) or (isinstance(t, tuple)):
        return isinstance(v, t) and not isinstance(v, bool)
    return isinstance(v, t)


def _check_keys(obj, required, optional, where, path):
    for k, t in required.items():
        if k not in obj:
            raise ConfigError(f'writer config {path}: missing key "{where}{k}"')
    for k, v in obj.items():
        t = required.get(k, optional.get(k))
        if t is None:
            raise ConfigError(f'writer config {path}: unknown key "{where}{k}"')
        if not _is(v, t):
            raise ConfigError(f'writer config {path}: key "{where}{k}" must be a {_tname(t)}, got {_tname(type(v))}')


def _find_todo(v, where=""):
    """The dotted path of the first string still reading TODO, else None."""
    if isinstance(v, str):
        return where if v.strip().upper().startswith("TODO") else None
    if isinstance(v, dict):
        for k, x in v.items():
            r = _find_todo(x, f"{where}.{k}" if where else k)
            if r:
                return r
    if isinstance(v, list):
        for i, x in enumerate(v):
            r = _find_todo(x, f"{where}[{i}]")
            if r:
                return r
    return None


class Book:
    __slots__ = ("id", "short", "label", "title", "narrator", "folders", "part_prefix", "drop_scene_headers", "aliases",
                 "subtitle", "parts", "notice", "episodes")

    def __init__(self, d):
        self.id = d["id"]
        self.short = d["short"]
        self.label = d["label"]
        self.title = d["title"]
        self.narrator = d["narrator"]
        self.folders = list(d["folders"])
        self.part_prefix = d.get("part_prefix")
        self.drop_scene_headers = bool(d.get("drop_scene_headers", False))
        self.aliases = list(d.get("aliases", []))
        self.subtitle = d.get("subtitle")
        self.parts = [list(p) for p in d.get("parts", [])]
        self.notice = d.get("notice")
        self.episodes = dict(d["episodes"]) if d.get("episodes") else None

    def names(self):
        return [self.id, self.short, *self.aliases]

    def to_dict(self):
        d = {k: getattr(self, k) for k in ("id", "short", "label", "title", "narrator", "folders")}
        if self.part_prefix is not None:
            d["part_prefix"] = self.part_prefix
        if self.drop_scene_headers:
            d["drop_scene_headers"] = True
        if self.aliases:
            d["aliases"] = self.aliases
        if self.subtitle is not None:
            d["subtitle"] = self.subtitle
        if self.parts:
            d["parts"] = self.parts
        if self.notice is not None:
            d["notice"] = self.notice
        if self.episodes is not None:
            d["episodes"] = self.episodes
        return d

    def __repr__(self):
        return f"Book({self.id!r}, {self.short!r}, {self.title!r})"


class Config:
    def __init__(self, data, root, path):
        self.root = root
        self.path = path
        self.series = data["series"]
        self.manuscript_root = data["manuscript_root"]
        self.chapter_pattern = data["chapter_pattern"]
        self.chapter_re = re.compile(self.chapter_pattern)
        self.books = [Book(b) for b in data["books"]]
        self.tag_pattern = data["tag_pattern"]
        self.styles_dir = data["styles_dir"]
        self.versioning = data["versioning"]
        self.restore_owner = data["restore_owner"]
        self.frozen_dir = data["frozen_dir"]
        self.period_file = data["period_file"]
        self.style_guide = data["style_guide"]
        self.rulings = data.get("rulings")
        self.pdf = data["pdf"]
        self.css = self.pdf["css"]
        self.manifests = dict(self.pdf["manifests"])
        self.size_cap_mb = self.pdf["size_cap_mb"]
        self.imprint = self.pdf.get("imprint", "{version} · {built}")
        self.work_dir = self.pdf.get("work_dir", os.path.join(".rasa", "local", "build"))
        self.chrome = self.pdf.get("chrome")
        self._by_name = {n: b for b in self.books for n in b.names()}
        esc = re.escape(self.tag_pattern)
        for f, g in (("{short}", r"(?P<short>[a-z0-9]+)"), ("{major}", r"(?P<major>\d+)"), ("{minor}", r"(?P<minor>\d+)")):
            esc = esc.replace(re.escape(f), g)
        self._tag_re = re.compile("^" + esc + "$")

    # -- books --------------------------------------------------------------
    def book(self, key):
        """A Book by id, short name or alias; ConfigError naming the key when there is none."""
        b = self._by_name.get(str(key))
        if b is None:
            raise ConfigError(f'writer config {self.path}: no book "{key}" (books: {", ".join(x.id for x in self.books)})')
        return b

    def folders(self, key=None):
        """A book's chapter folders, or every book's in reading order."""
        if key is None:
            return [f for b in self.books for f in b.folders]
        return list(self.book(key).folders)

    def book_for_folder(self, folder):
        """The Book whose folders include this repo-relative folder, else None."""
        folder = folder.replace(os.sep, "/").rstrip("/")
        for b in self.books:
            if folder in [f.rstrip("/") for f in b.folders]:
                return b
        return None

    # -- tags ---------------------------------------------------------------
    def tag(self, key, major, minor):
        return self.tag_pattern.format(short=self.book(key).short, major=major, minor=minor)

    def parse_tag(self, tag):
        """(Book, major, minor) for a tag that fits tag_pattern and names a book, else None."""
        m = self._tag_re.match(tag)
        if not m or m.group("short") not in self._by_name:
            return None
        return self._by_name[m.group("short")], int(m.group("major")), int(m.group("minor"))

    # -- paths --------------------------------------------------------------
    def abspath(self, rel):
        """A config path made absolute under the project root (no existence check)."""
        return os.path.normpath(os.path.join(self.root, rel))

    def manifest(self, key):
        """The PDF manifest path for a book, or None when the book has none."""
        return self.manifests.get(self.book(key).id)

    def to_dict(self):
        return {
            "series": self.series,
            "manuscript_root": self.manuscript_root,
            "chapter_pattern": self.chapter_pattern,
            "books": [b.to_dict() for b in self.books],
            "tag_pattern": self.tag_pattern,
            "styles_dir": self.styles_dir,
            "versioning": self.versioning,
            "restore_owner": self.restore_owner,
            "frozen_dir": self.frozen_dir,
            "period_file": self.period_file,
            "style_guide": self.style_guide,
            **({"rulings": self.rulings} if self.rulings is not None else {}),
            "pdf": {"css": self.css, "manifests": self.manifests, "size_cap_mb": self.size_cap_mb,
                    **{k: self.pdf[k] for k in PDF_OPTIONAL if k in self.pdf}},
        }


def validate(data, root="", path=CONFIG_REL):
    """A Config from parsed JSON; ConfigError naming the first missing, unknown, mistyped or TODO key."""
    if not isinstance(data, dict):
        raise ConfigError(f"writer config {path}: the top level must be an object")
    _check_keys(data, TOP, TOP_OPTIONAL, "", path)
    todo = _find_todo(data)
    if todo:
        raise ConfigError(f'writer config {path}: key "{todo}" is still TODO — fill it')
    try:
        re.compile(data["chapter_pattern"])
    except re.error as e:
        raise ConfigError(f'writer config {path}: key "chapter_pattern" is not a regular expression ({e})')
    for f in TAG_FIELDS:
        if f not in data["tag_pattern"]:
            raise ConfigError(f'writer config {path}: key "tag_pattern" must contain {f}')
    if not data["books"]:
        raise ConfigError(f'writer config {path}: key "books" is empty')
    seen = {}
    for i, b in enumerate(data["books"]):
        where = f"books[{i}]."
        if not isinstance(b, dict):
            raise ConfigError(f"writer config {path}: books[{i}] must be an object")
        _check_keys(b, BOOK_REQUIRED, BOOK_OPTIONAL, where, path)
        for k in ("folders", "aliases"):
            if k in b and not all(isinstance(x, str) for x in b[k]):
                raise ConfigError(f'writer config {path}: key "{where}{k}" must be a list of strings')
        if not b["folders"]:
            raise ConfigError(f'writer config {path}: key "{where}folders" is empty')
        for j, part in enumerate(b.get("parts", [])):
            pw = f"{where}parts[{j}]"
            if not (isinstance(part, list) and len(part) == 3 and isinstance(part[1], str) and isinstance(part[2], str)):
                raise ConfigError(f'writer config {path}: key "{pw}" must be [key, label, title]')
            if isinstance(part[0], str):
                if part[0] not in b["folders"]:
                    raise ConfigError(f'writer config {path}: key "{pw}" names a folder not in "{where}folders": {part[0]}')
            elif not (isinstance(part[0], int) and not isinstance(part[0], bool) and part[0] >= 1):
                raise ConfigError(f'writer config {path}: key "{pw}" key must be a folder of the book or a chapter number from 1')
        if "episodes" in b:
            _check_keys(b["episodes"], EPISODES_REQUIRED, {k: v for k, v in EPISODES.items() if k not in EPISODES_REQUIRED},
                        where + "episodes.", path)
            try:
                if re.compile(b["episodes"]["day_pattern"]).groups != 1:
                    raise ConfigError(f'writer config {path}: key "{where}episodes.day_pattern" needs exactly one group')
            except re.error as e:
                raise ConfigError(f'writer config {path}: key "{where}episodes.day_pattern" is not a regular expression ({e})')
            if "{day}" not in b["episodes"]["date"]:
                raise ConfigError(f'writer config {path}: key "{where}episodes.date" must contain {{day}}')
        for n in dict.fromkeys([b["id"], b["short"], *b.get("aliases", [])]):  # id == short is one name
            if n in seen:
                raise ConfigError(f'writer config {path}: book name "{n}" is used by books[{seen[n]}] and books[{i}]')
            seen[n] = i
    _check_keys(data["pdf"], PDF, PDF_OPTIONAL, "pdf.", path)
    ids = {b["id"] for b in data["books"]}
    for k, v in data["pdf"]["manifests"].items():
        if k not in ids:
            raise ConfigError(f'writer config {path}: key "pdf.manifests.{k}" is not a book id')
        if not isinstance(v, str):
            raise ConfigError(f'writer config {path}: key "pdf.manifests.{k}" must be a string')
    return Config(data, root, path)


def find_root(start=None):
    """The folder holding .rasa/local/writer.json: WRITER_ROOT if set, else the first found walking up from start
    (the cwd). ConfigError that names the expected path when a project root (.rasa/ or .git/) has no config, or
    when nothing above start is a project."""
    env = os.environ.get(ENV_ROOT)
    if env:
        if os.path.isfile(os.path.join(env, CONFIG_REL)):
            return os.path.abspath(env)
        raise ConfigError(f"{ENV_ROOT}={env} has no {CONFIG_REL}")
    d = os.path.abspath(start or os.getcwd())
    project = None
    while True:
        if os.path.isfile(os.path.join(d, CONFIG_REL)):
            return d
        if project is None and (os.path.isdir(os.path.join(d, ".rasa")) or os.path.isdir(os.path.join(d, ".git"))):
            project = d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    if project:
        raise ConfigError(f"project root {project} has no {CONFIG_REL} — copy the writer seed "
                          f"(seed/writer.config.json.template) there and fill its TODO values")
    raise ConfigError(f"no project (.rasa/ or .git/) found in {start or os.getcwd()} or any folder above it")


def load(root=None, start=None):
    """The validated Config for a project: root given, or found from start/cwd (see find_root)."""
    root = os.path.abspath(root) if root else find_root(start)
    path = os.path.join(root, CONFIG_REL)
    if not os.path.isfile(path):
        raise ConfigError(f"project root {root} has no {CONFIG_REL}")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except ValueError as e:
        raise ConfigError(f"writer config {path}: invalid JSON ({e})")
    return validate(data, root, path)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Find and validate the project's writer config (.rasa/local/writer.json).")
    ap.add_argument("--root", help="the project root (default: walk up from the cwd, or WRITER_ROOT)")
    ap.add_argument("--json", action="store_true", help="print the validated config as JSON")
    a = ap.parse_args(argv)
    try:
        cfg = load(a.root)
    except ConfigError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 3
    if a.json:
        print(json.dumps(cfg.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(f"OK {cfg.path}: {cfg.series}, {len(cfg.books)} book(s): {', '.join(b.id for b in cfg.books)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
