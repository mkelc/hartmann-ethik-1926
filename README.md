# Nicolai Hartmann, *Ethik* (1926) — a free, AI-assisted edition

> „Das Werk des Einzelnen aber kann nur ein Anfang sein."
> — Nicolai Hartmann, preface to *Ethik*, Marburg, September 1925

## Goal

This project produces a well-readable, hyperlinked digital edition — a typeset PDF with a
linked table of contents, and an EPUB — of one of the key texts of 20th-century German
philosophy: Nicolai Hartmann's *Ethik* (Walter de Gruyter, Berlin/Leipzig 1926), the major
work of material value ethics alongside Scheler's *Formalismus*.

It is produced **explicitly and openly with AI assistance**, and given away.

## Read

- **Online:** <https://mkelc.github.io/hartmann-ethik-1926/> — the full text with the
  pagination of the 1926 first edition, linked contents, pop-up footnotes and full-text
  search. `seite.html?s=123` opens page 123 of the first edition, which makes citations
  linkable.
- **EPUB and PDF:** on the start page of the online edition, built from the current text;
  or build them yourself (see [`build/README.md`](build/README.md)).

The whole text has been proofread once against the scan; an independent second pass is
still open, so please report errors as issues.

## Why

Hartmann died in 1950; his work has been in the public domain since 2021. Yet the *Ethik*
is effectively inaccessible: it exists only as Fraktur page scans (hard to read, impossible
to search) or as paywalled publisher reprints of those same scans at a three-digit price.
To this day there has been no freely available text version at all.

I am convinced that texts of this kind should be available to everyone, and not hidden
behind paywalls. I have received a great deal from the open internet community; with this
project I am giving something back. I am contributing my privately paid AI to do the heavy
lifting. This repository is my contribution to the open availability of high-quality
digitizations of knowledge.

— Marian Kelc

## Method and transparency

AI use in this project is fully transparent — the assistance of **Claude (Anthropic)** is
openly acknowledged, commit by commit:

1. **Raw layer:** OCR text extracted from the source scan (see `ocr/`), kept unmodified as
   evidence.
2. **Proofreading:** Claude reads every page image and corrects the raw text against it,
   following the rules in [`TRANSCRIPTION_GUIDELINES.md`](TRANSCRIPTION_GUIDELINES.md).
   Corrected text lives in `text/`.
3. **Review:** humans direct the work, read along, and file corrections as issues.
   Automated consistency checks run over every contribution.
4. **Build:** PDF, EPUB and the web edition are generated from `text/` by the scripts in
   `build/`; a GitHub Actions workflow republishes them whenever the text changes.

What this is: a lightly normalized reading edition — wording and pagination of the 1926
printing preserved; obvious misprints corrected and strongly antiquated spellings
cautiously adapted, with **every such intervention logged in
[`CORRECTIONS.md`](CORRECTIONS.md)**. What this is not: a critical edition. A residual
error rate is expected and honestly documented; **the scan remains authoritative**
wherever wording matters. Every change is traceable in the git history.

## Source

`scan/hartmann-ethik-1926-google-scan.pdf` — Google digitization of a US library copy of
the 1926 first edition (764 PDF pages, Fraktur).

SHA-256: `b94c7ce62c45ea2eb80eed963c6d52c4d98c5023e5f59177610f0d97f68f7b80`

## Contributing

Corrections, proofreading blocks and task distribution are coordinated via
[GitHub Issues](../../issues). Found an error? A two-line issue with page number and
wording is a real contribution. Want to take over a whole block? See
[`CONTRIBUTING.md`](CONTRIBUTING.md). Working with your own AI assistant is welcome —
this is a scriptorium, not a solo performance.

## Status

See [`STATUS.md`](STATUS.md) for current progress, block assignments and velocity.

## License

The text of Hartmann's *Ethik* is in the public domain. The transcription, tooling and
all other artifacts of this repository are released under
[CC0 1.0](LICENSE) — as free as Hartmann himself.
