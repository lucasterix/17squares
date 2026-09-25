# capcut-adv AUDIT — B-20260925-014 rev 1 (queue revision 34)

Non-author adversary. Object: `capcut/` at 47a591b2. Own exact code: `adv_calibrate.py` and the two `adv_zchord_*.py` scripts.

## 1. Calibration — CONFIRMED
- The input sha256 matches the pin, and legality is exact (136 pairs, own SAT).
- Hull: b = 10 in the same cycle, with 6 collinear boundary centres.
- Delaunay by exact circumcentres: the same 22 triangles, no ties, strict local-Delaunay checks pass.
- S_minus = ∅. G_rem is one component. The orientation classes and the 17 mixed edges match.
- **Note:** the triangle (5,14,16) has area ≈ 0.273 < 1/2 but is not a cap, so it stays in R.

## 2. Lemma 1 and Theorem Z
- **Lemma 1 — CONFIRMED.** The algebra is correct: H(a,b,2) = 4s − 4 − (a−b)², |a−b| ≤ s−2, hence H ≥ 4.
- **Theorem Z, dual path — CONFIRMED.**
  - The shortest path is simple.
  - Entry and exit edges differ, because an edge lies in at most two triangles.
  - Hull edges are never crossed.
  - The case m = 1 is impossible.
  - The step "{q_j, y} = {q_{j+1}, y′} with q_j ≠ q_{j+1}" is sound.
  - The chord carries only the edge f, so it is crossed once.
- **(d) wording — NEEDS-REPAIR (editorial).** "Four centres per side" includes u and v, so it means only two centres off the chord per side.
- **(c) — CONFIRMED.** K lies in a wedge of opening |α−β| < π/4, or in a strip when α = β.
- **Collinear centres — CONFIRMED.** The control's long edges are pieces of collinear hull sides, ℓ1 ∥ ℓ2, and the strip width² is 1/401.
- **Falsification test:** 5370 exact samples with random flips (889 with caps). No failure; all 3 disconnected cases have valid Z-chords. Coverage is weak.
- **Domain:** Theorem Z holds for arbitrary packings but is **containment-insensitive**, so the brief's containment-sensitive target is unmet.
- **Unsourced OPEN bound:** area(K) ≥ 4π − 2(L−1) is correct, by Steiner with disjoint radius-½ discs and perim K ≤ 4(L−1). The report should add this derivation.

## 3. Consumer and overlap
- **(i) NEEDS-REPAIR (strengthenable).** The unaudited master lemma is not needed.
  - An interior centre outside G_rem is the apex of all its triangles, all caps.
  - Its link is then the whole hull cycle.
  - The obtuse apex angles give degree ≤ 3, so n ≤ 4.
  - Hence at n = 17 every interior centre lies in G_rem.
- **(ii) [COND-AR] labelled — NEEDS-REPAIR.** Three things must be added:
  - cite termwise E_T ≥ 0 on R;
  - name the Delaunay triangulation;
  - show that AR covers R-triangles with a long edge or area < 1/2, like (5,14,16).
- **(iii) CONFIRMED.**
  - It charges E_rem only.
  - It is not the refuted connectivity claim: the side-eight counterexample is exactly a Z-chord.
  - There is no scalar and no k = 7 claim. Spread, η and the Z-exclusion remain OPEN.
- **Overlap:** Lemma 1 is elementary. Theorem Z (disconnection ⇒ Z-chord) is new structural information beyond S2-i/S2-ii, wall-frame and TRIANGLE-AREA. No bound changes.

## Verdict
The calibration and Lemma 1 are confirmed. Theorem Z is confirmed, with editorial repairs. The result is a partial structural theorem (task progress), with no bound gain.

## Resources
About 31 CPU-s and one process at a time. Elapsed 04:56:19Z to about 05:05Z.
