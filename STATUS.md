# Project Status

**Phase:** 2 (proofreading) — in progress, 20 of 31 blocks proofread (pp. 1–500) plus the preface of Block 00 · **Last update:** 2026-12-19 (Round 23)

## Scan inventory & pagination (Phase 0/1 — done)

- Source: `scan/hartmann-ethik-1926-google-scan.pdf`
- SHA-256 `b94c7ce62c45ea2eb80eed963c6d52c4d98c5023e5f59177610f0d97f68f7b80`, 24 718 546 bytes
- 764 PDF pages; embedded Google OCR layer of good quality, extracted unmodified to
  `ocr/0001.txt … ocr/0764.txt` (raw layer, never edited).
- **Pagination map (verified):** printed page N = PDF page N + 18.
  Front matter PDF 1–18 (printed III–XX: title, preface V–VII, VIII blank (PDF 6, confirmed by the maintainer 2026-12-16), contents IX–XX;
  half-title I/II not in scan). Body printed 1–746 = PDF 19–764.
- **Completeness: confirmed.** 384 pages verified via OCR running heads (offset
  uniform, printed range 1–746 fully covered); anchors checked visually against the
  scan: printed 1 (PDF 19, chapter opening with signature mark), printed 681
  (PDF 699), printed 746 (PDF 764, end rule). The one suspicious header gap
  (681–683) was an OCR running-head miss, not missing pages. No gaps, no duplicates.
- Tooling: `build/page_map.py` (pagination heuristic & continuity check).

## Phases

- [x] Phase 0 — repository, source scan, checksum, technical inventory
- [x] Round 1 — pagination map & completeness check, OCR layer extraction,
      guidelines approved by maintainer, block issues #1–#31 created
- [ ] Phase 2 — proofreading, blocks 00–30 (linear, front to back)
- [ ] Phase 3 — typesetting: linked TOC, PDF, EPUB; name index (partial build at
      mid-project)
- [ ] Phase 4 — QA pass, external review, colophon, release v1.0

## Block table

One issue per block; claim a block by assigning yourself to its issue.
Status: `open` → `in progress` → `proofread` → `merged`.

| Block | Printed pp. | PDF pp. | Issue | Status | Assignee |
| --- | --- | --- | --- | --- | --- |
| 00 | III–XX (front matter) | 1–18 | #1 | in progress — preface V–VII proofread; title (III/IV) and contents (IX–XX) open | Claude |
| 01 | 1–25 | 19–43 | #2 | proofread | Claude |
| 02 | 26–50 | 44–68 | #3 | proofread | Claude |
| 03 | 51–75 | 69–93 | #4 | proofread | Claude |
| 04 | 76–100 | 94–118 | #5 | proofread | Claude |
| 05 | 101–125 | 119–143 | #6 | proofread | Claude |
| 06 | 126–150 | 144–168 | #7 | proofread | Claude |
| 07 | 151–175 | 169–193 | #8 | proofread | Claude |
| 08 | 176–200 | 194–218 | #9 | proofread | Claude |
| 09 | 201–225 | 219–243 | #10 | proofread | Claude |
| 10 | 226–250 | 244–268 | #11 | proofread | Claude |
| 11 | 251–275 | 269–293 | #12 | proofread | Claude |
| 12 | 276–300 | 294–318 | #13 | proofread | Claude |
| 13 | 301–325 | 319–343 | #14 | proofread (pp. 309 lower half–325 out of order in Round 6, the rest in Round 16) | Claude |
| 14 | 326–350 | 344–368 | #15 | proofread (pp. 326–328 upper half out of order in Round 6, the rest in Round 17) | Claude |
| 15 | 351–375 | 369–393 | #16 | proofread | Claude |
| 16 | 376–400 | 394–418 | #17 | proofread | Claude |
| 17 | 401–425 | 419–443 | #18 | proofread | Claude |
| 18 | 426–450 | 444–468 | #19 | proofread | Claude |
| 19 | 451–475 | 469–493 | #20 | proofread | Claude |
| 20 | 476–500 | 494–518 | #21 | proofread | Claude |
| 21 | 501–525 | 519–543 | #22 | open | — |
| 22 | 526–550 | 544–568 | #23 | open | — |
| 23 | 551–575 | 569–593 | #24 | open | — |
| 24 | 576–600 | 594–618 | #25 | open | — |
| 25 | 601–625 | 619–643 | #26 | open | — |
| 26 | 626–650 | 644–668 | #27 | open | — |
| 27 | 651–675 | 669–693 | #28 | open | — |
| 28 | 676–700 | 694–718 | #29 | open | — |
| 29 | 701–725 | 719–743 | #30 | open | — |
| 30 | 726–746 | 744–764 | #31 | open | — |

## Velocity

Cost basis for all figures: percentage points of the **frontier-model weekly
allowance on a Claude Max 5x subscription** (the model-specific cap, itself limited
to 50 % of the plan's total weekly limit), read off the maintainer's usage screen
before/after each round. Figures from other plan tiers are not comparable — scale
accordingly (e.g. ÷4 for Max 20x).

| Round | Blocks | Printed pages | Cost (pp of Max-5x model allowance) | Note |
| --- | --- | --- | --- | --- |
| 1 | setup | — | ≈2 (56 % → 58 %) | scripted work, 5 page images viewed |
| 2 | 01 | 25 | ≈5 (58 % → 63 %) | ran inside a months-old long-context chat; carries context overhead |
| 3 | 02 | 25 | ≈6 combined with round 4 (63 % → 69 %) | fresh chat; measurement also includes concurrent admin commits from the old chat |
| 4 | 00 (preface only) | 3 | see round 3 | fresh-chat per-block cost therefore ≲5, est. ≈4 for a clean 25-page round |
| 5 | 03 | 25 | to be read off the usage screen by the maintainer | fresh context after an overnight pause in the same chat |
| 6 | 13/14 (ch. 36 only) | 19 (20 pages touched, first and last only half) | to be read off the usage screen by the maintainer | same chat as round 5, after a context compaction; pages 309–311 had to be viewed twice |
| 7 | 04 | 25 | started at 50 % of the *total* weekly allowance (Fable allowance used up, run on Opus); rounds 7 + 8 together: 50 % → 51 % (≈ 1 point for 50 pages) | first round on Claude Opus 5.5; same chat, fresh context after a two-day pause; first half of a "große Runde" (rounds 7 + 8) |
| 8 | 05 | 25 | see row 7: rounds 7 + 8 together 50 % → 51 % of the total weekly allowance | Claude Opus 5.5; second half of the "große Runde"; context compacted once mid-block |
| 9 | 06 | 25 | first of five rounds (9–13) run back to back; rounds 9–13 together: 51 % → 58 % of the total weekly allowance (≈ 7 points for 125 pages, ≈ 1.4 points per round) | Claude Opus 5.5 at **max** effort (maintainer's estimate was ≈ 2 points per round) |
| 10 | 07 | 25 | second of the five rounds 9–13; see row 9 | Claude Opus 5.5 at **max** effort; context compacted once mid-block |
| 11 | 08 | 25 | third of the five rounds 9–13; see row 9 | Claude Opus 5.5 at **max** effort; letter spacing of doubtful short words measured in pixels (gap profile at 300 dpi) |
| 12 | 09 | 25 | fourth of the five rounds 9–13; see row 9 | Claude Opus 5.5 at **max** effort; context compacted once mid-block |
| 13 | 10 | 25 | fifth of the five rounds 9–13; see row 9 | Claude Opus 5.5 at **max** effort; context compacted once mid-block |
| 14 | 11 | 25 | first of ten rounds (14–23) run back to back; rounds 14–23 together: 58 % → 74 % of the total weekly allowance (≈ 16 points for 231 pages, ≈ 1.6 points per round, ≈ 1.7 per 25 pages; end value read the next morning) | Claude Opus 5.5 at **max** effort |
| 15 | 12 | 25 | second of the ten rounds 14–23; see row 14 | Claude Opus 5.5 at **max** effort; context compacted once mid-block; new glyph check for `c` printed for `e` |
| 16 | 13 (pp. 301–309 upper half only) | 8½ | third of the ten rounds 14–23; see row 14; a short round, since ch. 36 was already done | Claude Opus 5.5 at **max** effort |
| 17 | 14 (pp. 328 lower half–350 only) | 22½ | fourth of the ten rounds 14–23; see row 14 | Claude Opus 5.5 at **max** effort |
| 18 | 15 | 25 | fifth of the ten rounds 14–23; see row 14 | Claude Opus 5.5 at **max** effort; context compacted once mid-block |
| 19 | 16 | 25 | sixth of the ten rounds 14–23; see row 14 | Claude Opus 5.5 at **max** effort; context compacted once mid-block |
| 20 | 17 | 25 | seventh of the ten rounds 14–23; see row 14 | Claude Opus 5.5 at **max** effort; context compacted once mid-block |
| 21 | 18 | 25 | eighth of the ten rounds 14–23; see row 14 | Claude Opus 5.5 at **max** effort; the session's worker process restarted once mid-block (no work lost) |
| 22 | 19 | 25 | ninth of the ten rounds 14–23; see row 14 | Claude Opus 5.5 at **max** effort; context compacted once mid-block |
| 23 | 20 | 25 | tenth of the ten rounds 14–23; see row 14 | Claude Opus 5.5 at **max** effort; context compacted once mid-block |

Forecast (as of Round 4): 696 body pages (28 blocks) + 15 front-matter pages (title, contents)
left; after Round 5: 671 body pages (27 blocks) + 15 front-matter pages. At ≈5 pp per block ≈ 145 pp total ≈ 1.5 weekly allowances, spread over
weeks: **10–12 weeks at 2–3 rounds/week** (the measured fresh-chat cost of ≈4–5 pp per block confirms the estimate). At 2 blocks per round ("große Runde") the round count halves.

Measured after Round 13 (Claude Opus 5.5, max effort): ≈ 1.4 points of the *total* weekly allowance per 25-page block, against ≈ 0.5 at medium effort (rounds 7–8); the usage display rounds to whole per cent, so both values are approximate. The 20 body blocks still open (11–30; ch. 36 in Blocks 13/14 is already done) would take ≈ 28 points at max effort.

Measured after Round 23 (same setup): ≈ 1.7 points per 25 pages, slightly more than after Round 13, since the method grew (per-line page report, glyph check for `c` printed for `e`, footnote variant). The 10 body blocks still open (21–30, pp. 501–746, 246 pages) would take ≈ 17 points at max effort, plus the title page and the contents of Block 00.

Round log (from Round 7 on, each entry names the model; commits carry a `Model:` trailer so a later QC pass can pick out each model's work — rounds 3–6 were done by Claude Fable 5.2, rounds 7 ff. by Claude Opus 5.5 until stated otherwise. Reasoning effort: rounds 7–8 ran on Opus at **medium** effort (their commits ffe4471, c7e59d9 and beeba21 carry no `Effort:` trailer); from Round 9 on Opus runs at **max** effort and every commit carries an `Effort:` trailer next to `Model:`):

| Round | Date | Work done |
| --- | --- | --- |
| 1 | 2026-12-16 | Pagination map + completeness check, OCR extraction (764 files), guidelines approved, 31 block issues, this table |
| 2 | 2026-12-16 | Block 01 proofread (pp. 1–25, 25 pages): `text/010-einleitung.md` (complete Einleitung) + `text/100-teil1-abschnitt1.md` (ch. 1, ch. 2 a–d partial). Zero print errors found — corrections ledger still empty. Proofreading at 200 dpi (120 dpi insufficient for Sperrdruck). ~30 OCR errors/page-block corrected, dominant patterns: tz→z/s/k (`gesest`, `Saz`), ck→d/đ (`erweden`, `aufdeđen`), lost Sperrdruck, A→M/Æ (`Mernächsten`, `Aten`) |
| 3 | 2026-12-16 | Block 02 proofread (pp. 26–50, 25 pages): end of I. Abschnitt (ch. 2 d rest, ch. 3) appended to `text/100-teil1-abschnitt1.md`; new `text/110-teil1-abschnitt2.md` with II. Abschnitt ch. 4, 5 and ch. 6 a–d (partial; last sentence continues on p. 51). Pages rendered at 300 dpi, read in half-page crops, doubtful spots re-read at 2× zoom; word-level diff against `ocr/` reviewed (≈130 OCR corrections, all accounted for). **First 4 misprints of the 1926 printing** logged in `CORRECTIONS.md` (pp. 26, 31, 32, 36). 10 new systematic OCR patterns added to guidelines section 5. Open readings in issue #32. Block 01's closing fragment (p. 25) joined with its continuation on p. 26; footnote `p25n1` now follows the completed paragraph |
| 4 | 2026-12-16 | Block 00, preface only, on the maintainer's request (pp. V–VII, 3 pages): new `text/002-vorwort.md`. No misprint corrected; one doubtful reading left as printed and raised as issue #33 (`materiellen Wertethik`, p. VII). One new OCR pattern for guidelines section 5 (`k` read as `l`: `Altprobleme` for `Aktprobleme`). Title page and table of contents remain open; issue #1 stays open |
| 5 | 2026-12-17 | Block 03 proofread (pp. 51–75, 25 pages): rest of ch. 6 (d end, e–g) and ch. 7 appended to `text/110-teil1-abschnitt2.md` (II. Abschnitt now complete); new `text/120-teil1-abschnitt3.md` with III. Abschnitt ch. 8 and ch. 9 a–b (partial; last sentence continues on p. 76). Same method as Round 3 (300 dpi, half-page crops, 2× zoom on doubtful spots, word-level diff against `ocr/`: 156 differences, all accounted for). One misprint logged (p. 53 `wiederstreiten`); five doubtful readings left as printed in issue #34. The Sperrdruck opened on p. 50 (`bereits`) does continue on p. 51 (`mitbringen`). Three OCR patterns added to guidelines section 5. Maintainer reported having read all files produced so far without finding errors |
| 6 | 2026-12-17 | Chapter 36 proofread **out of block order** at the maintainer's request (Zweiter Teil, III. Abschnitt, „Die dem Subjekt anhaftenden Wertfundamente“, pp. 309 lower half – 328 upper half, PDF 327–346): new `text/220-teil2-abschnitt3.md`, which for now contains this chapter only (section heading, ch. 35 and ch. 37 ff. follow with Blocks 13/14, which are marked "in progress"; issues #14/#15 stay open). Same method as Rounds 3/5 (300 dpi, half-page crops, 2× zoom on doubtful spots, word-level diff against `ocr/`: 104 differences, all accounted for). Three misprints logged (p. 313 `Anschseienden`, p. 314 heading letter `o)`, p. 321 `st`); doubtful readings left as printed in issue #35. No new systematic OCR patterns — the known ones (tz, ck, lost spaces, pencil marks read as letters, torn dash phrases) cover everything found |
| 7 | 2026-12-19 | **Model: Claude Opus 5.5, effort medium.** Block 04 proofread (pp. 76–100, 25 pages): ch. 9 c–d appended to `text/120-teil1-abschnitt3.md` together with ch. 10 (III. Abschnitt now complete); new `text/130-teil1-abschnitt4.md` with the IV. Abschnitt heading, ch. 11, ch. 12 and ch. 13 a (partial; last sentence continues on p. 101). Same method as Round 5 (300 dpi, half-page crops, 2× zoom on doubtful spots, word-level diff against `ocr/`: 219 differences, all accounted for). Four misprints logged (p. 79 `Einfarbbigkeit`; heading letter `o)` → `c)` on pp. 76, 81, 92, now a recurring pattern, see issue #36 item 10); ten doubtful readings left as printed in issue #36. One OCR pattern added to guidelines section 5 (superscript edition numbers) |
| 8 | 2026-12-19 | **Model: Claude Opus 5.5, effort medium.** Block 05 proofread (pp. 101–125, 25 pages): ch. 13 b–e appended to `text/130-teil1-abschnitt4.md` (IV. Abschnitt now complete); new `text/140-teil1-abschnitt5.md` with the V. Abschnitt heading, ch. 14 a–i and ch. 15 a (partial; last sentence continues on p. 126). Same method as Round 7 (word-level diff against `ocr/`: 164 differences, all accounted for). Three misprints logged (p. 112 `Aprioriät`; heading letter `o)` → `c)` on pp. 102 and 112); doubtful readings left as printed in issue #37. No new OCR pattern |
| 9 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 06 proofread (pp. 126–150, 25 pages): ch. 15 b–f, ch. 16 a–f and ch. 17 a–d (partial; last sentence continues on p. 151) appended to `text/140-teil1-abschnitt5.md`. Same method as Round 7 (300 dpi, half-page crops, 2× zoom on every doubtful spacing or letter, word-level diff against `ocr/`: 183 differences, all accounted for). Four misprints logged (p. 149 `Nichseiende`; heading letter `o)` → `c)` on pp. 128, 137, 147); doubtful readings in issue #38. No new OCR pattern |
| 10 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 07 proofread (pp. 151–175, 25 pages): ch. 17 d (end) and e appended to `text/140-teil1-abschnitt5.md` (V. Abschnitt now complete); new `text/150-teil1-abschnitt6.md` with the VI. Abschnitt heading, ch. 18 a–d, ch. 19 a–g and ch. 20 a–c (partial; last sentence continues on p. 176). Same method as Round 9 (word-level diff against `ocr/`: 182 differences, all accounted for). Two misprints logged (heading letter `o)` → `c)` on p. 157; p. 166 `Aktuale` capitalized mid-sentence); doubtful readings in issue #39. Guidelines section 5: capital-misread row extended by the rarer `K`→`H` and `T`→`L` (`Hausalnexus`, `Leleologische`) |
| 11 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 08 proofread (pp. 176–200, 25 pages): ch. 20 c (end)–f and ch. 21 a–e appended to `text/150-teil1-abschnitt6.md` (VI. Abschnitt now complete); new `text/160-teil1-abschnitt7.md` with the VII. Abschnitt heading, ch. 22 a–c and ch. 23 a–d (partial; last sentence continues on p. 201). Same method as Round 9, plus a pixel measurement of letter gaps wherever the spacing of a short word was doubtful (word-level diff against `ocr/`: 194 differences, all accounted for). Three misprints logged (heading letter `o)` → `c)` on pp. 184 and 197; p. 198 `des Überschießen` → `das`); doubtful readings in issue #40. Guidelines section 5: `Z` read as digit `3` (`3wede`) and `Al` read as `W` or with `A` dropped (`Wternative`, `le Frage`) added |
| 12 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 09 proofread (pp. 201–225, 25 pages): ch. 23 d (end)–f, ch. 24 a–e and ch. 25 a–e (partial; last sentence continues on p. 226) appended to `text/160-teil1-abschnitt7.md`. Same method as Round 11 (pixel measurement of letter gaps for doubtful short words; left ink edge measured where the OCR suggests a paragraph break; word-level diff against `ocr/`: 156 differences, all accounted for). Six misprints logged (heading letter `o)` → `c)` on pp. 208 and 220; p. 214 `Gewißtheit`, p. 215 `hrerseits`, p. 217 `Wesenszusammenshanges`, p. 224 `Anologie`); doubtful readings in issue #41, among them p. 214 `Subjektität`, left as printed. Guidelines section 5: `tz` read as `y` (`Vorausseyung`) and Greek letters replaced by look-alike Latin letters (`voῦs`, `εὔλoγoν`) added |
| 13 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 10 proofread (pp. 226–250, 25 pages): p. 226, the end of ch. 25, of the VII. Abschnitt and of the Erster Teil, appended to `text/160-teil1-abschnitt7.md`; new `text/200-teil2-abschnitt1.md` with the Zweiter Teil heading (as H1 before `{p. 227}`), the I. Abschnitt heading, ch. 26 a–d, ch. 27 a–e and ch. 28 a–d (partial; the page ends with a paragraph, section d continues on p. 251). Same method as Round 12 (pixel measurement of letter gaps for doubtful short words; left ink edge measured where the OCR suggests a paragraph break; word-level diff against `ocr/`: 154 differences, all accounted for). Seven misprints logged (`c` for `e` on pp. 229, 235 (twice) and 241; p. 239 missing stop; p. 246 `zweitweilige`; heading letter `o)` → `c)` on p. 247); doubtful readings in issue #42. Guidelines section 5: capital-misread row extended by `O`→`D` (`a. a. D.` for `a. a. O.`) |
| 14 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 11 proofread (pp. 251–275, 25 pages): ch. 28 d (end) and e, ch. 29 a–e and ch. 30 a–d appended to `text/200-teil2-abschnitt1.md` (I. Abschnitt now complete; it ends on p. 267); new `text/210-teil2-abschnitt2.md` with the II. Abschnitt heading, ch. 31 a–c and ch. 32 a–c (partial; the last word continues on p. 276). Same method as Round 13, plus a per-line page report (indent, line end, letter gaps) and a counter test for the heading letters `c`/`o` (word-level diff against `ocr/`: 165 differences, all accounted for). Seven misprints logged (heading letter `o)` → `c)` on pp. 264, 270 and 275; p. 264 `Gesamtbez?ehung`; p. 267 `Einheitsaufgabc`; p. 268 `untergordnete`; p. 273 `das realen` → `des`); doubtful readings in issue #43. No new OCR pattern |
| 15 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 12 proofread (pp. 276–300, 25 pages): ch. 32 c (end), ch. 33 a–e and ch. 34 a–g appended to `text/210-teil2-abschnitt2.md` (II. Abschnitt continues; the block ends at a paragraph end on p. 300). Same method as Round 14, plus a connected-component check for glyphs shaped like `c` where `e` is meant (gap between stem and flag ≥ 4 px → logged; 1–3 px = faint hairline, read as `e`) (word-level diff against `ocr/`: 168 differences, all accounted for; one footnote). Nineteen misprints logged: eleven `c` for `e` (p. 276 heading, pp. 283, 284 ×3, 288 ×2, 289 ×2, 290, 291), heading letters p. 280 `o)` → `c)` and p. 290 `e)` → `c)`, footnote p. 294 `25. o.` → `c.`, stray marks pp. 276 and 282, p. 277 `zukommen..`, p. 291 comma before a new sentence, p. 299 `vonaneinder`; doubtful readings in issue #44. New OCR pattern in §5: lowercase `v` read as `b` |
| 16 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 13 completed (pp. 301–309 upper half, 8½ pages; ch. 36 had been read in Round 6): ch. 34 g (end), h and i appended to `text/210-teil2-abschnitt2.md`, which closes with the II. Abschnitt on p. 305; III. Abschnitt heading and ch. 35 a–c put in front of ch. 36 in `text/220-teil2-abschnitt3.md` (mid-page comment instead of the out-of-order note; the `{p. 309}` marker moved into ch. 35). Same method as Round 15 (word-level diff against `ocr/`: 57 differences, all accounted for). One misprint logged (ch. 35 heading `Wertgruppc`); running head p. 309 `63. Kap.` noted in the issue only; doubtful readings in issue #45. No new OCR pattern |
| 17 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 14 completed (pp. 328 lower half–350, 22½ pages; pp. 326–328 upper half had been read in Round 6): ch. 37 a–g appended after ch. 36 to `text/220-teil2-abschnitt3.md`, which closes with the III. Abschnitt on p. 336; new `text/230-teil2-abschnitt4.md` with the IV. Abschnitt heading, ch. 38 a–b and ch. 39 a–h (partial; the last sentence continues on p. 351). Same method as Round 15 (word-level diff against `ocr/`: 44 + 89 differences, all accounted for); the glyph check for `c` printed for `e` was also run over ch. 36 (pp. 309–328), without findings. Eight misprints logged (heading letter `o)` → `c)` on pp. 330 and 341; `c` for `e` on pp. 334, 335, 340, 343; p. 339 `pseziellen`; p. 344 `vorüber`); doubtful readings in issue #46. No new OCR pattern |
| 18 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 15 proofread (pp. 351–375, 25 pages): ch. 39 h (end), i and k, ch. 40 a–g, ch. 41 a–c and ch. 42 a–e (partial; the last sentence continues on p. 376) appended to `text/230-teil2-abschnitt4.md` (IV. Abschnitt continues). Same method as Round 15 (word-level diff against `ocr/`: 130 differences, all accounted for; two footnotes, pp. 371 and 373); glyph check for `c` printed for `e` run over the whole block. Five misprints logged (`c` for `e` on pp. 357, 360 twice and 368, and in the heading `41. Kapitcl.` on p. 365); doubtful readings in issue #47. Guidelines §5: the `A`/`Al` row now also names the dropped `l` (`As` for `Als`, `Algemeinheit`), which recurs about a dozen times in `ocr/` |
| 19 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 16 proofread (pp. 376–400, 25 pages): ch. 42 e (end), f and g appended to `text/230-teil2-abschnitt4.md`, which closes with the IV. Abschnitt on p. 378; new `text/240-teil2-abschnitt5.md` with the V. Abschnitt heading (top of p. 379), ch. 43, ch. 44 a–e, ch. 45 a–c, ch. 46 a–b, ch. 47 a–b and ch. 48 a (partial; the quotation continues on p. 401). Same method as Round 18 (word-level diff against `ocr/`: 19 + 150 differences, all accounted for; two footnotes, pp. 376 and 388, checked on the image, since the glyph check skips footnotes); glyph check for `c` printed for `e` run over the whole block (six hits, all 3 px, read as `e`). Four misprints logged (`c` for `e` in the footnote on p. 376; heading letter `o)` for `c)` on pp. 383 and 391; a stray full stop on p. 386); doubtful readings in issue #48. Guidelines §5: the capital-misreads row now also names `Q`→`D` and `W`→`V` (`Duintessenzen`, `Vertrichtung`) |
| 20 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 17 proofread (pp. 401–425, 25 pages): ch. 48 a (end) and b–f appended to `text/240-teil2-abschnitt5.md`, which closes with the V. Abschnitt on p. 408; new `text/250-teil2-abschnitt6.md` with the VI. Abschnitt heading (mid-page on p. 408), ch. 49 a–g, ch. 50 a–b and ch. 51 a–c (partial; the paragraph continues on p. 426). Same method as Round 19 (word-level diff against `ocr/`: 79 + 113 differences, all accounted for); glyph check for `c` printed for `e` over the whole block, this time with a footnote-sized variant for the footnotes (19 hits of 4 px or more, 14 of them on the lightly printed p. 420; all read as `e`). The first figure of the book (Fig. 1, p. 401) is given for now as an editorial note inside footnote 2; its form is left to the maintainer in issue #49. Six misprints logged (p. 401 Greek `δυσία`; p. 405 `iedermanns` and a missing full stop; p. 407 `παθή`; p. 408 `Atistoteles`; p. 421 `Gtenzfälle`); doubtful readings in issue #49. Guidelines §5: the look-alike row now also names short Fraktur words next to Greek that the OCR reads as Greek (`αυς`, `Δαβ`, `απ.`) |
| 21 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 18 proofread (pp. 426–450, 25 pages): ch. 51 c (end), ch. 52 a–e, ch. 53 a–c and ch. 54 a–c appended to `text/250-teil2-abschnitt6.md`, which closes with the VI. Abschnitt on p. 439; new `text/260-teil2-abschnitt7.md` with the VII. Abschnitt heading (top of p. 440) and ch. 55 a–g (partial; the block ends at a paragraph end on p. 450). Same method as Round 20 (word-level diff against `ocr/`: 94 + 65 differences, all accounted for; glyph check for `c` printed for `e` over the whole block, the one footnote included). Three misprints logged (p. 434 heading letter `o)` for `c)`; p. 439 `Verhaiten`; p. 443 `Ausatz`); doubtful readings in issue #51; the question whether c-shaped `e` on lightly printed pages should be logged at all is put to the maintainer in issue #50. Guidelines §5: new row for misprints that the OCR silently normalises (`Atistoteles`, `Ausatz` read as `Aristoteles`, `Ansaz`), which the diff against `ocr/` cannot catch |
| 22 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 19 proofread (pp. 451–475, 25 pages): ch. 55 g (end), h and i, ch. 56 a–d and ch. 57 a–h (partial; the last sentence continues on p. 476) appended to `text/260-teil2-abschnitt7.md` (VII. Abschnitt continues). Same method as Round 21 (word-level diff against `ocr/`: 150 differences, all accounted for; glyph check for `c` printed for `e` over the whole block, footnotes included; every hit read as `e` except the intended Antiqua `c` on p. 467). Two misprints logged (p. 452 `simu-tanen`; p. 459 heading letter `o)` for `c)`, which the OCR silently reads as `c)`); borderline Sperrdruck calls, the split quote form around spaced spans, the hyphen in `Persönlichkeits-Wert` and the first Antiqua letter range (`Kap. 34. e—g`) in issue #52. Guidelines §5: the row on misprints that the OCR silently normalises gets the p. 459 heading letter as a further example; no new OCR error pattern |
| 23 | 2026-12-19 | **Model: Claude Opus 5.5, effort max.** Block 20 proofread (pp. 476–500, 25 pages): ch. 57 h (end), i and k and ch. 58 a–f appended to `text/260-teil2-abschnitt7.md`, which closes with the VII. Abschnitt on p. 495; new `text/270-teil2-abschnitt8.md` with the VIII. Abschnitt heading (mid-page on p. 495), ch. 59 a–c and ch. 60 a (partial; the last sentence continues on p. 501). Block 19 corrected at its last word: `was` on p. 475 is spaced, so the span now reads `etwas, *was* {p. 476} *der Mensch …*`. Same method as Round 22 (word-level diff against `ocr/`: 151 differences, all accounted for; glyph check for `c` printed for `e` over the whole block, footnotes included; every hit read as `e`). Two misprints logged (p. 479 `prinpiziell`; p. 489 `Mensch zu Mesch`); borderline Sperrdruck calls, the brace list on p. 498 (rendered as an ordered list with `} N. Gruppe.`; no precedent), the line-end hyphen in `Fürsich-Habenwollens` (p. 491) and an ink blot over `will,` (p. 492) in issue #53. Guidelines §5: no new OCR error pattern |
