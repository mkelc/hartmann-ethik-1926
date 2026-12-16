# Project Status

**Phase:** 0–1 (survey & setup) · **Last update:** 2026-12-16

## Scan inventory (Phase 0, technical part — done)

- Source: `scan/hartmann-ethik-1926-google-scan.pdf`
- SHA-256 `b94c7ce62c45ea2eb80eed963c6d52c4d98c5023e5f59177610f0d97f68f7b80`, 24 718 546 bytes
- 764 PDF pages, 387.6 × 614.88 pt, PDF 1.4, Google Books PDF Converter
- Expected composition: covers/Google front matter + front matter (roman pagination,
  incl. preface V–VII and contents IX–XVI) + body ≈ 746 printed pages.
  764 PDF pages are consistent with this. **Page-by-page pagination check: pending
  (Round 1).**
- **The PDF carries an embedded Google OCR text layer of good quality** (spot check:
  preface transcribed largely correctly, typical Fraktur errors like `rüdte`→`rückte`
  present). Plan: extract this layer as the raw `ocr/` baseline instead of running our
  own OCR; cross-check suspicious tokens with Tesseract (Fraktur model) later if needed.

## Phases

- [x] Phase 0a — repository, source scan, checksum
- [x] Phase 0b — technical scan inventory (see above)
- [ ] **Round 1:** sampled visual pagination check (every ~50th page), guidelines
      approval by maintainer, OCR layer extraction into `ocr/`, block table generation
- [ ] Phase 2 — proofreading, blocks 01–NN (linear, front to back)
- [ ] Phase 3 — typesetting: linked TOC, PDF, EPUB; name index (added value, mid-project
      partial build first)
- [ ] Phase 4 — QA pass, external review, colophon, release v1.0

## Block table

Generated in Round 1 after the pagination map exists. Planned block size: ~25 printed
pages; one issue per block.

| Block | Pages (printed) | PDF pages | Status | Assignee |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

## Velocity

Measured from Round 3 onward: pages per round, rounds per week, forecast. Until then:
estimates only (~30 blocks total).
