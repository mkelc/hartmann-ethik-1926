#!/usr/bin/env python3
"""Build a printed-page -> PDF-page map from header numbers in the OCR layer.

Heuristic: the 1926 printing carries the printed page number in the running
header (arabic for the body, roman for the front matter). We scan the first
few non-empty lines of each OCR page file for a standalone number token,
then validate the sequence for monotonic continuity.
"""
import re
import sys
from pathlib import Path

OCR_DIR = Path(__file__).resolve().parent.parent / "ocr"

ARABIC = re.compile(r"(?<![\d])(\d{1,3})(?![\d])")
ROMAN = re.compile(r"^[IVXL]{1,6}$")


def header_number(path: Path):
    """Return (kind, value) guessed from the page header, or None."""
    lines = [ln.strip() for ln in path.read_text(errors="replace").splitlines()]
    lines = [ln for ln in lines if ln][:4]
    for ln in lines:
        tokens = ln.replace(".", " ").split()
        for tok in tokens[:3] + tokens[-3:]:
            if ROMAN.match(tok):
                val = roman_to_int(tok)
                if val and val <= 20:
                    return ("roman", val)
        m = ARABIC.search(ln[:12]) or ARABIC.search(ln[-12:])
        if m:
            val = int(m.group(1))
            if 1 <= val <= 800:
                return ("arabic", val)
    return None


def roman_to_int(s: str):
    vals = {"I": 1, "V": 5, "X": 10, "L": 50}
    total, prev = 0, 0
    for ch in reversed(s):
        v = vals.get(ch)
        if v is None:
            return None
        total = total - v if v < prev else total + v
        prev = max(prev, v)
    return total if 0 < total else None


def main():
    pages = sorted(OCR_DIR.glob("[0-9]*.txt"))
    guesses = {}
    for p in pages:
        pdf_no = int(p.stem)
        g = header_number(p)
        if g:
            guesses[pdf_no] = g

    # Determine dominant offset for arabic body pages: printed = pdf - offset
    from collections import Counter
    offsets = Counter(
        pdf - val for pdf, (kind, val) in guesses.items() if kind == "arabic"
    )
    best_offset, support = offsets.most_common(1)[0]
    print(f"pages with header guess: {len(guesses)} / {len(pages)}")
    print(f"dominant arabic offset (pdf - printed): {best_offset} "
          f"(supported by {support} pages)")

    # Pages consistent with the dominant offset
    consistent = {
        pdf: val for pdf, (kind, val) in guesses.items()
        if kind == "arabic" and pdf - val == best_offset
    }
    body_printed = sorted(consistent.values())
    if body_printed:
        lo, hi = body_printed[0], body_printed[-1]
        print(f"consistent body pages: {len(consistent)}, "
              f"printed range seen: {lo}..{hi}")
        # Gaps: printed numbers in lo..hi with no consistent witness AND whose
        # neighbors also lack witnesses would indicate missing pages; isolated
        # misses are just headerless/odd-OCR pages.
        missing = [n for n in range(lo, hi + 1) if n not in set(body_printed)]
        runs = []
        run = []
        for n in missing:
            if run and n == run[-1] + 1:
                run.append(n)
            else:
                if run:
                    runs.append(run)
                run = [n]
        if run:
            runs.append(run)
        long_runs = [r for r in runs if len(r) >= 3]
        print(f"printed numbers without direct witness: {len(missing)} "
              f"(expected: pages whose header OCR failed)")
        print(f"suspicious gaps (>=3 consecutive unwitnessed): "
              f"{[(r[0], r[-1]) for r in long_runs] or 'none'}")

    # Roman front matter
    romans = {pdf: val for pdf, (kind, val) in guesses.items() if kind == "roman"}
    print(f"roman-numbered pages detected: "
          f"{sorted((pdf, val) for pdf, val in romans.items())}")

    # Where does printed p.1 sit?
    print(f"=> printed p.1 should be PDF page {best_offset + 1}, "
          f"printed p.746 PDF page {best_offset + 746}")


if __name__ == "__main__":
    sys.exit(main())
