# Transcription Guidelines

**Status: DRAFT — pending approval by the maintainer. Rules may change until the first
text block is merged; after that, changes require a documented decision (issue + commit).**

These rules bind every contributor, human or AI. When in doubt: the scan decides, and
doubt itself goes into an issue rather than into silent judgment calls.

## 1. Character of the edition

- **Diplomatic reading edition.** We reproduce the first edition (1926) as printed —
  not a critical edition, not a modernization.
- **Original orthography is preserved.** 1926 spelling stays (`daß`, `Thema`, historic
  forms). No silent modernization, ever.
- **Printing errors of the original are kept** and marked with `[sic]` immediately after
  the affected word. Nothing is silently corrected.
- **The scan is authoritative.** Every dispute about wording is settled by looking at
  `scan/hartmann-ethik-1926-google-scan.pdf`, never by memory or by later editions.

## 2. Fraktur conversion

- Long s (`ſ`) → `s`. All Fraktur ligatures (ch, ck, tz, ſt, …) are resolved to their
  plain letter sequences.
- **Spaced-out emphasis (Sperrdruck) → *italics*.** Fraktur marks emphasis by letter
  spacing; we render it as Markdown emphasis: `*gesperrt*`.
- **Antiqua passages** (foreign words and some names are set in Antiqua within the
  Fraktur text) are transcribed plainly, without special markup. This information loss is
  accepted and documented here once; modern typesetting absorbs these words naturally.
- Umlauts and `ß` as printed.

## 3. Layout and structure

- **Page markers:** at every page break of the original, insert `{p. 123}` (printed
  pagination; `{p. VII}` for roman front matter) on its own line. This keeps the edition
  citable against the 1926 printing.
- **Line breaks are not preserved**; paragraphs are. End-of-line hyphenation is rejoined
  (`Wert-` + `philosophie` → `Wertphilosophie`); genuine hyphens stay.
- **Headings** map to Markdown levels: part `#`, section (Abschnitt) `##`, chapter
  (Kapitel) `###`, lettered subsections (a, b, c …) `####`.
- **Footnotes** use Markdown footnote syntax keyed by page and number: `[^p123n1]`.
  The footnote text is placed at the end of the paragraph block in which the reference
  occurs.
- Quotation marks as printed (`„…"`), dashes as printed (–/—).

## 4. Editorial interventions

- Allowed: `[sic]` (see above) and, very sparingly, editorial notes in the form
  `{ed.: …}` — e.g. for illegible spots: `{ed.: unreadable in scan}`.
- Not allowed: silent completion, silent normalization, silent reordering — of anything.

## 5. Known OCR error profile (extend as found)

The raw layer (`ocr/`) comes from the scan's embedded Google OCR. Known systematic
errors to watch for during proofreading:

| Pattern | Example | Correct |
| --- | --- | --- |
| `ck` read as `d` | `rüdte` | `rückte` |
| `ſ`/`f` confusion | `fich` | `sich` |
| Sperrdruck emphasis lost entirely | — | restore from scan as `*…*` |
| Library stamps/handwriting read as text | `346503 JUL 17 1929` | delete |
| Line-order glitches around dashes | — | restore sentence order from scan |

## 6. File layout

- `ocr/` — raw OCR text, one file per PDF page (`ocr/0003.txt`), never edited.
- `text/` — corrected transcription in chapter files (`text/010-vorwort.md`, …),
  the only place proofread text lives.
- Proofread status is tracked per block in `STATUS.md`.

## 7. Workflow per block (≈25 printed pages)

1. Claim the block's issue.
2. Proofread the raw text word by word against the page images.
3. Apply sections 1–5; run the consistency checks in `build/` (once available).
4. Commit with message `Block NN: pp. X–Y proofread`; open a PR (maintainer commits
   directly).
5. Note findings (recurring OCR errors, odd typography) in the block issue.
