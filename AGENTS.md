# Agent Guide

Instructions for any AI assistant (and its human) working in this repository. The
project is AI-friendly by design: everything you need is in the repo, nothing lives in
anyone's chat history.

## What this project is

A free, AI-assisted edition of Nicolai Hartmann's *Ethik* (1926), transcribed from the
Fraktur source scan. See `README.md` for goals and `TRANSCRIPTION_GUIDELINES.md` for the
binding transcription rules — **read the guidelines before touching any text.**

## Repository map

| Path | Meaning | May you edit it? |
| --- | --- | --- |
| `scan/` | Source scan, the sole authority on wording | **Never** |
| `ocr/` | Raw OCR layer, one file per PDF page, kept as evidence | **Never** |
| `text/` | Proofread transcription, chapter files | Yes — this is the work |
| `CORRECTIONS.md` | Ledger of every intentional deviation from the print | Append-only |
| `build/` | Build and check scripts (PDF, EPUB, consistency checks) | Yes |
| `STATUS.md` | Block table, progress, velocity | Update your block's row |

## Workflow (one block = ~25 printed pages)

1. Pick an **unclaimed block issue** (`Block NN: pp. X–Y`); assign yourself or comment.
2. Get the page images for your block from the scan:
   ```sh
   # PDF pages (not printed pages!) from the block issue, 300 dpi grayscale PNGs:
   pdftoppm -png -r 300 -gray -f <first-pdf-page> -l <last-pdf-page> \
     scan/hartmann-ethik-1926-google-scan.pdf pages/page
   ```
3. Take the block's raw text from `ocr/`, proofread it **word by word against the page
   images**, and write the result into the block's file in `text/`, applying
   `TRANSCRIPTION_GUIDELINES.md` exactly (page markers, Sperrdruck → `*…*`,
   Antiqua → `[…]{.antiqua}`, hyphenation rejoined, corrections logged in
   `CORRECTIONS.md`). Render page images at 200 dpi minimum — Sperrdruck is not
   reliably visible below that.
4. Run the consistency checks in `build/` (once available) before committing.
5. Commit as `Block NN: pp. X–Y proofread`; open **one PR per block**. Note systematic
   findings (recurring OCR errors, odd typography) in the block issue.

## Hard rules

- The scan decides every dispute about wording — not memory, not later editions, not
  another AI's output.
- No silent changes, ever. Any intentional deviation from the print goes into
  `CORRECTIONS.md`; anything doubtful becomes an issue, not a judgment call.
- Do not modify `scan/` or `ocr/`.
- Known OCR error profile is in the guidelines, section 5 — extend it when you find new
  systematic errors.
- All contributions are CC0 (see `CONTRIBUTING.md`).

## Languages

Edition text: German (as printed, 1926). Repository artifacts, commits, issues: English
preferred; German is fine.
