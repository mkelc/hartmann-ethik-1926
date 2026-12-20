# Build

`build/build.py` turns the transcription in `text/` into the three reading formats of the
edition:

| Output | What it is |
| --- | --- |
| `dist/hartmann-ethik-1926.epub` | EPUB 3, reflowable, embedded EB Garamond, full navigation |
| `dist/hartmann-ethik-1926.pdf` | Typeset book, 155 × 235 mm, LuaLaTeX |
| `dist/html/` | Web reading edition: one page per chapter, linked contents, pop-up footnotes, page jump, full-text search |

```sh
python3 build/build.py            # all three
python3 build/build.py --epub     # EPUB only (seconds)
python3 build/build.py --pdf      # PDF only (about two minutes: three LuaLaTeX runs)
python3 build/build.py --html     # web edition only; takes an EPUB/PDF already in dist/ along
EPUBCHECK_JAR=/path/to/epubcheck.jar python3 build/build.py --epub --check
```

`dist/` is not committed. The workflow `.github/workflows/pages.yml` builds all three on
every push to `main` that touches `text/` or `build/` (the EPUB validated with EPUBCheck)
and publishes them with GitHub Pages at <https://mkelc.github.io/hartmann-ethik-1926/>;
the start page offers the EPUB and the PDF for download. To serve `dist/html` locally,
run `python3 -m http.server -d dist/html` (the search needs a web server, not `file://`).

## Requirements

- Python 3.10+, [pandoc](https://pandoc.org) 3 (tested with 3.1.3), `rsvg-convert`
  (librsvg).
- For the PDF: TeX Live with LuaLaTeX. On Debian/Ubuntu:
  `apt install pandoc librsvg2-bin texlive-luatex texlive-latex-recommended texlive-latex-extra texlive-lang-german fonts-lmodern`
  (`texlive-luatex` brings luaotfload; without it fontspec cannot load any font).
- For `--check`: Java and the [EPUBCheck](https://github.com/w3c/epubcheck) jar
  (tested with 5.2.1: no errors, no warnings).
- For the search of the web edition: Node.js; `npx` fetches
  [Pagefind](https://pagefind.app) 1.6.0, which indexes the pages. Without `npx`, or with
  `--no-search`, the web edition is built without search.
- Fonts: EB Garamond 12 by Georg Duffner (SIL Open Font License), in `assets/fonts/`
  with its licence.

## How the conventions are rendered

One source, three outputs. `build.py` prepares the Markdown (heading ids, page markers as
spans, divided words joined), `filter.lua` renders it as HTML for the EPUB and the web
edition and as LaTeX for the PDF. The web edition uses the EPUB's chapter files with
`assets/web.css` and `assets/web.js` on top: footnotes open as a pop-up, a click on a
page marker puts a link to that page into the address bar, and `seite.html?s=123` opens
page 123 of the first edition.

| In `text/` | EPUB / web | PDF |
| --- | --- | --- |
| `{p. 123}` | page-break marker `[123]` with `epub:type="pagebreak"`; page list in the navigation | page number in the outer margin; a thin bar in the line where the 1926 page ends |
| `*…*` (Sperrdruck) | letter-spacing (CSS) | letter-spacing (microtype); `assets/actualtext.lua` adds `/ActualText` so spaced words stay searchable and copyable |
| `[…]{.antiqua}` | italic | italic |
| Greek | `lang="grc"` | EB Garamond Greek |
| Footnotes `[^p123n1]` | pop-up footnotes (`epub:type="footnote"`), numbered per chapter | page footnotes, numbered per chapter |
| `{ed.: …}` | `[Ed.: …]`, small, gray, `lang="en"` | the same |
| `⁂` | asterism | asterism |
| Brace tables (pp. 498, 513) | tables, the braces as rules | the braces of the print |

The table of contents of all formats is generated from the headings of the text, not
copied from the printed one (see issue #1 for the comparison with pp. IX–XX). The EPUB
and web contents give the 1926 page of each entry; the PDF contents give the pages of
this book, whose margins carry the 1926 pages.

The title page and the cover (`assets/titelblatt.svg`, `assets/cover.svg`) were designed
on a Claude Design canvas; the 1926 title page comes from `text/000-titel.md`; the
colophon is `assets/impressum.md`.

## Quality control

`build/qc_scan.py --pages X-Y --strips` supports the second pass over a proofread block
(method: issue #64). It reads no image: it lists the places where the text may be
mistranscribed (differences from the scan's OCR layer, rare words, missing or added
words, look-alike words in an unusual neighbourhood, markup faults) and cuts the scan
line of each into `dist/qc/` for the reviewer. `--look "PAGE:phrase"` cuts the line of a
place found by reading; `--sample` names the page of the range that is collated in full.
