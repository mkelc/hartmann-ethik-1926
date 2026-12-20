#!/usr/bin/env python3
"""Second-pass quality control: find places in text/ that may be mistranscribed.

    python3 build/qc_scan.py --pages 76-100            # report to dist/qc/qc-076-100.md (+ .json)
    python3 build/qc_scan.py --pages 76-100 --strips   # also cut the scan lines of the candidates
    python3 build/qc_scan.py --pages 76-100 --look "82:Ordnung Rechtsverhältnis"   # a place found by reading
    python3 build/qc_scan.py --pages 76-100 --sample   # the page to collate in full (fixed per range)

The scan works on the produced text itself; nothing is read on the page images.
It only says WHERE to look. Every candidate is then checked on the scan by the
reviewer, and only what the image shows may change the text.

Candidate classes
  diff     the text differs from the scan's embedded OCR layer and the OCR word is
           itself a word of this book: either the OCR misread or the proofreader did
  case     text and OCR differ only in capitalisation (Sein / sein)
  rare     the text word occurs once or twice in the whole book and the OCR disagrees,
           or a much more frequent word is one Fraktur confusion away
  gap      words of the OCR layer missing from the text, or words of the text that the
           OCR does not have (dropped or doubled lines)
  context  a frequent word in a neighbourhood where its Fraktur look-alike is the
           usual one (aus Kosten / auf Kosten)
  antiqua  a word that the book otherwise sets in Antiqua stands outside an Antiqua span
           here, or the other way round (in infinitum / Apriori)
  markup   unbalanced emphasis, quotation marks or brackets, doubled words, stray
           spaces, leftover line-end hyphens, mixed scripts
"""
from __future__ import annotations

import argparse
import collections
import difflib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "text"
SCAN = ROOT / "scan" / "hartmann-ethik-1926-google-scan.pdf"
OUT = ROOT / "dist" / "qc"
PDF_OFFSET = 18  # printed page N = PDF page N + 18

WORD = re.compile(r"[^\W\d_]+(?:[’'][^\W\d_]+)?|\d+", re.UNICODE)

# Fraktur look-alikes (lower case, after resolving ſ): pairs that the OCR and a
# reader confuse. Used to find a frequent neighbour of a rare word and for the
# context check.
CONFUSIONS = [
    ("f", "s"), ("n", "u"), ("c", "e"), ("r", "x"), ("b", "v"), ("b", "d"), ("h", "b"),
    ("k", "l"), ("k", "t"), ("t", "l"), ("i", "l"), ("m", "in"), ("m", "ni"), ("rn", "m"),
    ("tz", "h"), ("tz", "g"), ("tz", "ß"), ("tz", "z"), ("ck", "d"), ("ck", "ct"),
    ("ch", "ck"), ("v", "o"), ("a", "o"), ("ä", "a"), ("ö", "o"), ("ü", "u"), ("ü", "ii"),
    ("e", "o"), ("r", "t"), ("g", "q"), ("y", "h"), ("ss", "ß"), ("d", "o"), ("w", "m"),
    ("I", "J"), ("B", "V"), ("K", "R"), ("N", "R"), ("G", "S"), ("C", "E"), ("O", "D"),
    ("A", "U"), ("Z", "S"), ("H", "K"), ("T", "L"), ("W", "M"),
]


# ------------------------------------------------------------------ text ----
def strip_markup(s: str) -> str:
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    s = re.sub(r"\[\^p\w+\]", " ", s)                 # footnote references
    s = re.sub(r"\{ed\.:[^}]*\}", " ", s)             # editorial notes
    s = re.sub(r"\]\{\.[a-z]+\}", "", s)              # close of [..]{.antiqua}
    s = re.sub(r"\{[#.][^}]*\}", " ", s)
    s = re.sub(r":::.*", " ", s)
    return s.replace("[", "").replace("*", "").replace("^", "")


def load_pages() -> dict[str, dict]:
    """page label -> {'body': str, 'notes': [str], 'raw': [(file, line_no, text)]}"""
    pages: dict[str, dict] = collections.OrderedDict()
    cur = None
    notes: list[tuple[str, str]] = []
    for f in sorted(TEXT.glob("*.md")):
        for no, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            m = re.match(r"\[\^p(\w+?)n\d+\]:\s*(.*)", line)
            if m:
                notes.append((m.group(1), m.group(2)))
                if m.group(1) in pages:
                    pages[m.group(1)]["raw"].append((f.name, no, line))
                continue
            parts = re.split(r"\{p\. ([0-9IVXL]+)\}", line)
            for i, part in enumerate(parts):
                if i % 2:
                    cur = part
                    pages.setdefault(cur, {"body": "", "notes": [], "raw": []})
                elif cur is not None and part.strip():
                    pages[cur]["body"] += part + "\n"
                    pages[cur]["raw"].append((f.name, no, part))
    for page, note in notes:
        if page in pages:
            pages[page]["notes"].append(note)
    return pages


def tokens(s: str) -> list[str]:
    s = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]", " ", s)                # edition numbers of cited books
    return WORD.findall(unicodedata.normalize("NFC", strip_markup(s)))


# ------------------------------------------------------------------- OCR ----
def ocr_words(printed: int) -> list[dict]:
    """Words of the scan's OCR layer with their boxes, line-end hyphens joined."""
    pdf = printed + PDF_OFFSET
    xml = subprocess.run(["pdftotext", "-bbox", "-f", str(pdf), "-l", str(pdf), str(SCAN), "-"],
                         capture_output=True, text=True, check=True).stdout
    size = re.search(r'<page width="([\d.]+)" height="([\d.]+)"', xml)
    words = []
    for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', xml):
        x0, y0, x1, y1 = map(float, m.groups()[:4])
        t = (m.group(5).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
             .replace("&quot;", '"').replace("&apos;", "'").replace("ſ", "s"))
        if y0 < 50:
            continue                                      # running head with the page number
        words.append({"t": t, "box": [x0, y0, x1, y1]})
    out = []
    i = 0
    while i < len(words):
        w = words[i]
        nxt = words[i + 1] if i + 1 < len(words) else None
        # line-end hyphen: next word starts further left and lower, lower-case start
        if (nxt and re.search(r"[^\W\d_]-$", w["t"]) and nxt["box"][1] > w["box"][1] + 3
                and nxt["t"][:1].islower()):
            out.append({"t": w["t"][:-1] + nxt["t"], "box": w["box"], "box2": nxt["box"]})
            i += 2
            continue
        out.append(w)
        i += 1
    res = []
    for w in out:
        for t in WORD.findall(unicodedata.normalize("NFC", w["t"])):
            res.append({"t": t, "box": w["box"], "box2": w.get("box2"),
                        "page": [float(size.group(1)), float(size.group(2))]})
    return res


# ------------------------------------------------------------ vocabulary ----
def build_vocab(pages):
    freq = collections.Counter()
    lower = collections.Counter()
    bigr = collections.Counter()
    for p in pages.values():
        for chunk in [p["body"]] + p["notes"]:
            toks = tokens(chunk)
            freq.update(toks)
            lower.update(t.lower() for t in toks)
            bigr.update(zip((t.lower() for t in toks), (t.lower() for t in toks[1:])))
    return freq, lower, bigr


ANTIQUA_SPAN = re.compile(r"\[([^\]\[]*)\]\{\.antiqua\}")


def antiqua_stats(pages):
    """How often each word stands inside / outside an Antiqua span in the whole book."""
    inside, outside = collections.Counter(), collections.Counter()
    for p in pages.values():
        for _, _, raw in p["raw"]:
            for m in ANTIQUA_SPAN.finditer(raw):
                inside.update(w.lower() for w in WORD.findall(m.group(1)))
            outside.update(w.lower() for w in tokens(ANTIQUA_SPAN.sub(" ", raw)))
    return inside, outside


def neighbours(word: str) -> set[str]:
    """Words one Fraktur confusion away (case kept)."""
    res = set()
    for a, b in CONFUSIONS:
        for x, y in ((a, b), (b, a)):
            start = 0
            while True:
                k = word.find(x, start)
                if k < 0:
                    break
                res.add(word[:k] + y + word[k + len(x):])
                start = k + 1
    res.discard(word)
    return res


OCR_PROFILE = [("d", "ck"), ("đ", "ck"), ("ď", "ck"), ("ct", "ck"), ("c", "ck"), ("z", "tz"), ("s", "tz"),
               ("ß", "tz"), ("k", "tz"), ("g", "tz"), ("h", "tz"), ("b", "tz"), ("y", "tz"), ("v", "tz"),
               ("f", "s"), ("s", "f"), ("J", "I"), ("l", "ll")]


def explained(ocr: str, text: str) -> bool:
    """The OCR word turns into the text word by one error of the known OCR profile
    (guidelines, section 5): ck read as d, tz read as z/ß/k/g/h …"""
    for a, b in OCR_PROFILE:
        start = 0
        while True:
            k = ocr.find(a, start)
            if k < 0:
                break
            if ocr[:k] + b + ocr[k + len(a):] == text:
                return True
            start = k + 1
    return False


def decomposable(word: str, lower: collections.Counter) -> bool:
    """A German compound of two frequent parts of this book (Wert + gefühl)."""
    w = word.lower()
    for k in range(3, len(w) - 2):
        a, b = w[:k], w[k:]
        for aa in (a, a[:-1] if a.endswith("s") else None):
            if aa and lower[aa] >= 3 and lower[b] >= 3:
                return True
    return False


# ------------------------------------------------------------------ scan ----
def ctx(toks: list[str], i: int, j: int, n: int = 5) -> str:
    return " ".join(toks[max(0, i - n):i]) + " ⟦" + " ".join(toks[i:j]) + "⟧ " + " ".join(toks[j:j + n])


def scan_page(page: str, pages, freq, lower, bigr, anti=None) -> list[dict]:
    cands: list[dict] = []
    p = pages[page]
    toks = tokens(p["body"]) + [t for n in p["notes"] for t in tokens(n)]

    def add(kind, i, j, **kw):
        cands.append({"page": page, "kind": kind, "text": " ".join(toks[i:j]), "context": ctx(toks, i, j), **kw})

    boxes: dict[int, dict] = {}                           # text token index -> OCR word
    # --- against the OCR layer
    if page.isdigit():
        ocr = ocr_words(int(page))
        otoks = [w["t"] for w in ocr]
        sm = difflib.SequenceMatcher(a=otoks, b=toks, autojunk=False)
        for op, a0, a1, b0, b1 in sm.get_opcodes():
            if op == "equal":
                for k in range(a1 - a0):
                    boxes[b0 + k] = ocr[a0 + k]
                continue
            o, t = otoks[a0:a1], toks[b0:b1]
            box = ocr[a0]["box"] if a0 < len(ocr) else (ocr[-1]["box"] if ocr else None)
            info = {"ocr": " ".join(o), "box": box,
                    "box2": ocr[a0].get("box2") if a0 < len(ocr) else None}
            if not t and (all(w.isdigit() for w in o) or re.fullmatch(r"\w?artmann Ethik \d+", " ".join(o))):
                continue                                  # footnote digits, sheet signatures
            if "".join(o) == "".join(t):
                continue                                  # only the word division differs
            if op == "replace" and len(o) == len(t):
                for k, (ow, tw) in enumerate(zip(o, t)):
                    if ow == tw:
                        continue
                    b = ocr[a0 + k]
                    inf = {"ocr": ow, "box": b["box"], "box2": b.get("box2")}
                    if ow.lower() == tw.lower():
                        add("case", b0 + k, b0 + k + 1, **inf)
                    elif freq[ow] >= 2 or lower[ow.lower()] >= 3:
                        add("diff", b0 + k, b0 + k + 1, **inf)
                    elif freq[tw] <= 2 and not decomposable(tw, lower) and not explained(ow, tw):
                        add("rare", b0 + k, b0 + k + 1, **inf)
                continue
            # uneven replace, insert, delete
            plain_o = [w for w in o if len(w) > 1 or w.isdigit()]
            if op == "delete":
                if all(len(w) <= 2 and not (lower[w.lower()] >= 20) for w in o):
                    continue                              # specks, footnote digits, sheet marks
                if box and (box[1] < 50) and a0 < 14:
                    continue
            if op == "insert" and all(w.isdigit() for w in t):
                continue
            # joined / split words that are otherwise identical
            if "".join(o).lower().replace("-", "") == "".join(t).lower().replace("-", ""):
                continue
            # the OCR is garbage and the text reads a frequent word in its place
            if (op == "replace" and all(freq[w] >= 3 for w in t)
                    and not any(freq[w] >= 2 for w in plain_o) and abs(len(o) - len(t)) <= 1
                    and abs(len("".join(o)) - len("".join(t))) <= 3):
                continue
            add("gap", b0, b1, **info)

    # a phrase that the OCR layer has a few words earlier or later (it reads spaced
    # lines out of order) shows up as one deletion and one insertion: drop both
    moved = {c["text"] for c in cands if c["kind"] == "gap" and c["text"]} & \
            {c.get("ocr") for c in cands if c["kind"] == "gap" and not c["text"]}
    cands[:] = [c for c in cands if not (c["kind"] == "gap" and (c["text"] in moved or (not c["text"] and c.get("ocr") in moved)))]

    def where(i):
        w = boxes.get(i)
        return {"box": w["box"], "box2": w.get("box2")} if w else {}

    # --- rare words with a frequent Fraktur neighbour; context of look-alikes
    seen = {(c["kind"], c["text"]) for c in cands}
    for i, t in enumerate(toks):
        if t.isdigit() or len(t) < 3:
            continue
        if freq[t] <= 2 and lower[t.lower()] <= 2:
            best = max(((freq[n], n) for n in neighbours(t)), default=(0, ""))
            if best[0] >= 5 and ("rare", t) not in seen and ("diff", t) not in seen:
                add("rare", i, i + 1, neighbour=f"{best[1]} ({best[0]}×)", **where(i))
                seen.add(("rare", t))
        elif lower[t.lower()] >= 3:
            tl = t.lower()
            prev = toks[i - 1].lower() if i else ""
            nxt = toks[i + 1].lower() if i + 1 < len(toks) else ""
            for n in neighbours(tl):
                if lower[n] < 5:
                    continue
                mine = bigr[(prev, tl)] + bigr[(tl, nxt)]
                theirs = bigr[(prev, n)] + bigr[(n, nxt)]
                if mine <= 2 and theirs >= 8 and theirs >= 6 * mine:
                    add("context", i, i + 1, neighbour=f"{n}: {theirs}× in this neighbourhood, {t}: {mine}×", **where(i))
                    break

    # --- markup and typography, on the raw lines
    for fname, no, raw in p["raw"]:
        where = f"{fname}:{no}"

        def flag(msg, snippet):
            cands.append({"page": page, "kind": "markup", "text": msg, "context": snippet.strip()[:160], "where": where})

        body = re.sub(r"^\[\^p\w+\]:\s*", "", raw)
        if anti:
            inside, outside = anti
            for w in tokens(ANTIQUA_SPAN.sub(" ", body)):
                wl = w.lower()
                if len(wl) >= 4 and not wl.isdigit() and inside[wl] >= 1 and outside[wl] <= max(2, inside[wl]):
                    cands.append({"page": page, "kind": "antiqua", "text": w, "where": where,
                                  "context": f"outside a span here; {inside[wl]}× inside, {outside[wl]}× outside in the book"})
            for m in ANTIQUA_SPAN.finditer(body):
                for w in WORD.findall(m.group(1)):
                    wl = w.lower()
                    if len(wl) >= 4 and inside[wl] <= 2 and outside[wl] >= 5 * inside[wl]:
                        cands.append({"page": page, "kind": "antiqua", "text": w, "where": where,
                                      "context": f"inside a span here; {inside[wl]}× inside, {outside[wl]}× outside in the book"})
        if body.lstrip().startswith("#") or body.strip() in ("⁂", "---"):
            continue
        if body.count("*") % 2:
            flag("odd number of * (emphasis not closed on this page part)", body[-120:])
        for a, b in (("(", ")"), ("„", "“")):
            if body.count(a) != body.count(b):
                flag(f"unbalanced {a}{b}: {body.count(a)} / {body.count(b)}", body[:140])
        for m in re.finditer(r"\b([^\W\d_]{2,}) \1\b", body):
            flag("doubled word", body[max(0, m.start() - 40):m.end() + 40])
        for m in re.finditer(r" [,.;:!?](?!\.)|[,;:!?][^\W\d_]|  +|\w\*\w|\* \*|[a-zäöüß]\.[A-ZÄÖÜ][a-zäöüß]", body):
            flag(f"spacing or punctuation: {m.group()!r}", body[max(0, m.start() - 40):m.end() + 40])
        for m in re.finditer(r"[^\W\d_]{2,}- (?!und\b|oder\b|bzw\b|noch\b|als\b|wie\b|resp\b|sondern\b|aber\b)[a-zäöü]{2,}", body):
            if not re.search(r"\{p\. ", raw[max(0, m.start() - 2):m.end() + 12]):
                flag("leftover line-end hyphen?", body[max(0, m.start() - 30):m.end() + 30])
        for m in re.finditer(r"[^\W\d_]+", strip_markup(body)):
            w = m.group()
            scripts = {unicodedata.name(c, "X").split()[0] for c in w}
            if len(scripts & {"LATIN", "GREEK", "CYRILLIC"}) > 1:
                flag("mixed scripts in one word", w)
            if re.search(r"[a-zäöüß][A-ZÄÖÜ]", w):
                flag("capital inside a word", w)
        # a Latin preposition left outside the Antiqua span of its phrase (in [abstracto])
        for m in re.finditer(r"\b(?:in|ad|per|de|ex|sub|pro|cum) \[[a-z][a-z ]+\]\{\.antiqua\}", body):
            flag("Latin preposition before an Antiqua span", body[max(0, m.start() - 20):m.end() + 10])
        # section letters in chapter references are set in Antiqua in the print
        for m in re.finditer(r"Kap\. ?\d+\.? ?(?:[a-z]\.[ ,—–-]*(?:und )?)+", body):
            flag("section letter of a chapter reference without Antiqua span", body[max(0, m.start() - 20):m.end() + 10])
        for m in re.finditer(r"[.!?] [a-zäöü][a-zäöüß]+", body):
            before = body[max(0, m.start() - 12):m.start() + 1]
            if not re.search(r"(\b[A-Za-zäöü]{1,4}|\d|\.\.|\})\.$|[!?]$", before):
                flag("lower case after a full stop", body[max(0, m.start() - 40):m.end() + 30])
    return cands


# ---------------------------------------------------------------- strips ----
def strips(cands: list[dict], stem: str, dpi: int = 200, per_sheet: int = 14) -> list[Path]:
    """Cut the scan line of every located candidate; number them as in the report."""
    from PIL import Image, ImageDraw
    cache = {}
    rows = []
    for c in cands:
        if not c.get("box") or not c["page"].isdigit():
            continue
        pg = int(c["page"])
        if pg not in cache:
            png = OUT / f"_p{pg}.png"
            subprocess.run(["pdftoppm", "-png", "-gray", "-r", str(dpi), "-f", str(pg + PDF_OFFSET),
                            "-l", str(pg + PDF_OFFSET), "-singlefile", str(SCAN), str(png.with_suffix(""))], check=True)
            cache[pg] = Image.open(png).convert("L")
        im = cache[pg]
        s = dpi / 72.0
        for box in (c["box"], c.get("box2")):
            if not box:
                continue
            x0, y0, x1, y1 = [v * s for v in box]
            top, bot = max(0, int(y0 - 14)), min(im.height, int(y1 + 16))
            crop = im.crop((0, top, im.width, bot)).convert("RGB")
            d = ImageDraw.Draw(crop)
            d.line([(x0, crop.height - 3), (x1, crop.height - 3)], fill=(200, 0, 0), width=3)
            rows.append((c["n"], crop))
    sheets = []
    for k in range(0, len(rows), per_sheet):
        part = rows[k:k + per_sheet]
        w = max(r[1].width for r in part) + 70
        h = sum(r[1].height + 6 for r in part)
        sheet = Image.new("RGB", (w, h), (255, 255, 255))
        d = ImageDraw.Draw(sheet)
        y = 0
        for n, crop in part:
            d.text((4, y + crop.height // 2 - 6), f"#{n}", fill=(200, 0, 0))
            sheet.paste(crop, (70, y))
            y += crop.height + 6
        path = OUT / f"{stem}-strips-{k // per_sheet + 1:02d}.png"
        sheet.save(path)
        sheets.append(path)
    for f in OUT.glob("_p*.png"):
        f.unlink()
    return sheets


def locate(pages, page: str, phrase: str) -> list[dict]:
    """Boxes of a phrase of the text on its page (for places found by reading)."""
    p = pages[page]
    toks = tokens(p["body"]) + [t for n in p["notes"] for t in tokens(n)]
    want = tokens(phrase)
    ocr = ocr_words(int(page))
    sm = difflib.SequenceMatcher(a=[w["t"] for w in ocr], b=toks, autojunk=False)
    pos = {}
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        for k in range(b1 - b0):
            pos[b0 + k] = ocr[min(a0 + (k if op == "equal" else 0), len(ocr) - 1)] if ocr else None
    res = []
    for i in range(len(toks) - len(want) + 1):
        if toks[i:i + len(want)] == want and pos.get(i):
            w = pos[i]
            res.append({"page": page, "kind": "read", "text": phrase, "context": ctx(toks, i, i + len(want)),
                        "box": w["box"], "box2": w.get("box2")})
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pages", required=True, help="printed pages, e.g. 76-100")
    ap.add_argument("--strips", action="store_true", help="cut the scan lines of the candidates into sheets")
    ap.add_argument("--kinds", default="diff,case,rare,gap,context,antiqua,markup")
    ap.add_argument("--look", action="append", default=[], metavar="PAGE:PHRASE",
                    help="cut the scan line of a phrase found by reading (repeatable); no scan report")
    ap.add_argument("--sample", action="store_true",
                    help="name the one page of the range that is collated word by word (calibration)")
    a = ap.parse_args()
    lo, hi = (int(x) for x in a.pages.split("-"))
    if a.sample:
        import random
        print(random.Random(f"qc-{lo}-{hi}").randint(lo, hi))
        return
    pages = load_pages()
    if a.look:
        found = []
        for spec in a.look:
            pg, phrase = spec.split(":", 1)
            hits = locate(pages, pg, phrase)
            if not hits:
                print(f"not found on p. {pg}: {phrase}", file=sys.stderr)
            found += hits
        for n, c in enumerate(found, 1):
            c["n"] = n
            print(f"#{n} p. {c['page']} {c['context']}")
        OUT.mkdir(parents=True, exist_ok=True)
        for sh in strips(found, f"look-{lo:03d}-{hi:03d}"):
            print(sh)
        return
    freq, lower, bigr = build_vocab(pages)
    anti = antiqua_stats(pages)
    kinds = set(a.kinds.split(","))
    cands = []
    for pg in range(lo, hi + 1):
        if str(pg) not in pages:
            print(f"page {pg} has no marker in text/", file=sys.stderr)
            continue
        cands += [c for c in scan_page(str(pg), pages, freq, lower, bigr, anti) if c["kind"] in kinds]
    # a bracket or quotation that runs across a page break is open on one page and
    # closed on the next: drop such pairs
    unb = [c for c in cands if c["kind"] == "markup" and c["text"].startswith("unbalanced")]
    drop = set()
    for a_, b_ in zip(unb, unb[1:]):
        ma = re.match(r"unbalanced (\S+): (\d+) / (\d+)", a_["text"])
        mb = re.match(r"unbalanced (\S+): (\d+) / (\d+)", b_["text"])
        if (ma and mb and ma.group(1) == mb.group(1) and b_["page"].isdigit() and a_["page"].isdigit()
                and int(b_["page"]) - int(a_["page"]) == 1
                and int(ma.group(2)) + int(mb.group(2)) == int(ma.group(3)) + int(mb.group(3))):
            drop |= {id(a_), id(b_)}
    cands = [c for c in cands if id(c) not in drop]
    for n, c in enumerate(cands, 1):
        c["n"] = n
    OUT.mkdir(parents=True, exist_ok=True)
    stem = f"qc-{lo:03d}-{hi:03d}"
    (OUT / f"{stem}.json").write_text(json.dumps(cands, ensure_ascii=False, indent=1), encoding="utf-8")
    words = sum(len(tokens(pages[str(p)]["body"])) + sum(len(tokens(n)) for n in pages[str(p)]["notes"])
                for p in range(lo, hi + 1) if str(p) in pages)
    lines = [f"# QC candidates, pp. {lo}–{hi}", "",
             f"{words} words; {len(cands)} candidates: "
             + ", ".join(f"{k} {v}" for k, v in collections.Counter(c['kind'] for c in cands).most_common()), ""]
    for c in cands:
        extra = f" | OCR: `{c['ocr']}`" if c.get("ocr") is not None else ""
        extra += f" | {c['neighbour']}" if c.get("neighbour") else ""
        extra += f" | {c['where']}" if c.get("where") else ""
        lines.append(f"{c['n']}. p. {c['page']} **{c['kind']}** `{c['text']}`{extra} — {c['context']}")
    (OUT / f"{stem}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[2])
    if a.strips:
        for s in strips(cands, stem):
            print(s)


if __name__ == "__main__":
    main()
