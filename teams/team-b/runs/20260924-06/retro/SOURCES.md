# SOURCES — retro (B-20260923-004 rev 8, known-answer calibration)

Label: verification/infrastructure, zero exclusion content.

Access date for every web source below: 2026-09-24 (reads at about 21:30-21:45 UTC).
Read through the Claude Browser pane: page text only, extracted with in-page
JavaScript (`document.body.innerText`) and not with a summarizer. No screenshot
was taken. No figure, SVG source or coordinate file of any record packing was
opened. Nothing was downloaded, and no external code was run.

## 1. Primary: Squares in Squares (main list), maintained by David Ellsworth

- Title: "Squares in Squares". Byline: SVG, high-precision and other updates by
  David Ellsworth, based on the original compiled by Erich Friedman.
- URL: https://kingbird.myphotos.cc/packing/squares_in_squares.html
- Version pin: this is a web page with no version identifier.
  `document.lastModified` = "09/24/2026 17:18:52", as reported by the server.
- Reading depth: selected entries only, the text of n = 10, 17, 28 and 29.
- Exact phrases for n = 28 (text, not the figure):
  - value "5.82444461667405…", with a lock icon marked "6", meaning a polynomial
    root of degree 6 (the polynomial was not opened);
  - "Rigid.";
  - "Found by David Ellsworth in December 2025, using his modified version of Thomas Schadt's simulated annealing program, starting from randomness."
- n = 29 (optional instance, dropped; see prereg):
  - value "5.93383346267692…";
  - "Found by Thomas Schadt in December 2025, using a simulated annealing program he wrote, starting from randomness.";
  - "Similar to the packing found by Thierry Gensane and Philippe Ryckelynck in April 2004";
  - "Optimized by David Ellsworth in December 2025."
- n = 17:
  - value "4.67553009360455…", with a lock icon marked "18";
  - "Found by John Bidwell in 1998.";
  - "Based on packing found by Pertti Hämäläinen in 1980."
- n = 10:
  - "s = 3 + 1/√2 = 3.70710678118654…";
  - "Found by Frits Göbel in early 1979.";
  - "Proved by Walter Stromquist in 2003."

## 2. Primary: Squares in Squares, older and alternative packings (Ellsworth)

- URL: https://kingbird.myphotos.cc/packing/squares_in_squares__compared.html
- Version pin: `document.lastModified` = "09/24/2026 04:21:57".
- Reading depth: selected entries only, the text of n = 17, 28 and 29.
- **Previous n = 28 record** (this is the HIT threshold):
  - "s = 3 + 2√2 = 5.82842712474619…";
  - "Found by Frits Göbel in early 1979.";
  - a second 3 + 2√2 entry: "Semi-rigid alternative with minimal rotated squares found by David Ellsworth in June 2023.";
  - then the December 2025 entry, 5.82444461667405…, with the same phrase as in source 1.
- n = 29 history:
  - 6 (trivial);
  - 8/3 + 7√2/3 = 5.96649831220388… (Friedman, 1997);
  - 5.96480246752266… (Bidwell, 1998);
  - 5.93434180499654… (Gensane and Ryckelynck, April 2004);
  - 5.93388579981302… (Schadt, December 2025, "starting from randomness");
  - 5.93383346267692… ("Optimized by David Ellsworth in December 2025.").
- n = 17 history:
  - 4 + 1/√2 = 4.70710678118654… (Göbel, early 1979);
  - an "Alternative with minimal rotated squares" at the same side;
  - 7/3 + 5√2/3 = 4.69035593728849… ("Found by Pertti Hämäläinen in 1980.");
  - 4.68012531131999…, lock icon "16" ("Symmetric version found by David W. Cantrell in September 2023."; "Didn't set an overall record, but is the best known symmetric packing.");
  - 4.67553009360455… ("Improved by John Bidwell in 1998.").

## 3. Second primary source for the previous n = 28 record: Friedman's own page (archived)

- Erich Friedman, "Squares in Squares", archived by the Internet Archive on 2023-05-30.
- URL: https://web.archive.org/web/20230530194618/https://erich-friedman.github.io/packing/squinsqu/
  (the snapshot is linked as "original" from source 1).
- Reading depth: caption text of n = 10, 17 and 28 only; the images were not viewed.
- n = 28: "s = 3 + 2 √2 = 5.828+", "Found by Frits Göbel in 1979."
- n = 10: "s = 3 + 1 / √2 = 3.707+", "Proved by Walter Stromquist in 2003."
- n = 17: "s = 4.675+", "Found by John Bidwell in 1997." Source 1 gives 1998. The year
  discrepancy is recorded and not resolved; it does not matter here.
- This snapshot predates December 2025, so it independently confirms that
  3 + 2√2 was the n = 28 record before the Ellsworth packing.

## 4. Secondary (not re-read here): Sam Burns, n = 17 at 4.6776482950

- Pinned by Team B cons-frame (`teams/team-b/runs/20260924-05/cons-frame/SOURCES.md`, item 1):
  Sam Burns, "n=17 Square Packing: A Near-Record Arrangement", 2026-08-05,
  https://sam-burns.com/posts/n17-square-packing-near-record-arrangement/
- It is used only as the step-0 table entry. The value is not on the Ellsworth pages.

## Evidence levels

Every value above is **public release, maintained list**. Neither page gives a
peer-reviewed proof of the records. Stromquist's proof of s(10) = 3 + 1/√2 is
cited from the pages; the paper itself was not read. We do not verify the n = 28
record geometrically. For this experiment it is a scalar threshold only
(REDISCOVERY: float L <= 5.82444461667405 + 1e-6). The HIT threshold 3 + 2√2 is
compared exactly in Q(√2).

## Blindness

- No figure, SVG, coordinate listing or "Explore group" link was opened for n = 28 or n = 29.
- The Browser pane rendered the pages, but no screenshot was taken, so the worker never saw them.
- Only the text strings quoted above were read.
