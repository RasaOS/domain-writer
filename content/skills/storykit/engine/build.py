#!/usr/bin/env python3
"""storykit engine — the designed reader PDF of one book.

    python3 -m engine.build <book> <out.pdf> [--root DIR] [--work DIR] [--manifest FILE] [--cover IMAGE] [--css FILE]
                                              [--version-string TEXT] [--plate-px N] [--plate-q N] [--gallery-px N]
                                              [--cover-q N] [--plates-dir NAME] [--chrome PATH] [--html-only]
                                              [--text-only] [--json]

A 6x9 in reading copy: cover, half title, frontispiece, title page (label, title, subtitle, imprint), notice, contents,
part pages, chapters (number word and title, or the episode's date) with drop caps and section ornaments, plates
before the chapters they belong to, a back-matter gallery. Everything about the book comes from the writer config
(`.rasa/local/writer.json`, see engine/config.py): `books[]` id, short, label, title, subtitle, narrator, folders,
parts, notice, drop_scene_headers, episodes; `pdf.css`, `pdf.imprint`, `pdf.size_cap_mb`, `pdf.work_dir`,
`pdf.chrome`; and the plates, the gallery and the cover from the manifest `pdf.manifests[<book id>]`.

The manifest is a Python file run in its own namespace (the project's `tools/pdf/assets-*.py` today); the names read:
    PLATES        {chapter number: [(image path, caption), ...]}   key 0 = the frontispiece
    GALLERY       [(heading, "people" | "places", [(image path, name, caption), ...]), ...]   optional
    GALLERY_TITLE the gallery's part-page title (default "The People and the Places")       optional
    COVER         the cover image (png or jpeg); --cover overrides; default <work>/covers/<short>.png  optional
A relative plate image is <work>/<plates-dir>/<image>.jpg; an absolute one is thumbnailed into <work>/plates-cache.

The version string is read from the tag: `git describe --tags --match <tag_pattern with the short>`; "Draft 3.0" at a
tag, "Draft 3.1 working (15 commits past 3.0)" after one, "untagged" with none. `--version-string` replaces it.
The imprint is `pdf.imprint` with {version} and {built} (month and year) filled in.

Pipeline: markdown + HTML -> pandoc (markdown+smart, standalone, embedded resources) -> headless Chrome
--print-to-pdf -> pdfinfo for the page count. `--html-only` stops after pandoc. `--text-only` writes instead the
minimum-size text-only PDF (reportlab, unembedded Times, no front matter): chapters and prose only.

Exit 0 built; 1 the PDF is over `pdf.size_cap_mb` or an image named by the manifest is missing; 2 usage;
3 refused (no project, unknown book, no manifest, a tool not installed). `--json` prints the result as one object.
No story fact lives in this file (script-rules.md).
"""
import argparse
import datetime
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys

from . import config as _config

ORN = '<p class="orn">⁂</p>'
DEFAULT_CSS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "book.default.css")
DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DEFAULT_GALLERY_TITLE = "The People and the Places"
TILTS = (-0.7, 0.6, -0.4, 0.8, -0.9, 0.5)
ONES = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve",
        "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
TENS = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]


class BuildError(Exception):
    """A refusal: the build cannot start (exit 3)."""


def number_word(n):
    """1 -> One, 21 -> Twenty-One, up to 99."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    return str(n)


# -- text -----------------------------------------------------------------------------------------------------------
def clean(t):
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    return re.sub(r"\n{3,}", "\n\n", t)


def body_md(t, drop_scene_headers=False, drop_h1=True):
    """Chapter markdown -> the body: h1 dropped, `---` an ornament, `## ` a scene line (or an ornament when the book
    drops scene headers), `### ` a sub line, the drafters' "End scene" marker dropped."""
    out = []
    for line in t.split("\n"):
        s = line.strip()
        if s.startswith("# "):
            if not drop_h1:
                out.append(line)
            continue
        if s == "---":
            out.append(ORN)
            continue
        if drop_scene_headers and s.startswith("## "):
            out.append(ORN)
            continue
        if re.match(r"^\*End scene\.?\*$", s, re.I) or re.match(r"^End scene\.?$", s, re.I):
            continue
        if s.startswith("## "):
            out.append(f'<p class="scene">{html.escape(s[3:].replace("*", ""))}</p>')
            continue
        if s.startswith("### "):
            out.append(f'<p class="sub">{html.escape(s[4:].replace("*", ""))}</p>')
            continue
        out.append(line)
    return "\n".join(out)


def finish(md):
    """Dedupe ornaments, drop a leading one, wrap the first prose paragraph for the drop cap."""
    out = []
    seen = False
    for para in md.split("\n\n"):
        q = para.strip()
        if not q:
            continue
        if q == ORN and out and out[-1] == ORN:
            continue
        if not seen:
            if q == ORN:
                continue
            if not q.startswith('<p class="scene">') and not q.startswith('<p class="sub">') and not (q.startswith("**") and q.endswith("**")):
                seen = True
                q = '<div class="first">\n\n' + q + "\n\n</div>"
        out.append(q)
    return "\n\n".join(out)


def chapter_html(head_html, md):
    return f'<section class="chapter">\n{head_html}\n<div class="text">\n\n{md}\n\n</div>\n</section>\n'


def part_html(label, title):
    return f'<section class="part"><p class="partnum">{html.escape(label)}</p>' + (f"<h1>{html.escape(title)}</h1>" if title else "") + "</section>\n"


def chapter_title(text, path):
    h = re.search(r"^# (.+)$", text, re.M)
    return h.group(1).replace("*", "") if h else os.path.splitext(os.path.basename(path))[0][3:].replace("-", " ").title()


# -- manifest, images ----------------------------------------------------------------------------------------------
def load_manifest(path):
    """The manifest module's names: PLATES, GALLERY, GALLERY_TITLE, COVER."""
    if not os.path.isfile(path):
        raise BuildError(f"manifest {path} is missing")
    ns = {"__file__": path}
    with open(path, encoding="utf-8") as fh:
        exec(compile(fh.read(), path, "exec"), ns)
    plates = ns.get("PLATES", {})
    if not isinstance(plates, dict):
        raise BuildError(f"manifest {path}: PLATES must be a dict of chapter number -> [(image, caption)]")
    return {"plates": plates, "gallery": ns.get("GALLERY", []), "gallery_title": ns.get("GALLERY_TITLE", DEFAULT_GALLERY_TITLE),
            "cover": ns.get("COVER")}


class Images:
    """Thumbnails of absolute-path images, cached in <work>/plates-cache by md5 of (path, size, quality)."""

    def __init__(self, work, plates_dir):
        self.cache = os.path.join(work, "plates-cache")
        self.plates_dir = os.path.join(work, plates_dir)
        self.missing = []

    def thumb(self, src, px, q):
        from PIL import Image, ImageOps
        os.makedirs(self.cache, exist_ok=True)
        jp = os.path.join(self.cache, hashlib.md5(f"{src}|{px}|{q}".encode()).hexdigest() + ".jpg")
        if not os.path.exists(jp):
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            im.thumbnail((px, px))
            im.save(jp, quality=q, optimize=True)
        return jp

    def plate(self, img, px, q):
        if os.path.isabs(img):
            if not os.path.exists(img):
                self.missing.append(img)
                print("MISSING PLATE", img, file=sys.stderr)
                return None
            return self.thumb(img, px, q)
        jp = os.path.join(self.plates_dir, f"{img}.jpg")
        if not os.path.exists(jp):
            self.missing.append(jp)
            print("MISSING PLATE", jp, file=sys.stderr)
            return None
        return jp


class Plates:
    def __init__(self, images, px, q):
        self.images, self.px, self.q, self.n = images, px, q, 0

    def html(self, items, front=False):
        out = []
        for img, cap in items:
            jp = self.images.plate(img, self.px, self.q)
            if jp is None:
                continue
            if front:
                label, tilt = "Frontispiece", -0.5
            else:
                self.n += 1
                label, tilt = f"Plate {self.n}", TILTS[self.n % 6]
            out.append(f'<section class="plate"><div class="print" style="transform:rotate({tilt}deg)"><img src="{jp}"></div>'
                       f'<p class="platecap"><span class="platenum">{label}</span>{html.escape(cap)}</p></section>\n')
        return "".join(out)


def gallery_html(gal, title, images, px, q):
    """Back matter: [(heading, kind, [(path, name, caption)])]; people 4 a page, places 6."""
    if not gal:
        return ""
    out = [f'<section class="part"><p class="partnum">{html.escape(title)}</p></section>\n']
    for heading, kind, items in gal:
        per = 4 if kind == "people" else 6
        figs = []
        for src, name, cap in items:
            if not os.path.exists(src):
                images.missing.append(src)
                print("MISSING GALLERY IMAGE", src, file=sys.stderr)
                continue
            figs.append(f'<figure><div class="print"><img src="{images.thumb(src, px, q)}"></div>'
                        f'<figcaption><span class="gname">{html.escape(name)}</span>{html.escape(cap)}</figcaption></figure>')
        for i in range(0, len(figs), per):
            out.append(f'<section class="gallery {kind}"><p class="chnum">{html.escape(heading)}</p><div class="grid">{"".join(figs[i:i + per])}</div></section>\n')
    return "".join(out)


# -- the book's body ----------------------------------------------------------------------------------------------
def chapter_files(cfg, folder):
    d = os.path.join(cfg.root, folder)
    if not os.path.isdir(d):
        raise BuildError(f"folder {folder} is missing")
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if cfg.chapter_re.match(f)]


def read(path):
    with open(path, encoding="utf-8") as fh:
        return clean(fh.read())


def episode_date(ep, day):
    iso = ep["date"].replace("{day}", day.zfill(2) if day.isdigit() else day)
    return datetime.date.fromisoformat(iso).strftime(ep.get("date_format", "%A, %B %-d, %Y"))


def assemble(cfg, book, plates, plate_map):
    """-> (chapters html list, toc entries). toc: ('part', label, title) | ('ch', number line, title)."""
    folder_parts = {p[0]: (p[1], p[2]) for p in book.parts if isinstance(p[0], str)}
    number_parts = {p[0]: (p[1], p[2]) for p in book.parts if isinstance(p[0], int)}
    ep = book.episodes
    unit = (ep or {}).get("unit")
    chapters, toc = [], []
    n = 0

    def start(number_line, title, date=False):
        if n in number_parts:
            label, pt = number_parts[n]
            toc.append(("part", label, pt))
            chapters.append(part_html(label, pt))
        toc.append(("ch", number_line, title))
        if n in plate_map:
            chapters.append(plates.html(plate_map[n]))
        h2 = f'<h2 class="date">{html.escape(title)}</h2>' if date else f"<h2>{html.escape(title)}</h2>"
        return f'<p class="chnum">{html.escape(number_line)}</p>{h2}'

    for folder in book.folders:
        if folder in folder_parts:
            label, pt = folder_parts[folder]
            toc.append(("part", label, pt))
            chapters.append(part_html(label, pt))
        if ep:
            day_re = re.compile(ep["day_pattern"])
            join = [str(x) for x in ep.get("join_previous", [])]
            titles = ep.get("titles", {})
            head, body, last = None, [], None
            for f in chapter_files(cfg, folder):
                m = day_re.search(os.path.basename(f))
                if not m:
                    raise BuildError(f"{os.path.relpath(f, cfg.root)} does not match episodes.day_pattern {ep['day_pattern']}")
                day = m.group(1)
                if day != last and day not in join:
                    if head is not None:
                        chapters.append(chapter_html(head, finish("\n\n".join(body))))
                    n += 1
                    last = day
                    word = number_word(n)
                    title = titles.get(str(n)) or episode_date(ep, day)
                    head, body = start(f"{unit} {word}" if unit else word, title, date=True), []
                body.append(body_md(read(f), book.drop_scene_headers))
            if head is not None:
                chapters.append(chapter_html(head, finish("\n\n".join(body))))
        else:
            for f in chapter_files(cfg, folder):
                n += 1
                t = read(f)
                head = start(number_word(n), chapter_title(t, f))
                chapters.append(chapter_html(head, finish(body_md(t, book.drop_scene_headers))))
    return chapters, toc


def toc_html(toc):
    return "".join(
        (f'<p class="tpart">{html.escape(a)}{(": " + html.escape(b)) if b else ""}</p>' if k == "part" else f'<p class="tch"><span>{html.escape(a)}</span> {html.escape(b)}</p>')
        for k, a, b in toc)


# -- version, notice, cover -------------------------------------------------------------------------------------------
def version_string(cfg, book):
    """From the newest tag of the book: 'Draft M.m', 'Draft M.m+1 working (k commits past M.m)' or 'untagged'."""
    match = cfg.tag_pattern.replace("{short}", book.short).replace("{major}", "*").replace("{minor}", "*")
    r = subprocess.run(["git", "-C", cfg.root, "describe", "--tags", "--match", match], capture_output=True, text=True).stdout.strip()
    if not r:
        return "untagged"
    m = re.match(r"^(.*?)(?:-(\d+)-g[0-9a-f]+)?$", r)
    parsed = cfg.parse_tag(m.group(1))
    if not parsed:
        return r
    _, major, minor = parsed
    if not m.group(2):
        return f"Draft {major}.{minor}"
    return f"Draft {major}.{minor + 1} working ({m.group(2)} commits past {major}.{minor})"


def fill(template, **values):
    for k, v in values.items():
        template = template.replace("{" + k + "}", v)
    return template


def notice_html(cfg, book):
    tpl = book.notice or "<p>This is a working draft of <i>{title}</i>, {label_lower} of <i>{series}</i>.</p>"
    return fill(tpl, title=html.escape(book.title), series=html.escape(cfg.series), label=html.escape(book.label), label_lower=html.escape(book.label.lower()))


def cover_jpeg(src, out, quality):
    """The cover as a jpeg at the given quality (sips on macOS, else PIL)."""
    if not os.path.isfile(src):
        raise BuildError(f"cover {src} is missing")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if shutil.which("sips"):
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(quality), src, "--out", out], capture_output=True)
    else:
        from PIL import Image
        Image.open(src).convert("RGB").save(out, quality=quality)
    return out


# -- the build -------------------------------------------------------------------------------------------------------
def build(cfg, key, out, work=None, manifest=None, cover=None, css=None, version=None, plate_px=760, plate_q=60,
          gallery_px=480, cover_q=82, plates_dir="plates", chrome=None, html_only=False):
    book = cfg.book(key)
    work = os.path.join(cfg.root, work or cfg.work_dir) if not os.path.isabs(work or cfg.work_dir) else (work or cfg.work_dir)
    os.makedirs(os.path.join(work, "pdf"), exist_ok=True)
    man_path = manifest or cfg.manifest(key)
    man = load_manifest(cfg.abspath(man_path)) if man_path else {"plates": {}, "gallery": [], "gallery_title": DEFAULT_GALLERY_TITLE, "cover": None}
    css = css or (cfg.abspath(cfg.css) if cfg.css else None)
    if not css or not os.path.isfile(css):
        css = DEFAULT_CSS
    if not shutil.which("pandoc"):
        raise BuildError("pandoc is not installed")
    chrome = chrome or cfg.chrome or DEFAULT_CHROME
    if not html_only and not (os.path.isfile(chrome) or shutil.which(chrome)):
        raise BuildError(f"no headless browser at {chrome} (pdf.chrome in the writer config, or --chrome)")

    images = Images(work, plates_dir)
    plates = Plates(images, plate_px, plate_q)
    chapters, toc = assemble(cfg, book, plates, man["plates"])
    if man["gallery"]:
        chapters.append(gallery_html(man["gallery"], man["gallery_title"], images, gallery_px, plate_q))
    version = version or version_string(cfg, book)
    built = datetime.date.today().strftime("%B %Y")
    imprint = fill(cfg.imprint, version=version, built=built)
    cover_src = cover or man["cover"] or os.path.join(work, "covers", f"{book.short}.png")
    cover_jpg = cover_jpeg(cover_src, os.path.join(work, "covers", f"{book.short}-used.jpg"), cover_q)
    series = html.escape(cfg.series)
    front = (f'<section class="cover"><img src="{cover_jpg}"></section>\n'
             f'<section class="half"><p class="series">{series}</p></section>\n'
             f'{plates.html(man["plates"].get(0, []), front=True)}<section class="title"><p class="series">{series}</p>'
             f'<p class="booknum">{html.escape(book.label)}</p><h1>{html.escape(book.title)}</h1><p class="rule">❦</p>'
             f'<p class="sub">{html.escape(book.subtitle or "")}</p><p class="imprint">{html.escape(imprint)}</p></section>\n'
             f'<section class="notice">{notice_html(cfg, book)}</section>\n'
             f'<section class="toc"><p class="chnum">Contents</p>{toc_html(toc)}</section>\n')
    md = f'---\ntitle: "{book.title}"\n---\n\n' + front + "\n" + "".join(chapters)
    md_path = os.path.join(work, "pdf", f"{book.short}.md")
    html_path = os.path.join(work, "pdf", f"{book.short}.html")
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(md)
    subprocess.run(["pandoc", "-f", "markdown+smart", "-s", "--metadata", f"title={book.title}", "--css", css, "--embed-resources", md_path, "-o", html_path], check=True)
    result = {"book": book.id, "version": version, "imprint": imprint, "markdown": md_path, "html": html_path, "css": css,
              "manifest": man_path, "cover": cover_src, "plates": plates.n, "missing": images.missing, "cap_mb": cfg.size_cap_mb}
    if html_only:
        return result
    out = os.path.abspath(out)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    subprocess.run([chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + out, html_path], capture_output=True)
    if not os.path.isfile(out):
        raise BuildError(f"{chrome} wrote no PDF at {out}")
    size = os.path.getsize(out)
    pages = None
    if shutil.which("pdfinfo"):
        info = subprocess.run(["pdfinfo", out], capture_output=True, text=True).stdout
        m = re.search(r"Pages:\s+(\d+)", info)
        pages = int(m.group(1)) if m else None
    result.update(pdf=out, pages=pages, bytes=size, kb=size // 1024, over_cap=size > cfg.size_cap_mb * 1024 * 1024)
    return result


def build_text_only(cfg, key, out, title=None, author=None):
    """The minimum-size text-only PDF: Times unembedded, chapters and prose only (reportlab)."""
    try:
        from reportlab.lib.enums import TA_JUSTIFY
        from reportlab.lib.pagesizes import inch
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate
    except ImportError:
        raise BuildError("reportlab is not installed (python3 -m pip install reportlab)")
    book = cfg.book(key)
    title = title or book.title
    author = author or cfg.series
    body = ParagraphStyle("b", fontName="Times-Roman", fontSize=11, leading=14.5, alignment=TA_JUSTIFY, spaceAfter=5)
    head = ParagraphStyle("h", fontName="Times-Roman", fontSize=14, leading=18, spaceAfter=14, spaceBefore=6)
    out = os.path.abspath(out)
    doc = SimpleDocTemplate(out, pagesize=(6 * inch, 9 * inch), leftMargin=.65 * inch, rightMargin=.65 * inch, topMargin=.7 * inch,
                            bottomMargin=.7 * inch, title=title, author=author, pageCompression=1)
    story = []
    ep = book.episodes
    unit = (ep or {}).get("unit")
    n = 0

    def heading(text):
        if story:
            story.append(PageBreak())
        story.append(Paragraph(html.escape(text), head))

    def prose(t):
        for para in t.split("\n\n"):
            q = para.strip()
            if not q or q.startswith("#") or q == "---":
                continue
            q = html.escape(q).replace("\n", " ")
            q = re.sub(r"\*\*(.+?)\*\*", r"\1", q)
            q = re.sub(r"\*(.+?)\*", r"<i>\1</i>", q)
            story.append(Paragraph(q, body))

    for folder in book.folders:
        last = None
        for f in chapter_files(cfg, folder):
            t = read(f)
            if ep:
                m = re.search(ep["day_pattern"], os.path.basename(f))
                if not m:
                    raise BuildError(f"{os.path.relpath(f, cfg.root)} does not match episodes.day_pattern {ep['day_pattern']}")
                day = m.group(1)
                if day != last and day not in [str(x) for x in ep.get("join_previous", [])]:
                    n += 1
                    last = day
                    word = number_word(n)
                    heading(f"{(unit + ' ') if unit else ''}{word}. {ep.get('titles', {}).get(str(n)) or episode_date(ep, day)}")
            else:
                n += 1
                heading(f"{number_word(n)}. {chapter_title(t, f)}")
            prose(t)
    doc.build(story)
    size = os.path.getsize(out)
    return {"book": book.id, "pdf": out, "bytes": size, "kb": size // 1024, "text_only": True}


# -- command line ----------------------------------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the designed reader PDF of one book from the writer config and its manifest.")
    ap.add_argument("book", help="a book id, short name or alias from the writer config")
    ap.add_argument("out", help="the PDF to write")
    ap.add_argument("--root", help="the project root (default: walk up from the cwd, or WRITER_ROOT)")
    ap.add_argument("--work", help="the intermediates folder (default pdf.work_dir, else .rasa/local/build)")
    ap.add_argument("--manifest", help="a manifest file instead of pdf.manifests[<book>]")
    ap.add_argument("--cover", help="the cover image (default the manifest's COVER, else <work>/covers/<short>.png)")
    ap.add_argument("--css", help="a stylesheet instead of pdf.css (the engine's book.default.css when neither exists)")
    ap.add_argument("--version-string", help="the version text for the imprint instead of the one read from the tag")
    ap.add_argument("--plate-px", type=int, default=760, help="plate thumbnail size (default 760)")
    ap.add_argument("--plate-q", type=int, default=60, help="plate and gallery jpeg quality (default 60)")
    ap.add_argument("--gallery-px", type=int, default=480, help="gallery thumbnail size (default 480)")
    ap.add_argument("--cover-q", type=int, default=82, help="cover jpeg quality (default 82)")
    ap.add_argument("--plates-dir", default="plates", help="folder under --work for relative plate images (default plates)")
    ap.add_argument("--chrome", help="the headless browser (default pdf.chrome, else Google Chrome on macOS)")
    ap.add_argument("--html-only", action="store_true", help="stop after pandoc (no browser needed)")
    ap.add_argument("--text-only", action="store_true", help="write the minimum-size text-only PDF instead (reportlab)")
    ap.add_argument("--author", help="--text-only: the PDF's author metadata (default the series)")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    a = ap.parse_args(argv)
    try:
        cfg = _config.load(a.root)
        if a.text_only:
            r = build_text_only(cfg, a.book, a.out, author=a.author)
        else:
            r = build(cfg, a.book, a.out, work=a.work, manifest=a.manifest, cover=a.cover, css=a.css, version=a.version_string,
                      plate_px=a.plate_px, plate_q=a.plate_q, gallery_px=a.gallery_px, cover_q=a.cover_q, plates_dir=a.plates_dir,
                      chrome=a.chrome, html_only=a.html_only)
    except (_config.ConfigError, BuildError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 3
    except subprocess.CalledProcessError as e:
        print(f"refused: {e.cmd[0]} failed ({e.returncode})", file=sys.stderr)
        return 3
    fail = bool(r.get("over_cap")) or bool(r.get("missing"))
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    elif r.get("text_only"):
        print(os.path.basename(r["pdf"]), r["kb"], "KB")
    elif "pdf" in r:
        print(os.path.basename(r["pdf"]), r["pages"], "pages", r["kb"], "KB" + (f"  OVER THE {cfg.size_cap_mb} MB CAP" if r["over_cap"] else ""))
    else:
        print(r["html"], f"({r['imprint']})")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
