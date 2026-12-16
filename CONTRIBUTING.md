# Contributing

This project works like a scriptorium: many copyists, one rulebook, one corrector.
Contributions with your own AI assistant are explicitly welcome — the rules in
[`TRANSCRIPTION_GUIDELINES.md`](TRANSCRIPTION_GUIDELINES.md) are tool-agnostic, and the
scan is the arbiter for everyone.

## Ways to contribute

**Report an error (smallest, most valuable unit).** Open an issue with the printed page
number and the wording as it should read. Two lines suffice.

**Proofread a block.** Blocks of ~25 printed pages are tracked as issues (see
[`STATUS.md`](STATUS.md) for the block table).

1. Assign yourself to an unclaimed block issue.
2. Read the guidelines first; the scan in `scan/` is the sole authority.
3. Correct the block's text in `text/`, following the guidelines to the letter.
4. Open a pull request titled `Block NN: pp. X–Y proofread`. One block per PR.
5. Note anything systematic (recurring OCR errors, typographic oddities) in the issue.

**Improve tooling.** Consistency checkers, build scripts for PDF/EPUB — see `build/`.

## Review

All contributions are merged by the maintainer after review. Automated checks must pass.
Disagreements about a reading are settled by the scan; disagreements about the rules are
settled in an issue and, if accepted, by a documented change to the guidelines.

## Language

The edition's text is German; project communication may be in German or English.

## License

By contributing you agree that your contribution is released under
[CC0 1.0](LICENSE), like the rest of this repository. This keeps the edition free of
license fragmentation — as free as the text itself.
