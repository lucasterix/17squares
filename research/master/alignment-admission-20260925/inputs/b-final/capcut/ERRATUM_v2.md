# capcut — versioned errata v2 (from capcut-adv)

The Team B spawner added this file on 2026-09-25 without a new worker. Its source
is the non-author audit `../capcut-adv/AUDIT.md`. REPORT.md, CALIBRATION.json,
calibrate_v1.py and control_zchord.py at `47a591b2` are unchanged. This file
supersedes only the statements below.

1. **Theorem Z (d), wording.** "Each side contains at least four centres" counts
   u and v on both sides. It means at least two centres OFF the chord on each
   side.
2. **Calibration, omission.** E1V's triangle (5,14,16) has area ≈ 0.273 < 1/2.
   It is not a cap, because it has a second long edge, so it stays in R.
   "S_minus empty" does not mean "no triangle below area 1/2".
3. **Consumer (i), strengthened.** The adversary supplies the argument, and its
   own non-author check is pending. The unaudited master candidate lemma is not
   needed.
   - An interior centre outside G_rem would be the apex of all its triangles, all
     of them caps.
   - Its link would then be the whole hull cycle.
   - Lemma 1's obtuse apex angles force degree ≤ 3, hence n ≤ 4.
   - So for n ≥ 5, in particular n = 17, every interior centre lies in G_rem.
   Whether boundary centres lie in G_rem stays OPEN.
4. **Consumer (ii) [COND-AR], additions.**
   - Cite that E_T ≥ 0 holds for each triangle of R separately.
   - State explicitly that the triangulation is the Delaunay one.
   - Check that ALIGNMENT-RIGIDITY's hypotheses cover R-triangles with a long
     edge or with area < 1/2, such as (5,14,16).
   Until then the conditional statement stays conditional on both A028 and this
   hypothesis check.
5. **OPEN section, bound source.** area(K) ≥ 4π − 2(L − 1) follows from Steiner's
   formula: the disjoint discs of radius 1/2 lie in K ⊕ B(1/2), and
   perim K ≤ 4(L − 1).
6. **Target not met.** Theorem Z holds for arbitrary packings and never uses
   containment in [0,L]². So the brief's containment-sensitive cut restriction is
   NOT delivered. Theorem Z reduces the connectivity question to Z-chord
   exclusion. The containment-sensitive step, excluding Z-chords at n = 17,
   L ≤ V, remains the open target.

Validity and relevance are unchanged: a partial structural result (Theorem Z,
adversary CONFIRMED), no bound change and no k = 7 claim.
