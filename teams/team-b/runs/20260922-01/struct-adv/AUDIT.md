# Internal adversarial audit: TEAM-B-R01-HALFVOID and TEAM-B-R01-MINRED

- Auditor: Team B worker `struct-adv` (not the author). Producer
  `struct-extremal`, evidence at Team B commit `8788a6b` (base `c91f22d`).
  Auditor scripts are stdlib, Fraction-exact, and import no producer code.
- Provenance: transcribed by the spawner from the auditor's final reply (report
  `.md` writes are blocked for subagents). Spawner replayed both scripts: PASS.
- Result: no exact counterexample to any item. Both claims SOUND; one optional
  MINRED repair (drop the archived T1 dependency); one side remark of HALFVOID
  needs one extra line for L < 2h (irrelevant for n = 17).

| Item | Verdict |
|---|---|
| HALFVOID lemma (apex sections) | SOUND |
| HALFVOID lemma (slice at height h, no horizontal edge) | SOUND |
| HALFVOID lemma (per-wall half-void) | SOUND |
| HALFVOID theorem (frame half-void) | SOUND |
| HALFVOID corollary (h0, L <= V) | SOUND |
| HALFVOID side remark (weakened hypothesis sin t >= h - b) | SOUND-WITH-REPAIR (H5) |
| MINRED (1) existence and compactness | SOUND |
| MINRED (2) wall-to-wall chain, width budget | SOUND |
| MINRED (3) global rotation condition | SOUND |
| MINRED (4) least-total-tilt minimizer (a), (b), (c) | SOUND; archived T1 dependency optional (M4) |
| E1V, E1V-5, E1V-78 certificate | CONFIRMED exactly |

## HALFVOID

H1 Triangle claim. A closed unit square with tilt t in (0, 45 deg] and lowest
point at height b has its other vertices at heights b + sin a, b + cos a,
b + sin a + cos a, all >= b + sin t (min(a, 90 - a) = t). If b < h <= sin t no
other vertex enters [0,L] x [0,h), and the slice on [b, b + sin t] is exactly
(y - b)/(sin t cos t), an interval containing [b, h]. The fold tilt is the
relevant angle for all four walls (edge directions make {t, 90 - t} with both
axes). Corner-only squares: the per-wall lemma bounds full-width slices; corner
triangles are removed by min(., L - 2y). Squares meeting the frame but not a
wall's strip meet that trapezoid in a null set. Exact test: 300 random
Pythagorean orientations (incl. negative half-angle tangents), vertex heights,
slice formula at 9 heights, and c(y) <= (y/h) c(h).

H2 Line-slice bound at height h. Family = squares with b_i < h; all tilted, so
none has a horizontal edge; y = h meets each in a vertex (length 0) or through
the interior; relative interiors of chords are disjoint in [0,L], F(h) <= L.
Axis squares with bottom edge on y = h have b = h and are not in the family.
Consistent with STATUS correction 9. The producer's erratum to archived Lemma 1
is confirmed exactly: in E1 squares 2, 6, 9, 11, 12, 16 are exactly
axis-parallel with a horizontal edge on y = 1 (closed-chord sum 6 > U).

H3 Trapezoids (h <= L/2). T_b, T_t, T_l, T_r have pairwise disjoint interiors;
each bound covered(T) <= int_0^h min(F_wall(y), L - 2y) dy uses only that wall's
family; void is summed over disjoint regions; no double counting. The proof
claims void(T) >= psi = L^2 h/(2(L + 2h)) per trapezoid (~45% of |T| at L = V,
h = 0.6686), not "half of each trapezoid". Exact algebra: void identity
cross-checked by independent shoelace areas on 400 exact random (L, h); the
identity (L^2 - n)(L + 2h) - 2L^2 h = L^3 - nL - 2nh certified on a 4x2x2 grid
(multidegree (3,1,1)). Case L < 2h: a square with sin t >= h has width
>= h + sqrt(1 - h^2) >= 2h > L, so cannot fit.

H4 Quantifiers. h in (0, 1/sqrt2], non-strict hypothesis on every square
meeting the OPEN frame dist < h, conclusion L(L^2 - n) >= 2nh. Exact:
h0 = V(V^2 - 17)/34 = 355143625769/531250000000; 2 h0^2 < 1; 6686/10000 in
(h0, 1/sqrt2]; L(L^2 - 17) strictly increasing for L >= 4 and every 17-packing
has L >= sqrt17 > 4. The corollary needs the open interval (equality at h0).
"Within distance 0.6686" means dist < 0.6686. arcsin(0.6686) ~ 41.959 deg (float).

H5 Weakened hypothesis sin t_i >= h - b_i: per-wall step unchanged; the L < 2h
case needs: 2 sin t >= 2h - (L - cos t - sin t) gives L >= 2h + cos t - sin t
>= 2h. Irrelevant for n = 17.

H6 Counterexample attempts (none found). Exact four-wall frames of rows tilted
by t with sin t = h, vertex on the wall, spacing 1/cos t, corner squares on two
walls, L = cos t + sin t + K/cos t, interior filled greedily:

| sin t = h | K | per-strip ratio | per-trapezoid ratio |
|---|---|---|---|
| 20/29 | 2 | 0.992 | 0.909 |
| 20/29 | 3 | 0.994 | 0.921 |
| 3/5 | 2 | 0.962 | 0.912 |
| 3/5 | 3 | 0.971 | 0.924 |
| 5/13 | 3 | 0.951 | 0.939 |

The per-strip constant 1/2 is essentially sharp. 40 seeded random corner-heavy
exact packings (L = 4, h = 3/5): worst ratio 0.61.

H7 Negative controls. E1: square 2 is exactly [0,1]^2, outside the domain for
every h > 0. E1V: 13 squares meet F_{h0} with sin t < h0, outside for every
h in (h0, 1/sqrt2]; exact trapezoid voids at h = 0.6686: bottom 0.451726, top
1.108495, left 0.451726, right 0.666676, all below psi = 1.215442 (reproduces
producer's C5); V^2 - 17 < 4 psi, so the theorem forces E1V to fail the
hypothesis, and it does. FC1 20-box witness and PAIR-WITNESS are relaxations,
not packings (not checked).

## MINRED

M1 Existence/compactness: angles mod 90; containment closed; disjoint interiors
<=> weak support-function separation, preserved along convergent normals
(checked both directions). SOUND.

M2 Wall-to-wall chain: if none, A = squares reachable from W_l via
square-square contacts, B = rest; delta > 0 the minimum over (A,B), (B,W_l),
(A,W_r); shifting B left by eps < delta keeps admissibility, creates no new
contacts, keeps W_b/W_t contacts (no bottom-top chain appears); vertical step
alike; contradiction with a square of side L - min(eps, eps'). Walls never
needed as intermediate links (stronger squares-only chain). Width budget: the
chain's union is connected, x-projection [0,L], sum (cos t + sin t) >= L. SOUND.

M3 Global rotation: max(W(phi), W(phi + 90)) >= s_17 holds for every admissible
packing; both signs of phi checked; continuity finishes. SOUND.

M4 Least-total-tilt minimizer: T continuous on compact M. (a) saturation: a
fitting H of smaller tilt replacing Q_i lowers T. (b) >= 2 contacts: none ->
rotate toward 0; one contact -> translate by eps*nu away, then rotate. (c) exactly
two contacts: if nu_2 != -nu_1, d = nu_1 + nu_2 separates from both; rotate.
"For all separating normals" handles degenerate contacts (vertex-vertex with a
non-unique normal cone; corner contacts with non-antipodal normals); edge-on-edge
has a unique normal. Optional repair replacing archived T1 in (a)'s "some
square is tilted": for 4 <= L < 5 pick x0 in [L-4, 1); half-open squares
[a,a+1) x [c,c+1) are disjoint, each contains exactly one point of (x0 + Z)^2
in [0,L)^2, at most 16 such points, so at most 16 axis-parallel squares fit;
s_17 >= sqrt17 > 4 and s_17 <= V < 5 by E1V. MINRED then has no dependencies.

M5 WLOG remark for proving G follows from M1-M4 plus diagonal reflection.

## E1V (independent)

Rotations cos = (1-r^2)/(1+r^2), sin = 2r/(1+r^2) exact; all vertices in
[0,V]^2; all 136 pairs strictly separated along an exact edge-normal axis; min
wall margin 7.3758e-6 and best-axis gap 1.4952e-5 match the certificate
fractions exactly; no contacts (kills L-A); no square exactly axis-parallel
(c*s != 0; kills L-E); agrees with E1 scaled by V/U within 2e-7 (float,
provenance only). E1V-5: admissible, square 5 max x = V exactly, sin t >= 1/2
(tilt >= 30 deg; kills L-C). E1V-78: pair (7,8) touches exactly (vertex on
edge), all other gaps >= 1.41e-5, folded relative angle 0 < sin < 1/4 <
sin 15 deg (sqrt3 < 7/4; kills L-D). Consequence: s_17 <= V < 5 unconditionally.

## Replay (spawner: both PASS)

    python teams/team-b/runs/20260922-01/struct-adv/adv_e1v_check.py      # VERDICT: PASS (~0.3 s)
    python teams/team-b/runs/20260922-01/struct-adv/adv_halfvoid_check.py # VERDICT: PASS (~5 s)

## Not audited / remaining gap

Float-only discovery statements in the .tex (E1 contact paths; squares 4, 13
pinched); disjointness of HALFVOID's domain from FC1/FF1/M1/SC1 (ledger
question). HALFVOID covers only packings whose near-boundary squares are all
tilted >= ~42 deg; E1-like frames with near-axis wall squares are untouched.
MINRED excludes nothing. G open.
