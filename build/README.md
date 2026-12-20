# Build

`build/build.py` turns the transcription in `text/` into the two reading formats of the
edition:

| Output | What it is |
| --- | --- |
| `dist/hartmann-ethik-1926.epub` | EPUB 3, reflowable, embedded EB Garamond, full navigation |
| `dist/hartmann-ethik-1926.pdf` | Typeset book, 155 × 235 mm, LuaLaTeX |

```sh
python3 build/build.py            # both
python3 build/build.py --epub     # EPUB only (seconds)
python3 build/build.py --pdf      # PDF only (about two minutes: three LuaLaTeX runs)
EPUBCHECK_JAR=/path/to/epubcheck.jar python3 build/build.py --epub --check
```

`dist/` is not committed; build the files yourself or take them from a release.

## Requirements

- Python 3.10+, [pandoc](https://pandoc.org) 3 (tested with 3.1.3), `rsvg-convert`
  (librsvg).
- For the PDF: TeX Live with LuaLaTeX. On Debian/Ubuntu:
  `apt install pandoc librsvg2-bin texlive-luatex texlive-latex-recommended texlive-latex-extra texlive-lang-german fonts-lmodern`
  (`texlive-luatex` brings luaotfload; without it fontspec cannot load any font).
- For `--check`: Java and the [EPUBCheck](https://github.com/w3c/epubcheck) jar
  (tested with 5.2.1: no errors, no warnings).
- Fonts: EB Garamond 12 by Georg Duffner (SIL Open Font License), in `assets/fonts/`
  with its licence.

## How the conventions are rendered

One source, two outputs. `build.py` prepares the Markdown (heading ids, page markers as
spans, divided words joined), `filter.lua` renders it for the EPUB (XHTML) and the PDF
(LaTeX).

| In `text/` | EPUB | PDF |
| --- | --- | --- |
| `{p. 123}` | page-break marker `[123]` with `epub:type="pagebreak"`; page list in the navigation | page number in the outer margin; a thin bar in the line where the 1926 page ends |
| `*…*` (Sperrdruck) | letter-spacing (CSS) | letter-spacing (microtype); `assets/actualtext.lua` adds `/ActualText` so spaced words stay searchable and copyable |
| `[…]{.antiqua}` | italic | italic |
| Greek | `lang="grc"` | EB Garamond Greek |
| Footnotes `[^p123n1]` | pop-up footnotes (`epub:type="footnote"`), numbered per chapter | page footnotes, numbered per chapter |
| `{ed.: …}` | `[Ed.: …]`, small, gray, `lang="en"` | the same |
| `⁂` | asterism | asterism |
| Brace tables (pp. 498, 513) | tables, the braces as rules | the braces of the print |

The table of contents of both formats is generated from the headings of the text, not
copied from the printed one (see issue #1 for the comparison with pp. IX–XX). The EPUB
contents give the 1926 page of each entry; the PDF contents give the pages of this book,
whose margins carry the 1926 pages.

The title page and the cover (`assets/titelblatt.svg`, `assets/cover.svg`) were designed
on a Claude Design canvas; the 1926 title page comes from `text/000-titel.md`; the
colophon is `assets/impressum.md`.
