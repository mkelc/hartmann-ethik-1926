# Transcription Guidelines

**Status: APPROVED by the maintainer, 2026-12-16. Changes from here on require a
documented decision (issue + commit).**

These rules bind every contributor, human or AI. When in doubt: the scan decides, and
doubt itself goes into an issue rather than into silent judgment calls.

## 1. Character of the edition

- **Lightly normalized reading edition.** We reproduce the wording and pagination of the
  first edition (1926) faithfully — not a critical edition, but also not a facsimile in
  letters.
- **Orthography: preserve by default, adapt with care.** The 1926 spelling (pre-1996
  standard German: `daß`, `muß`, `bewußt`) is kept as the baseline — it is uniform and
  familiar from older books. Where a spelling deviates so strongly from today's usage
  that it trips the reader (isolated archaisms, obsolete variants), it is cautiously
  adapted — and **every adaptation is logged in [`CORRECTIONS.md`](CORRECTIONS.md)**.
  Wording, word order and morphology are never touched.
- **Printing errors of the original are corrected** — and **every correction is logged
  in [`CORRECTIONS.md`](CORRECTIONS.md)** (page, printed reading, corrected reading).
  The enemy is not correction but *silent* correction: nothing changes without a trace.
- **The scan is authoritative.** Every dispute about wording is settled by looking at
  `scan/hartmann-ethik-1926-google-scan.pdf`, never by memory or by later editions.

## 2. Fraktur conversion

- Long s (`ſ`) → `s`. All Fraktur ligatures (ch, ck, tz, ſt, …) are resolved to their
  plain letter sequences.
- **Spaced-out emphasis (Sperrdruck) → `*…*`.** Fraktur marks emphasis by letter
  spacing; in the Markdown source it is written as emphasis (`*gesperrt*`). Since ALL
  emphasis in the source text is Sperrdruck, the build renders `*…*` as true letter
  spacing in PDF/EPUB — period-faithful and unambiguous.
- **Antiqua passages → `[…]{.antiqua}`.** Foreign words and phrases set in Antiqua
  within the Fraktur text (e.g. `[nil admirari]{.antiqua}`, `[a priori]{.antiqua}`)
  are marked with this Pandoc span. The build renders them in *italics* — the modern
  convention for foreign phrases, which is exactly what the Antiqua type change
  signalled in 1926. Greek passages keep their own script and need no markup.
  Each original distinction thus maps to its own modern device: Sperrdruck → spacing,
  Antiqua → italics; the two never collide.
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
- Quotation marks as printed (`„…“`), dashes as printed (–/—).

## 4. Editorial interventions

Three interventions are allowed, nothing else:

1. **Correction of obvious misprints** — logged in `CORRECTIONS.md`.
2. **Cautious orthographic adaptation** of strongly antiquated spellings (see section 1)
   — logged in `CORRECTIONS.md`.
3. **Editorial notes**, very sparingly, in the form `{ed.: …}` — e.g. for illegible
   spots: `{ed.: unreadable in scan}`.

`CORRECTIONS.md` ledger format: one row per intervention —
`| p. 123 | printed reading | edition reading | misprint ∣ orthography |`.
If it is unclear whether something is a misprint or Hartmann's intention: do **not**
correct; open an issue instead.

Not allowed: silent changes of any kind — completion, normalization, reordering.

## 5. Known OCR error profile (extend as found)

The raw layer (`ocr/`) comes from the scan's embedded Google OCR. Known systematic
errors to watch for during proofreading:

| Pattern | Example | Correct |
| --- | --- | --- |
| `tz` read as `z`/`s`/`k`/`ß` | `gesest`, `Saz`, `lekte`, `Säße` | `gesetzt`, `Satz`, `letzte`, `Sätze` |
| `ck` read as `d`/`đ`/`ct` | `erweden`, `aufdeđen`, `ausstrect` | `erwecken`, `aufdecken`, `ausstreckt` |
| `ſ`/`f` confusion | `fich`, `Ausgabe` | `sich`, `Aufgabe` |
| `A`/`Al` read as `M`/`Æ`/`W`, or the `A` or an `l` dropped | `Mernächsten`, `Aten`, `Ms ob`, `Wternative`, `le Frage`, `As Reinheit`, `Algemeinheit`, `Me echte` (p. 737) | `Allernächsten`, `Alten`, `Als ob`, `Alternative`, `Alle Frage`, `Als Reinheit`, `Allgemeinheit`, `Alle echte` |
| Sperrdruck emphasis lost entirely | `Schöp-serische` | restore from scan as `*…*` (page images at 200 dpi minimum — 120 dpi does not resolve letter spacing) |
| Library stamps/handwriting read as text | `346503 JUL 17 1929` | delete |
| Line-order glitches around dashes | — | restore sentence order from scan |
| Asterism (three stars in a triangle, a section break inside a chapter) read as one to three lines of `*` | `*` / `*` / `*` (pp. 730–743) | `⁂` on its own line between blank lines (form of the asterism: issue #63) |
| Words run together in gesperrt passages | `Worandennleben` | `Woran denn leben` |
| `tz` read as `h`/`g`/`b`/`ß`, often yielding a *valid* word | `ersehen`, `einsehen`, `ansehen`, `Aussehen` (p. 576; the same string stands for `Aufsehen` in the `ſ`/`f` row), `Gegensäge`, `plöglich`, `Gesebeserkenntnis`, `Schäße`, `Durchsehende` (p. 676), `einseht` (p. 678), `-gesehen` in compounds (`Naturgesehen`, `Sollensgesehen`, `Seinsgesehen`, `Modalgesehen`, pp. 691–727), `umzusehen` (p. 701), `anzusehen` (p. 710), `durchzusehen` (p. 721), `Sicheinsehen` / `sich-Einsehen` (pp. 701–711), `durchſehenden` (p. 731), `entgegensehen` (p. 745) | `ersetzen`, `einsetzen`, `ansetzen`, `Aussetzen`, `Gegensätze`, `plötzlich`, `Gesetzeserkenntnis`, `Schätze`, `Durchsetzende`, `einsetzt`, `-gesetzen`, `umzusetzen`, `anzusetzen`, `durchzusetzen`, `Sicheinsetzen` / `sich-Einsetzen`, `durchsetzenden`, `entgegensetzen` |
| `ſ`/`f` confusion yielding a *valid* word (check the sense, then the crossbar) | `ausgehen`, `Aussehen`, `reist`, `herauslangen`, `ausgelesen`, `wirst`, `auszuwerfen`, `Ausstellung`, `aushalten`, `aus Kosten`, `Reise` (p. 664), `aus` (p. 671), `auszustehen` (p. 674), `austaucht` (p. 697), `ausgehoben` (p. 741), `herausbeschworen` (p. 745) | `aufgehen`, `Aufsehen`, `reift`, `herauflangen`, `aufgelesen`, `wirft`, `aufzuwerfen`, `Aufstellung`, `aufhalten`, `auf Kosten`, `Reife`, `auf`, `aufzustehen`, `auftaucht`, `aufgehoben`, `heraufbeschworen` |
| `ck` read as `ď`/`c`/`ct`/`t`, `k` as `f` (then sometimes yielding a *valid* word) | `zurüď`, `Ausdruď`, `erwect`, `Zwede`, `natten` (p. 621), `Wellenfreisen`, `fein` (p. 619), `fonkrete` (p. 739) | `zurück`, `Ausdruck`, `erweckt`, `Zwecke`, `nackten`, `Wellenkreisen`, `kein`, `konkrete` |
| `k` read as `l` (yielding a *valid* word), as `t`, or as `Il` | `Altprobleme`, `Altmoment` (p. 660), `Stalen`, `Ilar` (p. 735) | `Aktprobleme`, `Aktmoment`, `Skalen`, `klar` |
| `n` read as `r`, yielding a *valid* word | `nurmehr` (p. 554) | `nunmehr` |
| `tz` read as `ß`/`v`/`nt`/`g`/`y`/`i` (further forms; `g`, `h` and `i` again yield *valid* words) | `nüßen`, `schäßen`, `Durchsevens`, `Gesent`, `Verlegung` (also p. 745), `sehen` (also pp. 740, 741), `übersehen`, `Vorausseyung`, `Seht` (p. 636), `seit` (p. 632), `Wertverlegung` (p. 683) | `nützen`, `schätzen`, `Durchsetzens`, `Gesetzt`, `Verletzung`, `setzen`, `übersetzen`, `Voraussetzung`, `Setzt`, `setzt`, `Wertverletzung` |
| `I` read as `F`; Latin letters replaced by look-alike Cyrillic; Greek letters replaced by look-alike Latin `o`, `v`, `a`, `s` (whole Greek words too) or by Cyrillic (`Г` for `Γ`, p. 733); conversely, short Fraktur words standing next to Greek read as Greek | `Fhre`, `Frrwege`, `Кар.`, `voῦs`, `εὔλoγoν`, `nanía`, `Ev`; `αυς`, `Δαβ`, `απ.` | `Ihre`, `Irrwege`, `Kap.`, `νοῦς`, `εὔλογον`, `κακία`, `ἕν`; `aus`, `Das`, `an.` |
| Misprints of the print silently normalised by the OCR, so that the word diff against `ocr/` shows nothing | `Aristoteles`, `Ansaz`, heading letter `c)`, `Vertragsverhältnisses`, `Partei`, `lenkt`, `Seele`, `parsimoniae`, `Freiheit`, `einzige` where the print has `Atistoteles` (p. 408), `Ausatz` (p. 443), `o)` (pp. 459, 683, 718), `Vertragsverhältnlsses` (p. 505), `Partci` (p. 525), `lcnkt` (p. 629 note), `Secle` (p. 639), `parʒimoniae` (p. 656, Antiqua), `Freihcit` (p. 680), `einzlge` (p. 720) | transcribe the corrected word but log the misprint in `CORRECTIONS.md`; read every word on the image, not in the OCR |
| Pencil marks and specks of the library copy read as characters | `✓ aktuell`, `Phänomene \| und`, `séelischen`, `lUrsprünge` | delete; check the word on the image |
| Capital misreads: `I`→`J`/`H`, `Z`→`S`, `V`→`B`, `H`→`Q`; rarer: `K`→`H`, `T`→`L` (also in headings), `Z`→digit `3` or `B`, `G`→`S`, `O`→`D` (so far only in `a. a. O.`, regularly in footnotes), `Q`→`D`, `W`→`V` | `Jhr`, `Heenträger`, `Swede`, `Bgl`, `Qartmann`, `Hausalnexus`, `Leleologische`, `3wede`, `Bu ihm`, `Säbe`, `a. a. D.`, `Duintessenzen`, `Vertrichtung` | `Ihr`, `Ideenträger`, `Zwecke`, `Vgl.`, `Hartmann`, `Kausalnexus`, `Teleologische`, `Zwecke`, `Zu ihm`, `Gäbe`, `a. a. O.`, `Quintessenzen`, `Wertrichtung` |
| Lowercase `v` read as `b` (once as `d`) | `bor`, `unbertauschbar`, `dor` (p. 712) | `vor`, `unvertauschbar`, `vor` |
| Inter-word spaces lost in tightly set lines (not only in Sperrdruck) | `dermenschlichen`, `Wohat`, `imWertgefühl unsererZeit` | `der menschlichen`, `Wo hat`, `im Wertgefühl unserer Zeit` |
| Running heads, page numbers and signature marks read as body text | `3. Kap. Der berechtigte Sinn des Normativen. 29`, `Hartmann, Ethik. 3`, `3*` | delete (page number goes into the `{p. N}` marker) |
| Dashes read as `-`, dropped, or the phrase between a dash pair torn out onto separate lines | `das Bewußtsein des und damit … Gebotes -`, `kontemplativ, so ist` | restore `—` and word order from scan |
| Quotation marks: opening `„` lost or read as `,,`; closing mark detached | `ihre geltenden Wahrheiten"`, `,,Lehre "` | `„geltenden Wahrheiten“`, `„Lehre“` |
| Footnote markers fused with the word or lost; footnote text run into the body | `zustande1)`, `wird²)` | `zustande[^p49n1]`, footnote text after the paragraph |
| Antiqua not distinguished from Fraktur | `a priori`, `posterius`, `cf.` | `[a priori]{.antiqua}` etc. — check every Latin word on the image |
| Labels and caption of a figure read into the body text, even into the middle of a word divided at the line end | `Syn- (ὑπερβ.) Fig. 3. these`, `ἀρετή A B … L B κακία (ἔλλ.)` (p. 519) | delete; describe the figure in an `{ed.: …}` note after the sentence that refers to it (form of figures: issue #49) |
| Superscript edition numbers fused with the title or dropped; likewise other superscripts (exponents, ordinal endings) | `Metaphysik der Erkenntnis2 1925`, `Metaphysik der Erkenntnis S. 257`, `1010` (p. 622), `n + 1tes` (p. 622) | `Metaphysik der Erkenntnis² 1925`, `… Erkenntnis² S. 257`, `10¹⁰`, `[n]{.antiqua} + 1^tes^` — check the footnote or line on the image |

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
