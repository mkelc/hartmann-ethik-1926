#!/usr/bin/env python3
"""Build the EPUB 3, the PDF and the web reading edition from text/.

    python3 build/build.py            # all three, into dist/
    python3 build/build.py --epub     # EPUB only
    python3 build/build.py --pdf      # PDF only
    python3 build/build.py --html     # web edition only (dist/html; copies an EPUB/PDF already in dist/)
    python3 build/build.py --check    # also run EPUBCheck (needs java and EPUBCHECK_JAR)

Requirements: Python 3.10+, pandoc 3, rsvg-convert, and for the PDF LuaLaTeX
with luaotfload (TeX Live with koma-script, microtype, babel-german, hyph-utf8
(German, 1901 patterns), pdfpages, hyperref, bookmark, enumitem, xcolor). The
web edition's search index needs npx (Node.js), which fetches Pagefind. The
fonts (EB Garamond, OFL) are in build/assets/fonts/. See build/README.md.

One source, three outputs: build/filter.lua turns the conventions of
TRANSCRIPTION_GUIDELINES.md (page markers, Sperrdruck, Antiqua, …) into HTML
for the EPUB and the web edition and into LaTeX for the PDF. The table of
contents is generated from the headings of the text, not copied from the
printed one.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from xml.dom import minidom

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "text"
BUILD = ROOT / "build"
ASSETS = BUILD / "assets"
FONTS = ASSETS / "fonts"
DIST = ROOT / "dist"
WORK = DIST / "work"
FILTER = BUILD / "filter.lua"

BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/mkelc/hartmann-ethik-1926"))
REPO_URL = "https://github.com/mkelc/hartmann-ethik-1926"
NAME = "hartmann-ethik-1926"

ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8}
TEIL = {"Erster": 1, "Zweiter": 2, "Dritter": 3}
PB_LINE = re.compile(r"^\[\]\{\.pb p=\"([0-9IVXL]+)\"\}$")


def pb(p: str) -> str:
    return f'[]{{.pb p="{p}"}}'


# ---------------------------------------------------------------- headings ----
@dataclass
class Heading:
    kind: str          # vorwort, einleitung, einl, teil, abschnitt, kapitel, ua
    id: str
    md: str            # heading text as in the source (Markdown inline)
    nr: str = ""
    titel: str = ""
    zusatz: str = ""
    page: str = ""     # page of the 1926 printing
    unit: str = ""     # EPUB file (without .xhtml)
    children: list = field(default_factory=list)


def md_plain(s: str) -> str:
    s = re.sub(r"\[([^\[\]]*)\]\{\.antiqua\}", r"\1", s)
    s = re.sub(r"\^([^^]*)\^", r"\1", s)
    return s.replace("*", "").strip()


GREEK = re.compile(r"[\u0370-\u03FF\u1F00-\u1FFF][\u0370-\u03FF\u1F00-\u1FFF’ʼ᾿]*")


def md_html(s: str) -> str:
    """Tiny inline converter for heading labels in the visible table of contents."""
    out = html.escape(s, quote=False)
    out = re.sub(r"\[([^\[\]]*)\]\{\.antiqua\}", r'<i class="antiqua">\1</i>', out)
    out = re.sub(r"\^([^^]*)\^", r"<sup>\1</sup>", out)
    out = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", out)
    out = GREEK.sub(lambda m: f'<span lang="grc" xml:lang="grc">{m.group(0)}</span>', out)
    return out


def no_period(s: str) -> str:
    return s[:-1] if s.endswith(".") else s


def label(h: Heading) -> str:
    """Entry of the table of contents (Markdown inline)."""
    if h.kind in ("vorwort", "einleitung", "ua"):
        return no_period(h.md)
    if h.kind == "einl":
        return f"{h.nr} {no_period(h.titel)}"
    if h.kind == "teil":
        return f"{h.nr}. {h.titel} {no_period(h.zusatz)}".strip()
    if h.kind == "abschnitt":
        return f"{h.nr}: {no_period(h.titel)}"
    if h.kind == "kapitel":
        return f"{h.nr}. {no_period(h.titel)}"
    return no_period(h.md)


# ------------------------------------------------------------ preprocessing ----
def preprocess(name: str, text: str, headings: list[Heading], state: dict) -> str:
    """Rewrite one source file into the Markdown that filter.lua expects."""
    text = re.sub(r"<!--.*?-->\n?", "", text, flags=re.S)
    # 1926 page of every heading: the last page marker before it, or the marker
    # that stands right after it (headings at the top of a page).
    lines = text.split("\n")
    page = state.get("page", "")
    pages_of = {}
    for i, line in enumerate(lines):
        if re.match(r"^#{1,4} ", line):
            pg = page
            j = i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j].startswith("#")):
                j += 1
            if j < len(lines):
                m = re.fullmatch(r"\{p\. ([0-9IVXL]+)\}", lines[j].strip())
                if m:
                    pg = m.group(1)
            pages_of[i] = pg
        for m in re.finditer(r"\{p\. ([0-9IVXL]+)\}", line):
            page = m.group(1)
    state["page"] = page

    out = []
    for i, line in enumerate(lines):
        m = re.match(r"^(#{1,4}) (.+?)\s*$", line)
        if m:
            line = heading(name, len(m.group(1)), m.group(2), pages_of.get(i, ""), headings, state)
        out.append(line)
    text = "\n".join(out)

    # words divided at a page break: join them, the marker follows the word
    text = re.sub(r"(\S+)-\* \{p\. ([0-9IVXL]+)\} \*(\S+)",
                  lambda m: m.group(1) + m.group(3) + pb(m.group(2)), text)
    text = re.sub(r"(\S+)- \{p\. ([0-9IVXL]+)\} (\S+)",
                  lambda m: m.group(1) + m.group(3) + pb(m.group(2)), text)
    text = re.sub(r"\{p\. ([0-9IVXL]+)\}", lambda m: pb(m.group(1)), text)
    return text


def heading(name: str, level: int, t: str, page: str, headings: list[Heading], state: dict) -> str:
    def add(kind, id_, nr="", titel="", zusatz=""):
        headings.append(Heading(kind, id_, t, nr, titel, zusatz, page))

    if level == 1 and t.startswith("Vorwort"):
        add("vorwort", "vorwort")
        return f"# {t} {{#vorwort .vorwort}}"
    if level == 1 and t.startswith("Einleitung"):
        add("einleitung", "einleitung")
        return f"# {t} {{#einleitung .einleitung}}"
    if level == 1:
        m = re.match(r"^(\S+ Teil)\. (.+?) (\(.+\)\.?)$", t)
        if not m:
            raise SystemExit(f"{name}: unknown part heading: {t}")
        n = TEIL[m.group(1).split()[0]]
        state["teil"] = n
        id_ = f"teil-{n}"
        add("teil", id_, m.group(1), m.group(2), m.group(3))
        return (f"# [{m.group(1)}]{{.nr}} [{m.group(2)}]{{.titel}} "
                f"[{m.group(3)}]{{.zusatz}} {{#{id_} .teil}}")
    if level == 2 and name.startswith("010"):
        m = re.match(r"^(\d+\.) (.+)$", t)
        id_ = f"einl-{m.group(1)[:-1]}"
        add("einl", id_, m.group(1), m.group(2))
        return f"## [{m.group(1)}]{{.nr}} [{m.group(2)}]{{.titel}} {{#{id_} .einl}}"
    if level == 2:
        m = re.match(r"^([IVX]+)\. Abschnitt: (.+)$", t)
        if not m:
            raise SystemExit(f"{name}: unknown Abschnitt heading: {t}")
        id_ = f"teil-{state['teil']}-abschnitt-{ROMAN[m.group(1)]}"
        nr = f"{m.group(1)}. Abschnitt"
        add("abschnitt", id_, nr, m.group(2))
        return f"## [{nr}]{{.nr}} [{m.group(2)}]{{.titel}} {{#{id_} .abschnitt}}"
    if level == 3:
        m = re.match(r"^(\d+)\. Kapitel\. (.+)$", t)
        if not m:
            raise SystemExit(f"{name}: unknown chapter heading: {t}")
        state["kap"] = int(m.group(1))
        id_ = f"kap-{m.group(1)}"
        nr = f"{m.group(1)}. Kapitel"
        add("kapitel", id_, nr, m.group(2))
        return f"### [{nr}]{{.nr}} [{m.group(2)}]{{.titel}} {{#{id_} .kapitel}}"
    if level == 4:
        m = re.match(r"^([a-z])\) ", t)
        if not m:
            raise SystemExit(f"{name}: unknown section heading: {t}")
        id_ = f"kap-{state['kap']}-{m.group(1)}"
        add("ua", id_)
        return f"#### {t} {{#{id_} .ua}}"
    raise SystemExit(f"{name}: unexpected heading: {t}")


def load() -> tuple[list[tuple[str, str]], list[Heading]]:
    files = sorted(p for p in TEXT.glob("*.md"))
    headings: list[Heading] = []
    state: dict = {}
    md = [(p.name, preprocess(p.name, p.read_text(encoding="utf-8"), headings, state)) for p in files]
    return md, headings


def toc_tree(headings: list[Heading]) -> list[Heading]:
    order = {"vorwort": 0, "einleitung": 0, "teil": 0, "einl": 1, "abschnitt": 1, "kapitel": 2, "ua": 3}
    roots: list[Heading] = []
    stack: list[Heading] = []
    for h in headings:
        lvl = order[h.kind]
        h.children = []
        while stack and order[stack[-1].kind] >= lvl:
            stack.pop()
        (stack[-1].children if stack else roots).append(h)
        stack.append(h)
    return roots


# ---------------------------------------------------------------- utilities ----
def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.stderr.write(r.stdout[-4000:] + r.stderr[-4000:])
        raise SystemExit(f"command failed: {' '.join(map(str, cmd[:3]))} …")
    return r.stdout


def pandoc(md: str, to: str) -> str:
    return run(["pandoc", "-f", "markdown-smart-fancy_lists", "-t", to, "--wrap=none",
                f"--lua-filter={FILTER}"], input=md)


def git_rev() -> str:
    try:
        rev = run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"]).strip()
        dirty = run(["git", "-C", str(ROOT), "status", "--porcelain", "--", "text", "build"]).strip()
        return rev + ("+" if dirty else "")
    except SystemExit:
        return "unbekannt"


def today_de(d: dt.date) -> str:
    months = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
              "September", "Oktober", "November", "Dezember"]
    return f"{d.day}. {months[d.month - 1]} {d.year}"


def fontconfig_env() -> dict:
    """rsvg-convert sees the edition's fonts through a private fontconfig file."""
    WORK.mkdir(parents=True, exist_ok=True)
    conf = WORK / "fonts.conf"
    conf.write_text(
        '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
        f"<dir>{FONTS}</dir><cachedir>{WORK / 'fccache'}</cachedir></fontconfig>\n",
        encoding="utf-8")
    env = dict(os.environ)
    env["FONTCONFIG_FILE"] = str(conf)
    return env


def impressum_md(pagination: str) -> str:
    s = (ASSETS / "impressum.md").read_text(encoding="utf-8")
    d = dt.date.today()
    return (s.replace("@@DATUM@@", today_de(d)).replace("@@QUELLSTAND@@", git_rev())
             .replace("@@PAGINATION@@", pagination))


# -------------------------------------------------------------------- EPUB ----
XHTML = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="de" xml:lang="de">
<head>
<meta charset="UTF-8"/>
<title>{title}</title>
<link rel="stylesheet" type="text/css" href="../styles/edition.css"/>
</head>
<body{body}>
{content}
</body>
</html>
"""


def split_units(name: str, md: str) -> list[tuple[str, str]]:
    if name.startswith("000"):
        return [("titelblatt-1926", md)]
    if name.startswith("002"):
        return [("vorwort", md)]
    if name.startswith("010"):
        return [("einleitung", md)]
    units, cur, cur_name, content = [], [], None, False
    for line in md.split("\n"):
        m = re.match(r"^#{1,3} .*\{#(\S+) \.(teil|abschnitt|kapitel)\}$", line)
        if m:
            if content:
                tail = []
                while cur and (not cur[-1].strip() or PB_LINE.match(cur[-1].strip())):
                    tail.insert(0, cur.pop())
                units.append((cur_name, "\n".join(cur)))
                cur, cur_name, content = tail, None, False
            if m.group(2) == "kapitel":
                cur_name = "kap-%02d" % int(m.group(1).split("-")[1])
            elif cur_name is None:
                cur_name = m.group(1)
            cur.append(line)
            continue
        cur.append(line)
        s = line.strip()
        if s and not PB_LINE.match(s) and not s.startswith("#"):
            content = True
    if cur:
        units.append((cur_name, "\n".join(cur)))
    return units


def fix_footnotes(frag: str) -> str:
    frag = frag.replace('role="doc-noteref"', 'epub:type="noteref" role="doc-noteref"')
    m = re.search(r'<(section|aside) id="footnotes"[^>]*>(.*?)</\1>\s*$', frag, flags=re.S)
    if not m:
        return frag
    notes = []
    for n, body in re.findall(r'<li id="fn(\d+)">(.*?)</li>', m.group(2), flags=re.S):
        body = re.sub(r'\s*<a href="#fnref\d+" class="footnote-back" role="doc-backlink">.*?</a>', "", body)
        back = f'<a class="fn-nr" href="#fnref{n}" role="doc-backlink">{n}</a> '
        body = re.sub(r"<p>", "<p>" + back, body, count=1) if "<p>" in body else back + body
        notes.append(f'<aside id="fn{n}" class="fn" epub:type="footnote" role="doc-footnote">{body.strip()}</aside>')
    return frag[:m.start()] + '<section class="fussnoten" aria-label="Fußnoten">\n' + "\n".join(notes) + "\n</section>\n"


def section_type(unit: str) -> tuple[str, str]:
    if unit == "vorwort":
        return "preface", "doc-preface"
    if unit == "einleitung":
        return "introduction", "doc-introduction"
    if unit == "titelblatt-1926":
        return "", ""
    return "chapter", "doc-chapter"


def xhtml_doc(title: str, content: str, body: str = "") -> str:
    doc = XHTML.format(title=html.escape(title), content=content, body=body)
    try:
        minidom.parseString(doc.encode("utf-8"))  # fail early on malformed markup
    except Exception as e:
        bad = WORK / "malformed.xhtml"
        bad.write_text(doc, encoding="utf-8")
        raise SystemExit(f"malformed XHTML in '{title}': {e} (see {bad})")
    return doc


_converted = None


def convert_units(md_files, headings):
    """Split the text into reading units (1926 title page, preface, introduction, one
    unit per chapter) and convert each to an HTML fragment. Shared by EPUB and web."""
    global _converted
    if _converted:
        return _converted
    print("Converting the text …", flush=True)
    units: list[tuple[str, str]] = []
    for name, md in md_files:
        units.extend(split_units(name, md))
    names = [u for u, _ in units]
    if len(set(names)) != len(names):
        raise SystemExit(f"duplicate unit names: {names}")
    hid_unit = {}
    for u, md in units:
        for hid in re.findall(r"\{#(\S+) \.\w+\}", md):
            hid_unit[hid] = u
    for h in headings:
        h.unit = hid_unit[h.id]

    with concurrent.futures.ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        frags = [fix_footnotes(f) for f in ex.map(lambda u: pandoc(u[1], "html5"), units)]

    unit_title = {}
    for h in headings:
        if h.kind == "kapitel":
            unit_title[h.unit] = md_plain(label(h))
        else:
            unit_title.setdefault(h.unit, md_plain(label(h)))
    unit_title["titelblatt-1926"] = "Titelblatt der Erstausgabe"
    page_ids: list[tuple[str, str]] = []   # (page, unit) in reading order
    for u, frag in zip(names, frags):
        page_ids += [(p, u) for p in re.findall(r'id="s([0-9IVXL]+)"', frag)]
    _converted = (names, frags, unit_title, page_ids)
    return _converted


def build_epub(md_files, headings, check: bool) -> Path:
    names, frags, unit_title, page_ids = convert_units(md_files, headings)
    print("EPUB: packaging …", flush=True)
    out = WORK / "epub"
    if out.exists():
        shutil.rmtree(out)
    (out / "META-INF").mkdir(parents=True)
    oebps = out / "OEBPS"
    for d in ("text", "styles", "fonts", "images"):
        (oebps / d).mkdir(parents=True)

    for u, frag in zip(names, frags):
        etype, role = section_type(u)
        first = re.search(r'<h\d id="([^"]+)"', frag)
        attrs = ""
        if etype:
            attrs = f' epub:type="{etype}" role="{role}"' + (f' aria-labelledby="{first.group(1)}"' if first else "")
        body = ' epub:type="bodymatter"' if u == "einleitung" else ""
        content = f'<section class="unit"{attrs}>\n{frag}</section>'
        (oebps / "text" / f"{u}.xhtml").write_text(
            xhtml_doc(unit_title.get(u, "Ethik"), content, body), encoding="utf-8")

    # generated front matter
    env = fontconfig_env()
    run(["rsvg-convert", "-w", "1600", "-h", "2400", "-o", str(oebps / "images" / "cover.png"),
         str(ASSETS / "cover.svg")], env=env)
    (oebps / "text" / "cover.xhtml").write_text(xhtml_doc("Umschlag", (
        '<section class="cover" epub:type="cover">\n'
        '<img src="../images/cover.png" alt="Umschlag: Nicolai Hartmann, Ethik. '
        'Nach der Erstausgabe 1926. Freie Edition."/>\n</section>'), ' class="cover-page"'), encoding="utf-8")
    (oebps / "text" / "titelseite.xhtml").write_text(xhtml_doc("Titel", (
        '<section class="titelseite" epub:type="titlepage">\n'
        '<p class="ts-autor">Nicolai Hartmann</p>\n<hr class="ts-linie"/>\n'
        '<h1 class="ts-titel">Ethik</h1>\n<hr class="ts-linie"/>\n'
        '<p class="ts-unter">Nach der Erstausgabe<br/>Berlin und Leipzig 1926</p>\n'
        '<p class="ts-edition">Freie, KI-gestützte Edition</p>\n'
        f'<p class="ts-jahr">{dt.date.today().year}</p>\n</section>')), encoding="utf-8")
    imp = pandoc(impressum_md("hier in eckigen Klammern im Text"), "html5")
    (oebps / "text" / "impressum.xhtml").write_text(xhtml_doc("Impressum", (
        '<section class="impressum" epub:type="colophon" role="doc-colophon" aria-label="Impressum">\n'
        + imp + "</section>")), encoding="utf-8")

    tree = toc_tree(headings)
    (oebps / "text" / "inhalt.xhtml").write_text(xhtml_doc("Inhalt", visible_toc(tree)), encoding="utf-8")
    (oebps / "nav.xhtml").write_text(nav_doc(tree, page_ids), encoding="utf-8")
    (oebps / "toc.ncx").write_text(ncx_doc(tree), encoding="utf-8")

    shutil.copy(ASSETS / "edition.css", oebps / "styles" / "edition.css")
    fonts = ["EBGaramond12-Regular.otf", "EBGaramond12-Italic.otf"]
    for f in fonts:
        shutil.copy(FONTS / f, oebps / "fonts" / f)

    spine = ["cover", "titelseite", "impressum", "titelblatt-1926", "vorwort", "inhalt"] + \
            [u for u in names if u not in ("titelblatt-1926", "vorwort")]
    (out / "mimetype").write_text("application/epub+zip", encoding="ascii")
    (out / "META-INF" / "container.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>\n'
        "</container>\n", encoding="utf-8")
    (oebps / "content.opf").write_text(opf_doc(spine, fonts), encoding="utf-8")

    DIST.mkdir(exist_ok=True)
    epub = DIST / f"{NAME}.epub"
    with zipfile.ZipFile(epub, "w") as z:
        z.write(out / "mimetype", "mimetype", compress_type=zipfile.ZIP_STORED)
        for p in sorted(out.rglob("*")):
            if p.is_file() and p.name != "mimetype":
                z.write(p, p.relative_to(out).as_posix(), compress_type=zipfile.ZIP_DEFLATED)
    print(f"EPUB: {epub} ({epub.stat().st_size // 1024} KB, {len(spine)} documents, {len(page_ids)} page markers)")
    if check:
        epubcheck(epub)
    return epub


def toc_li(h: Heading, visible: bool) -> str:
    href = f"{h.unit}.xhtml#{h.id}" if visible else f"text/{h.unit}.xhtml#{h.id}"
    lab = md_html(label(h)) if visible else html.escape(md_plain(label(h)))
    if visible and h.kind == "teil":
        lab = (f'<span class="toc-nr">{md_html(h.nr)}</span> '
               f'<span class="toc-titel">{md_html(h.titel)} {md_html(no_period(h.zusatz))}</span>')
    s = f'<li class="toc-{h.kind}"><a href="{href}">{lab}</a>'
    if visible and h.page:
        s += f' <span class="tp">{h.page}</span>'
    if h.children:
        s += "\n<ol>\n" + "\n".join(toc_li(c, visible) for c in h.children) + "\n</ol>\n"
    return s + "</li>"


def visible_toc(tree) -> str:
    return ('<nav class="inhalt" role="doc-toc" aria-labelledby="inhalt">\n'
            '<h1 id="inhalt">Inhalt</h1>\n'
            '<p class="inhalt-note">Die kleinen Zahlen nennen die Seiten der Erstausgabe von 1926.</p>\n'
            '<ol class="toc">\n' + "\n".join(toc_li(h, True) for h in tree) + "\n</ol>\n</nav>")


def nav_doc(tree, page_ids) -> str:
    front = [("cover", "Umschlag", "cover"), ("titelseite", "Titel", "titlepage"),
             ("inhalt", "Inhalt", "toc"), ("einleitung", "Einleitung", "bodymatter")]
    lm = "\n".join(f'<li><a epub:type="{t}" href="text/{u}.xhtml">{lab}</a></li>' for u, lab, t in front)
    pl = "\n".join(f'<li><a href="text/{u}.xhtml#s{p}">{p}</a></li>' for p, u in page_ids)
    toc = ('<li><a href="text/titelseite.xhtml">Titel</a></li>\n'
           '<li><a href="text/impressum.xhtml">Impressum</a></li>\n'
           '<li><a href="text/titelblatt-1926.xhtml">Titelblatt der Erstausgabe</a></li>\n'
           + "\n".join(toc_li(h, False) for h in tree[:1])
           + '\n<li><a href="text/inhalt.xhtml">Inhalt</a></li>\n'
           + "\n".join(toc_li(h, False) for h in tree[1:]))
    doc = XHTML.format(title="Inhalt", body="", content=(
        f'<nav epub:type="toc" id="toc" role="doc-toc">\n<h1>Inhalt</h1>\n<ol>\n{toc}\n</ol>\n</nav>\n'
        f'<nav epub:type="landmarks" id="landmarks" hidden="hidden">\n<h2>Orientierung</h2>\n<ol>\n{lm}\n</ol>\n</nav>\n'
        f'<nav epub:type="page-list" id="page-list" hidden="hidden">\n<h2>Seiten der Erstausgabe</h2>\n<ol>\n{pl}\n</ol>\n</nav>'))
    doc = doc.replace('href="../styles/edition.css"', 'href="styles/edition.css"')
    minidom.parseString(doc.encode("utf-8"))
    return doc


def ncx_doc(tree) -> str:
    n = [0]

    def point(h, depth):
        n[0] += 1
        k = n[0]
        kids = "".join(point(c, depth + 1) for c in h.children)
        return (f'<navPoint id="np{k}" playOrder="{k}"><navLabel><text>{html.escape(md_plain(label(h)))}'
                f'</text></navLabel><content src="text/{h.unit}.xhtml#{h.id}"/>{kids}</navPoint>\n')

    pts = "".join(point(h, 1) for h in tree)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1" xml:lang="de">\n'
            f'<head><meta name="dtb:uid" content="{BOOK_ID}"/><meta name="dtb:depth" content="4"/>'
            '<meta name="dtb:totalPageCount" content="0"/><meta name="dtb:maxPageNumber" content="0"/></head>\n'
            '<docTitle><text>Ethik</text></docTitle>\n<docAuthor><text>Nicolai Hartmann</text></docAuthor>\n'
            f"<navMap>\n{pts}</navMap>\n</ncx>\n")


def opf_doc(spine, fonts) -> str:
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
             '<item id="css" href="styles/edition.css" media-type="text/css"/>',
             '<item id="cover-image" href="images/cover.png" media-type="image/png" properties="cover-image"/>']
    items += [f'<item id="font-{i}" href="fonts/{f}" media-type="font/otf"/>' for i, f in enumerate(fonts)]
    items += [f'<item id="{u}" href="text/{u}.xhtml" media-type="application/xhtml+xml"/>' for u in spine]
    refs = "\n".join(f'<itemref idref="{u}"/>' for u in spine)
    a11y = ("Vollständige Navigation über ein Inhaltsverzeichnis bis zu den Unterabschnitten; die Seitenzählung "
            "der Erstausgabe von 1926 ist als Seitenumbruchmarke im Text und als Seitenliste enthalten. Gesperrter "
            "Text ist als Hervorhebung ausgezeichnet, griechische Wörter sind sprachlich ausgezeichnet. Die drei "
            "Abbildungen der Druckausgabe sind nur beschrieben (englisch).")
    meta = f"""<dc:identifier id="uid">{BOOK_ID}</dc:identifier>
<dc:title id="title">Ethik</dc:title>
<meta refines="#title" property="title-type">main</meta>
<dc:creator id="aut">Nicolai Hartmann</dc:creator>
<meta refines="#aut" property="role" scheme="marc:relators">aut</meta>
<meta refines="#aut" property="file-as">Hartmann, Nicolai</meta>
<dc:contributor id="trc">Claude (Anthropic)</dc:contributor>
<meta refines="#trc" property="role" scheme="marc:relators">trc</meta>
<dc:contributor id="pdr">Marian Kelc</dc:contributor>
<meta refines="#pdr" property="role" scheme="marc:relators">pdr</meta>
<dc:language>de</dc:language>
<dc:date>{dt.date.today().isoformat()}</dc:date>
<dc:source id="src">Nicolai Hartmann: Ethik. Berlin und Leipzig: Walter de Gruyter &amp; Co., 1926</dc:source>
<meta refines="#src" property="source-of">pagination</meta>
<dc:rights>Text gemeinfrei; Transkription und Satz: CC0 1.0</dc:rights>
<dc:description>Freie, KI-gestützte Edition von Nicolai Hartmanns Ethik nach der Erstausgabe von 1926, mit der Seitenzählung der Erstausgabe. {REPO_URL}</dc:description>
<dc:subject>Philosophie</dc:subject>
<dc:subject>Ethik</dc:subject>
<dc:subject>Wertethik</dc:subject>
<meta property="dcterms:modified">{now}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">tableOfContents</meta>
<meta property="schema:accessibilityFeature">readingOrder</meta>
<meta property="schema:accessibilityFeature">pageBreakMarkers</meta>
<meta property="schema:accessibilityFeature">pageNavigation</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityFeature">displayTransformability</meta>
<meta property="schema:accessibilityFeature">ARIA</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">{a11y}</meta>
<meta name="cover" content="cover-image"/>"""
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="de">\n'
            f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n{meta}\n</metadata>\n'
            "<manifest>\n" + "\n".join(items) + "\n</manifest>\n"
            f'<spine toc="ncx">\n{refs}\n</spine>\n</package>\n')


def epubcheck(epub: Path):
    jar = os.environ.get("EPUBCHECK_JAR")
    if not jar or not Path(jar).exists():
        print("EPUBCheck: set EPUBCHECK_JAR to the path of epubcheck.jar to validate", flush=True)
        return
    r = subprocess.run(["java", "-jar", jar, str(epub)], capture_output=True, text=True)
    sys.stdout.write(r.stdout[-6000:] + r.stderr[-6000:])
    if r.returncode != 0:
        raise SystemExit("EPUBCheck reported errors")


# --------------------------------------------------------------------- PDF ----
def build_pdf(md_files) -> Path:
    print("PDF: converting text …", flush=True)
    parts = []
    for name, md in md_files:
        parts.append(md)
        if name.startswith("002"):
            parts.append("```{=latex}\n\\Inhaltsverzeichnis\n\\mainmatter\n```")
    body = pandoc("\n\n".join(parts), "latex-smart")
    tex = WORK / "latex"
    tex.mkdir(parents=True, exist_ok=True)
    (tex / "body.tex").write_text(body, encoding="utf-8")
    imp = pandoc(impressum_md("am Rand; ein senkrechter Strich im Text bezeichnet die Stelle des Umbruchs"),
                 "latex-smart")
    (tex / "impressum.tex").write_text(imp, encoding="utf-8")

    env = fontconfig_env()
    cover_svg = (ASSETS / "cover.svg").read_text(encoding="utf-8")
    h = 600 * 235 / 155
    cover_svg = re.sub(r'width="600" height="900" viewBox="0 0 600 900"',
                       f'width="155mm" height="235mm" viewBox="0 {(900 - h) / 2:.2f} 600 {h:.2f}"', cover_svg)
    (tex / "cover.svg").write_text(cover_svg, encoding="utf-8")
    run(["rsvg-convert", "-f", "pdf", "-o", str(tex / "cover.pdf"), str(tex / "cover.svg")], env=env)
    run(["rsvg-convert", "-f", "pdf", "-o", str(tex / "titelblatt.pdf"), str(ASSETS / "titelblatt.svg")], env=env)

    pre = (ASSETS / "preamble.tex").read_text(encoding="utf-8")
    pre = pre.replace("@@FONTDIR@@", FONTS.as_posix()).replace("@@DATUM@@", today_de(dt.date.today()))
    main = pre + r"""
\begin{document}
\frontmatter
\includepdf[pages=1,pagecommand={\thispagestyle{empty}}]{cover.pdf}
\cleardoublepage
\includepdf[pages=1,pagecommand={\thispagestyle{empty}}]{titelblatt.pdf}
\thispagestyle{empty}
{\footnotesize\setlength{\parindent}{0pt}\setlength{\parskip}{.55\baselineskip}\raggedright
\vspace*{\fill}
\input{impressum}
\par}
\clearpage
\input{body}
\end{document}
"""
    shutil.copy(ASSETS / "actualtext.lua", tex / "actualtext.lua")
    (tex / "main.tex").write_text(main, encoding="utf-8")
    for i, mode in enumerate(["-draftmode", "-draftmode", None]):
        print(f"PDF: lualatex run {i + 1}/3 …", flush=True)
        cmd = ["lualatex", "-interaction=nonstopmode", "-halt-on-error"] + ([mode] if mode else []) + ["main.tex"]
        r = subprocess.run(cmd, cwd=tex, capture_output=True, text=True)
        if r.returncode != 0:
            log = (tex / "main.log").read_text(encoding="utf-8", errors="replace")
            sys.stderr.write(log[-6000:])
            raise SystemExit("lualatex failed")
    pdf = DIST / f"{NAME}.pdf"
    shutil.copy(tex / "main.pdf", pdf)
    log = (tex / "main.log").read_text(encoding="utf-8", errors="replace")
    over = len(re.findall(r"^Overfull \\hbox", log, flags=re.M))
    pages = re.search(r"Output written on main\.pdf \((\d+) pages", log)
    print(f"PDF: {pdf} ({pdf.stat().st_size // 1024} KB, {pages.group(1) if pages else '?'} pages, "
          f"{over} overfull lines)")
    return pdf


# --------------------------------------------------------------------- WEB ----
SITE_URL = "https://mkelc.github.io/hartmann-ethik-1926/"
PAGEFIND = "pagefind@1.6.0"

PAGE = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="book">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{site}assets/umschlag.png">
<meta property="og:url" content="{site}{href}">
<link rel="canonical" href="{site}{href}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/edition.css">
<link rel="stylesheet" href="assets/web.css">
{head}<script src="assets/web.js" defer></script>
</head>
<body>
<a class="skip" href="#text">Zum Text</a>
<header class="kopf">
<a class="marke" href="index.html"><span class="marke-autor">Hartmann ·</span> <span class="marke-titel">Ethik</span></a>
<nav class="werkzeuge" aria-label="Werkzeuge">
<a href="inhalt.html">Inhalt</a>{search_link}
<form class="seite-form" action="seite.html" method="get" role="search" aria-label="Seite der Erstausgabe aufschlagen">
<label for="seite-eingabe">S.</label><input id="seite-eingabe" name="s" inputmode="numeric" autocomplete="off" title="Seite der Erstausgabe von 1926"><button type="submit" aria-label="Seite aufschlagen">→</button>
</form>
</nav>
</header>
{nav_top}<main id="text"{main_attrs}>
{content}
</main>
{nav_bottom}<footer class="fuss">
<p>Nicolai Hartmann: <i>Ethik</i>, nach der Erstausgabe Berlin und Leipzig 1926. Freie Edition, CC0. <a href="impressum.html">Impressum</a> · <a href="{repo}">Quelltext und Fehlermeldungen</a></p>
</footer>
</body>
</html>
"""

WEB_ROLES = {"vorwort": "doc-preface", "einleitung": "doc-introduction"}


def web_fragment(frag: str) -> str:
    """EPUB fragment → HTML: drop epub:type, give page markers a readable label."""
    frag = re.sub(r'\s+epub:type="[^"]*"', "", frag)
    frag = frag.replace(' xml:lang="en"', "")
    return re.sub(r'<span class="pb" role="doc-pagebreak" id="s([0-9IVXL]+)" aria-label="[^"]*">',
                  r'<span class="pb" role="doc-pagebreak" id="s\1" aria-label="Seite \1" title="Seite \1 der Erstausgabe">',
                  frag)


def size_de(n: int) -> str:
    return f"{n / 1048576:.1f}".replace(".", ",") + " MB"


def build_html(md_files, headings, search: bool) -> Path:
    names, frags, unit_title, page_ids = convert_units(md_files, headings)
    print("Web: writing the reading edition …", flush=True)
    out = DIST / "html"
    if out.exists():
        shutil.rmtree(out)
    (out / "assets").mkdir(parents=True)
    (out / "fonts").mkdir()
    for f in ("EBGaramond12-Regular.woff2", "EBGaramond12-Italic.woff2"):
        shutil.copy(FONTS / f, out / "fonts" / f)
    css = (ASSETS / "edition.css").read_text(encoding="utf-8")
    css = re.sub(r"url\(\.\./fonts/(EBGaramond12-\w+)\.otf\)", r'url(../fonts/\1.woff2) format("woff2")', css)
    (out / "assets" / "edition.css").write_text(css, encoding="utf-8")
    for f in ("web.css", "web.js"):
        shutil.copy(ASSETS / f, out / "assets" / f)
    shutil.copy(ASSETS / "favicon.svg", out / "favicon.svg")
    run(["rsvg-convert", "-w", "600", "-h", "900", "-o", str(out / "assets" / "umschlag.png"),
         str(ASSETS / "cover.svg")], env=fontconfig_env())
    downloads = []
    for ext in ("epub", "pdf"):
        f = DIST / f"{NAME}.{ext}"
        if f.exists():
            shutil.copy(f, out / f.name)
            downloads.append((f.name, ext.upper(), f.stat().st_size))

    titles = dict(unit_title, inhalt="Inhalt", impressum="Impressum", seite="Seite aufschlagen",
                  suche="Suche", index="Ethik")
    order = ["titelblatt-1926", "vorwort", "inhalt", "einleitung"] + [u for u in names if u.startswith("kap-")]
    missing = set(names) - set(order)
    if missing:
        raise SystemExit(f"web: units without a place in the reading order: {sorted(missing)}")

    def short(u):
        if u.startswith("kap-"):
            return f"{int(u[4:])}. Kapitel"
        return {"titelblatt-1926": "Titelblatt 1926"}.get(u, titles[u])

    def blaettern(u, where):
        i = order.index(u)
        prev = order[i - 1] if i > 0 else None
        nxt = order[i + 1] if i + 1 < len(order) else None
        parts = []
        if prev:
            parts.append(f'<a class="zurueck" rel="prev" href="{prev}.html" title="{html.escape(titles[prev])}">'
                         f'← {html.escape(short(prev))}</a>')
        if nxt:
            parts.append(f'<a class="weiter" rel="next" href="{nxt}.html" title="{html.escape(titles[nxt])}">'
                         f'{html.escape(short(nxt))} →</a>')
        cls = "blaettern" + (" blaettern-unten" if where == "unten" else "")
        return f'<nav class="{cls}" aria-label="Blättern ({where})">{"".join(parts)}</nav>\n'

    def page(name, title, content, desc=None, head="", main_attrs="", nav=False):
        full = "Nicolai Hartmann: Ethik (1926)" if name == "index" else f"{title} – Nicolai Hartmann: Ethik (1926)"
        if nav:
            i = order.index(name)
            if i > 0:
                head += f'<link rel="prev" href="{order[i - 1]}.html">\n'
            if i + 1 < len(order):
                head += f'<link rel="next" href="{order[i + 1]}.html">\n'
        doc = PAGE.format(
            title=html.escape(full), og_title=html.escape(full), site=SITE_URL,
            href="" if name == "index" else f"{name}.html",
            desc=html.escape(desc or f"{title}. Aus Nicolai Hartmanns Ethik (1926), freie Edition mit der "
                                     "Seitenzählung der Erstausgabe."),
            head=head, main_attrs=main_attrs, content=content, repo=REPO_URL,
            search_link='\n<a href="suche.html">Suche</a>' if search else "",
            nav_top=blaettern(name, "oben") if nav else "",
            nav_bottom=blaettern(name, "unten") if nav else "")
        (out / f"{name}.html").write_text(doc, encoding="utf-8")

    # the text
    for u, frag in zip(names, frags):
        first = re.search(r'<h\d id="([^"]+)"', frag)
        role = WEB_ROLES.get(u, "" if u == "titelblatt-1926" else "doc-chapter")
        attrs = (f' role="{role}"' if role else "") + (f' aria-labelledby="{first.group(1)}"' if first and role else "")
        head = f'<meta data-pagefind-meta="title[content]" content="{html.escape(titles[u])}">\n'
        page(u, titles[u], f'<section class="unit"{attrs}>\n{web_fragment(frag)}</section>',
             head=head, main_attrs=" data-pagefind-body", nav=True)

    # contents
    toc = visible_toc(toc_tree(headings)).replace(".xhtml#", ".html#")
    page("inhalt", "Inhalt", toc, desc="Inhalt von Nicolai Hartmanns Ethik (1926), mit den Seiten der Erstausgabe.",
         nav=True)

    # colophon
    imp = pandoc(impressum_md("hier in eckigen Klammern im Text; ein Klick auf eine Seitenzahl setzt einen "
                              "zitierbaren Link auf die Stelle, und über „S.“ oben lässt sich jede Seite "
                              "aufschlagen"), "html5")
    imp = imp.replace("das Titelblatt von 1926 folgt nach diesem Impressum.",
                      'das Titelblatt von 1926 steht vor dem <a href="vorwort.html">Vorwort</a>.')
    page("impressum", "Impressum", '<section class="impressum" role="doc-colophon" aria-label="Impressum">\n'
         + imp + "</section>")

    # start page
    files = " · ".join(f'<a href="{n}" download>{label}</a> ({size_de(size)})' for n, label, size in downloads)
    rev = git_rev()
    start = f"""<div class="start-raster">
<img class="umschlag" src="assets/umschlag.png" width="600" height="900" alt="Umschlag: Nicolai Hartmann, Ethik. Nach der Erstausgabe 1926. Freie Edition.">
<div class="start-text">
<p class="ts-autor">Nicolai Hartmann</p>
<h1 class="ts-titel">Ethik</h1>
<p class="ts-unter">Nach der Erstausgabe Berlin und Leipzig 1926</p>
<p>Freie, KI-gestützte Edition: der vollständige Text mit der Seitenzählung der Erstausgabe, Fußnoten und
einem Inhaltsverzeichnis bis zu den Unterabschnitten.</p>
<p class="knoepfe"><a class="knopf knopf-haupt" href="vorwort.html">Lesen</a> <a class="knopf" href="inhalt.html">Inhalt</a>{' <a class="knopf" href="suche.html">Suche</a>' if search else ''}</p>
{f'<p>Herunterladen: {files}</p>' if files else ''}
<p class="stand">Der Text ist einmal vollständig Wort für Wort gegen den Scan der Erstausgabe korrigiert; eine
zweite, unabhängige Prüfung steht aus. Fehler bitte als <a href="{REPO_URL}/issues">Issue</a> melden.
Fassung vom {today_de(dt.date.today())}, Quellstand {rev}. <a href="impressum.html">Impressum</a></p>
</div>
</div>"""
    page("index", "Ethik", start, main_attrs=' class="start"',
         desc="Nicolai Hartmanns Ethik (1926) als freie Leseausgabe: vollständiger Text mit der Seitenzählung "
              "der Erstausgabe, Fußnoten, verlinktem Inhalt, dazu EPUB und PDF.")

    # page jump: seite.html?s=123 opens page 123 of the 1926 printing
    seiten = json.dumps({p: u for p, u in page_ids}, separators=(",", ":"))
    jump = f"""<h1>Seite der Erstausgabe aufschlagen</h1>
<p id="seite-meldung">Die Erstausgabe von 1926 hat die Seiten III–VII (Titelblatt und Vorwort) und 1–746. Gib oben
bei „S.“ eine Seitenzahl ein. Links der Form <code>seite.html?s=123</code> führen direkt zu einer Seite und eignen
sich zum Zitieren.</p>
<script>
(function () {{
  var seiten = {seiten};
  var q = new URLSearchParams(location.search).get('s');
  if (q === null) return;
  var s = q.replace(/[^0-9IVXLivxl]/g, '').toUpperCase();
  if (seiten[s]) {{ location.replace(seiten[s] + '.html#s' + s); return; }}
  document.getElementById('seite-meldung').textContent = 'Eine Seite \u201e' + q + '\u201c hat die Erstausgabe nicht. '
    + 'Sie hat die Seiten III\u2013VII und 1\u2013746.';
}})();
</script>"""
    page("seite", "Seite aufschlagen", jump, main_attrs=' class="seite"')

    if search:
        page("suche", "Suche", """<h1>Suche im Text</h1>
<div id="suchfeld"></div>
<noscript><p>Die Suche braucht JavaScript.</p></noscript>
<script src="pagefind/pagefind-ui.js"></script>
<script>
window.addEventListener('DOMContentLoaded', function () {
  var ui = new PagefindUI({ element: '#suchfeld', showSubResults: true, showImages: false, autofocus: true,
                           baseUrl: new URL('.', location.href).pathname });
  var q = new URLSearchParams(location.search).get('q');
  if (q) ui.triggerSearch(q);
});
</script>""", head='<link rel="stylesheet" href="pagefind/pagefind-ui.css">\n', main_attrs=' class="suche"')

    page("404", "Nicht gefunden", '<h1>Diese Seite gibt es nicht</h1>\n<p>Weiter zum <a href="inhalt.html">Inhalt</a> '
         'oder zur <a href="index.html">Startseite</a>.</p>', head='<base href="/hartmann-ethik-1926/">\n',
         main_attrs=' class="fehlt"')

    pages = ["index", "inhalt"] + order[:2] + order[3:] + ["impressum"]
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{SITE_URL}{'' if n == 'index' else n + '.html'}</loc></url>\n" for n in pages)
        + "</urlset>\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")

    if search:
        print("Web: building the search index (Pagefind) …", flush=True)
        r = subprocess.run(["npx", "--yes", PAGEFIND, "--site", str(out)], capture_output=True, text=True)
        if r.returncode != 0:
            sys.stderr.write(r.stdout[-3000:] + r.stderr[-3000:])
            raise SystemExit("pagefind failed")
        m = re.search(r"Indexed (\d+) pages?", r.stdout)
        print(f"Web: search index over {m.group(1) if m else '?'} pages")
    n = len(list(out.glob("*.html")))
    print(f"Web: {out} ({n} pages{', ' + ', '.join(l for _, l, _ in downloads) + ' included' if downloads else ''})")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--epub", action="store_true")
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--html", action="store_true", help="web reading edition in dist/html")
    ap.add_argument("--check", action="store_true", help="validate the EPUB with EPUBCheck")
    ap.add_argument("--no-search", action="store_true", help="web edition without the Pagefind search")
    a = ap.parse_args()
    every = not (a.epub or a.pdf or a.html)
    md_files, headings = load()
    print(f"{len(md_files)} source files, {len(headings)} headings")
    if a.epub or every:
        build_epub(md_files, headings, a.check)
    if a.pdf or every:
        build_pdf(md_files)
    if a.html or every:
        search = not a.no_search and shutil.which("npx") is not None
        if not search and not a.no_search:
            print("Web: npx not found, building without search")
        build_html(md_files, headings, search)


if __name__ == "__main__":
    main()
