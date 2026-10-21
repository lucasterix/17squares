# VERDICTS — independent analytic audit of thm:main (RP3) and thm:four (RP4)

Auditor: rp4-audit-analytic (Team A, adversary; did not author the theorems).
Target: `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex`
at producer commit c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6
(sha256 of the file: 0bb38b66d42f28b9d2129b76dd46820f8cd141c38849f674a14bc0bca3266c02;
unchanged at the worktree HEAD d4e75045, which only adds Team A round files).
Method: own re-derivation from `PROBLEM.tex` + accepted FC1 (`DERIVATION.md`,
sections D1-D10), then line-by-line attack of the producer text; own exact
Fraction kernel for all 25 rows (`own_kernel_check.py`, 433/433 PASS, constants
parsed from the TeX tables, no producer code imported or run); explicit chain
run in both grids (`chain_example_F1.py`, 21/21); LaTeX structural check
(`tex_structure_check.py`, no TeX engine available).

Overall: **thm:main SOUND**, **thm:four SOUND**. One textual omission
(item 8, one line, statement unaffected). No counterexample found; none of my
attacks produced a gap. RP3/RP4 remain "audit-pending" until the other two
A-RP workers and master concur; this file is one of the three votes.

| # | Item | Verdict | Key point |
|---|------|---------|-----------|
| 1 | lem:chain, all-T interior, T endpoint, pins | SOUND | Only unsigned tilt enters (box side 1/w, w=|cos|+|sin|); one interior A gives cost >= 2+a+2b > V (no a>=b needed); pins use only end cost >= 1 and h >= b for interior members: endpoint types irrelevant (D1, D2) |
| 2 | lem:chord profile, lengths, endpoint bound | SOUND | Plateau 1/cos t on |u| <= (cos t - sin t)/2, tail (w/2-u)/(sin t cos t), threshold in the tail since (1-H cos t) sin t >= 0; 2 sin t cos t = w^2-1; open K avoids supporting edge lines; even in u, so both signs; t=0 direct (D3). Exact polygon-clip agrees at 40 sample pairs |
| 3 | Four-probe coverage, both lattices | SOUND | Open interval of length >= S with left endpoint off the lattice contains the next lattice point; index >= 0 from c < S, index <= 3 from c+3S > V-1+E >= alpha; reflected lattice is V-c+SZ; finitely many bad c in open W (D5) |
| 4 | Pinning, full window W, strictness | SOUND | W is exactly {c > V-1+E-3S, c < S, c > P_k^+ - Z_k - kS, c < P_k^- + Z_k - kS}; each strict inequality gives |q_k - p_{k+1}| < Z_k for all pinned positions (D6). Full windows recomputed exactly for F1-F13 and C1-C12; displayed widths match exactly; all enclosure directions verified (a,b,S,Z lower; E upper) |
| 5 | Capacities (4,3,3,3), Q*, multiplicities | SOUND | n H <= V < 5H gives 4; one >R chord: nH + R < 4H + R gives 3; pinned >=H plus Q* >R: (n+1)H + R < V gives 2; sum n_j >= 13 counts multiplicities upward, so multiple hits are harmless (D7). On q_3: 3H + 2R = 2V - 5H <= V, no contradiction, hence reflection needed |
| 6 | Reflection/reversal of the same chain | SOUND | Reflection preserves tilts, types, box disjointness, container; same 3 interior squares, same Q*; pins for reflected chain from D2 directly; same generic c; Q* chords at q_3 and V-q_3 with 2q_3 - V > V-2 = 2.6756 > sqrt2 >= w(t*) (D8) |
| 7 | Monotonicity/convexity | SOUND | ell' = 1-2Hw < 0 for H > 1/2; H > V/5 > 0.93, R >= V-4 > 1/2; e'' = H, R > 0; Z_H <= ell_H(w(beta))/2 <= ell_H(w(t))/2 for every T tilt t <= beta (D4) |
| 8 | e_R(w) <= E on [w(delta), w(beta)]; e_R(w(delta)) <= e_H(w(delta))? | REPAIRABLE (text only) | TRUE: e_R - e_H = (R-H)(w^2-1)/2 <= 0 since R < H (5H > V). The proof says "by convexity of e_R and (fourwalls)", but (fourwalls) bounds only e_R(w(beta)); the left end e_R(w(delta)) needs this one-line comparison. Corrected text below. Verified numerically in every row |
| 9 | q_0 > 0, q_3 < V, c > 0 implied? | SOUND | c > V-1+E-3S >= V-4 > 0 (S <= 1, E >= 0); q_3 < 4S <= 4 < V. Neither is load-bearing (coverage only produces a q_j inside some K in [0,V]; lines outside meet nothing). c < S IS load-bearing and is in W (D9) |
| 10 | Exactly-three-T case in thm:four | SOUND | Needs coverage (from W: c < S, c+3S > V-1+E) and pinned >R chords on q_1,q_2,q_3 (from W over all k). S >= b and S > 1/2 are not needed: they served in thm:main only to reduce the max/min over k to k=1/k=3 and to prove nonemptiness, which thm:four hypothesizes directly |
| 11 | Reflected hypotheses, lattice, exact width contradiction F1/F13 | SOUND | F1: c_- = 0.871873853 = V-1+E-3S (binding), so q_3 > V-1+E = 3.675720161, V-q_3 < 0.999879839, 2q_3-V > 2.675840322 > sqrt2. F13: c_- = 0.919170248 binding, q_3 > 3.676719008, 2q_3-V > 2.677838016 > sqrt2. Widths 0.000182707 and 0.000012672 exact |
| 12 | Explicit chain A T T T T (Q* at 5), row F1, both grids | SOUND | T tilt atan(1400/9951) = 8.0083 deg; centres 0.5, 1.44265, 2.32794, 3.21324, 4.09854; c = 0.8719652. Original grid: pinned chords 1.0098, 1.0098 (>= H), 0.7409 (> R); Q*'s K_R = (3.62696, 4.57012) contains only q_3. Reflected grid: Q*'s K_R' = (0.05839, 1.09573) contains only q_0, so n_0 <= 3 and 12 < 13; equivalently Q*'s x-projection (3.53376, 4.66332) misses V-q_3 = 0.99979 |
| 13 | Hypothesis hygiene | SOUND | Used: H<=1, 5H>V, R=V-4H, a<=1/w(delta), b<=1/w(beta), 2+a+2b>V, S>0, S<=ell_H(w(delta)), S<=ell_R(w(beta)), Z_H<=ell_H(w(beta))/2, Z_R<=ell_R(w(beta))/2, E>=max(0,e_H(w(delta)),e_R(w(beta))), W nonempty, 9/2<V<5, 0<=delta<beta<=pi/4. Listed but unused: a>=b, S<=1 (harmless). Used but unlisted: none beyond one-line consequences (item 8; w increasing on [0,pi/4]) |
| 14 | LaTeX structure | SOUND (structural) | Balanced environments/braces/$, all 15 refs defined, 4 arrays shape-consistent; unreferenced labels cor:four, eq:bounds2, eq:chaincond, eq:fourzones, thm:four (harmless); last row of the first table lacks a trailing `\\` (legal). No TeX engine on this machine; not compiled |

## Corrected proof text for item 8 (insert in the proof of thm:four after
"By convexity of e_H and e_R and (eq:fourwalls)")

> For a type A square, `w in [1, w(delta)]` and `e_H(w) <= max(e_H(1), e_H(w(delta))) = max(0, e_H(w(delta))) <= E`.
> For a type T square, `w in (w(delta), w(beta)]` and by convexity
> `e_R(w) <= max(e_R(w(delta)), e_R(w(beta)))`. Since `R < H` and `w^2 >= 1`,
> `e_R(w) - e_H(w) = (R-H)(w^2-1)/2 <= 0`, so `e_R(w(delta)) <= e_H(w(delta)) <= E`,
> and `e_R(w(beta)) <= E` by (eq:fourwalls). Hence every listed interval has left
> endpoint at most `V - 1 + E`.

Optional hygiene (not required): the hypothesis `a >= b` can be deleted from
both theorems; `S <= 1` can be deleted from thm:four.

## Exactly which orientation domains are excluded (conditional on this audit
being confirmed by the other votes and master)

For every row `(delta, beta)` below, with `L <= V = 11689/2500`, no admissible
17-packing has all unsigned tilts `<= beta` (tilts modulo quarter turns, in
`[0, pi/4]`, boundary contact allowed) and at most `m` tilts `> delta`:

* `m = 3` (thm:main): C1 (1/64 rad, 8.28°), C2 (0.5°, 8.28°), C3 (2°, 8.27°),
  C4 (3°, 8.24°), C5 (4°, 8.21°), C6 (4.4°, 8.20°), C7 (4.5°, 8.14°),
  C8 (4.6°, 7.99°), C9 (4.7°, 7.85°), C10 (4.8°, 7.73°), C11 (4.9°, 7.60°),
  C12 (5°, 7.46°).
* `m = 4` (thm:four): F1 (1/64 rad, 8.28°), F2 (0.5°, 8.28°), F3 (2°, 8.27°),
  F4 (3°, 8.24°), F5 (3.5°, 8.23°), F6 (4°, 8.2°), F7 (4.1°, 8.16°),
  F8 (4.2°, 8.12°), F9 (4.3°, 8.08°), F10 (4.4°, 8.04°), F11 (4.5°, 8.01°),
  F12 (4.6°, 7.97°), F13 (4.7°, 7.76°).
* Corollaries (strict, safe direction since `beta` is the exact certified
  rational degree value): at `L <= V`, at most four tilts `> 1/64` rad implies
  some tilt `> 8.28°`; all tilts `<= 8.20°` implies at least five tilts `> 4°`;
  all tilts `<= 8.01°` implies at least five `> 4.5°`. The `m = 3` rows C5-C12
  keep independent value (larger `beta` than the `m = 4` rows at the same
  `delta`).

Why 4.5625 is unchanged: every excluded domain requires ALL tilts `<= 8.28°`
and at most four above `delta`. Nothing is said about packings with one tilt
above `8.28°`, or with five or more tilts above `delta`. E1 (the actual packing
at `U`) has seven squares with tilt about 36.6°/39.8° (float, labelled), so it
lies in no excluded domain (negative control PASS). These are restricted
orientation-domain exclusions, not a universal lower bound; G stays open.

## What an adversary should attack first

The mathematics survived every attack I made; the residual risk is in the
transcendental enclosures behind the nine-digit constants (a,b lower bounds of
1/w, S and Z lower bounds of the chord-window lengths, E upper bound). My own
kernel confirms all of them for all 25 rows, but a third kernel
(rp4-audit-replay) should agree before promotion. Analytically, the only step
where the written text is thinner than the argument is item 8.
