# RESULT p2-s16-e1open (plan item S1.6: E1 open-type word theorem), 27 Sep 2026 07:25 CEST

Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open (STATE.md, MANIFEST.json, tex/, cert/,
checker/, code/, runs/). Three attempts: 26 Sep 20:01-21:05, 22:57-02:30 (both killed by the account usage limit), 27 Sep
03:53-07:25. No packing with side < U was found or computed (no ALERT).

## Gate report
E1 open type:
- **Windows (frame, rel) vs |theta-theta0|.** There is one common window W* for the five relative block angles and the nine
  frame tilts. Guaranteed per slab (VERIFIZIERT-EXAKT, printed by the second checker, tex Table 2):
  - Chain side (any phi7): |theta-theta0| = 0.8 / 1.3 / 1.8 / 2.8 / 3.8 / 4.8 / 5.8 / 7.8 / 8.8-28.8 deg gives
    1/4 / 2/5 / 1/2 / 3/4 / 1 / 3/2 / 2 / 5/2 / 3 deg (2 deg on [79,80]).
  - Pocket band (phi7 in [30.5, min(42.75, theta-5)]): theta [35,36] 1 deg, [36,37] 3/4, [37,39] 1/2, [39,40] 2/5,
    [40,41] 1/4, [41,43] 1/5, [43,44] 1/6, [44,45] 1/8, [45,48] 1/10 (max 1/3).
  - Low part (phi7 <= 30.5): at least 1/5 deg, and at least 1 deg for theta <= 26.
  - Near field [48,52] x [30.5,42.75]: 1/50 to 1/10 deg (1/50 near E1 and along the soft direction phi7 > phi7^0).
  - Upper strip phi7 in (42.75, theta-5]: 1/10 deg (theta <= 49.5) or 1/20 deg.
- **Covered theta range.** theta in [10,80] deg with 5 <= phi7 <= theta-5 deg. Before this attempt it was
  [35,80] x [30.5,42.75] with windows <= 1/10.
- **Handover to SEMI-E1.** N_H consists of 179 node boxes (1/16 x 1/16 deg, window 1/50 deg) with theta-theta0 in
  [-0.383, +0.039] deg and phi7-phi7^0 in [-0.077, +1.564] deg. 600 handover certificates (31,200 coordinate tests)
  localise all 26 core centre coordinates to within 0.029 (checker: 0.0295) < 3/100 for L <= U_HI + 1/1600
  (< U + 1/1000). SEMI-E1 Theorem C then closes the case. Theorem C is now unconditional: STRUT-4 and SLIDE-4 are
  discharged.
- **Nodes.** 175,458 tree nodes and 281,220 node certificates over six domains.
- **Second checker.** checker/check_e1v3.cpp (C++, independent of the arb primary) gives ALL VERIFIED, exit 0, on
  far_chain, far_pocket, far_low, near, near_up and wide. Negative controls: 28/28 as expected.
- **Status.** The theorem is BEWIESEN modulo the VERIFIZIERT-EXAKT computations. The corollary (no 17-square packing with
  L < U in the type) holds modulo SEMI-E1 Theorem C.

## What is proved

**Theorem (open-type E1 word theorem, tex/e1_open.tex Thm 5.5).** Status: BEWIESEN modulo VERIFIZIERT-EXAKT computations.

Setting: closed unit squares, disjoint interiors, contact allowed, signed angles in E1's fixed normal form.

T_E1(W*) is the set of packings with the following properties. There may be any number of squares and any side L:
- they contain the 16 non-rattler squares of E1's word;
- the 19 open forcing cells of E1's contacts hold;
- hub block angle theta = phi8 is in [10,80] deg;
- pocket angle satisfies 5 <= phi7 <= theta-5 deg;
- the five relative block angles (a tree with hub S8) and the nine frame tilts are at most W*(theta,phi7).

W* is the largest window of the checker-verified cells containing (theta, phi7). Every P in T_E1(W*) satisfies one of:
- L >= U + 5e-6; or
- (theta, phi7) lies in N_H, and L <= U_HI + 1/1600 implies delta_id(P) <= 3/100.

**Corollary (Cor 5.6).** Status: BEWIESEN modulo VERIFIZIERT-EXAKT computations here and in S1.2a/b/c and S1.3. No
packing of 17 unit squares in a square of side L < U contains E1's word in T_E1(W*).

## Certificates (checker v3, all exit 0)

| domain | roots/cells | nodes | node certs | primary CPU (s) | window |
|---|---|---|---|---|---|
| far_chain [52,80] | 28 | 34 | 238 | 1 | 1/10 |
| far_pocket [35,48] x [30.5, min(42.75,t-4)] | 91 | 18,933 | 27,501 | 1,417 | 1/10 |
| far_low [10,3215/64] x [5, min(30.5,t-4)] (new) | 741 | 845 | 3,070 | 83 | 1/10 |
| near [48,52] x [30.5,42.75] (600 H certs) | 595 | 74,283 | 129,859 | 8,180 | 1/50-1/10 |
| near_up 42.75 <= phi7 <= theta-5 (new) | 110 | 412 | 1,004 | 31 | 1/20, 1/10 |
| wide (new; far field, low region, chain) | 191 | 80,951 | 119,548 | 6,787 | 1/8-3 deg |

Checker logs are in runs/final12_v3_*.log and runs/final13_v3_wide.log. Negative controls are in
runs/negctl3_final13.log. The FLOAT cross-check is in runs/float_validate3.json: 1,913 samples, 0 violations.

## Changes in attempt 3
- **Type extended.** theta went from >= 35 to >= 10. phi7 went from [30.5,42.75] to [5, theta-5], through:
  - the new domains far_low (741 roots) and near_up (110 cells);
  - the phi7-independence of the chain model, with the checker verifying that the near chain cells alone cover
    [3215/64, 52].
- **Windows grow with |theta-theta0|.** 191 wide cells, windows 1/8 to 3 deg; this is the mechanism the task asked for.
- **Checker v3.** Adds the domains far_low, near_up (strip coverage) and wide (region and window checks, per-slab
  profile). Guards: frame angles 0.12 rad, relative angles 0.5 rad (see corrections). Subdivision depth 14.
- **Corollary is unconditional.** SLIDE-4 was discharged, per the s13-semi RESULT.
- **tex updated.** Type, domain facts for W <= 3 deg, Definition 5.1, Lemma 5.2 (coverage), the theorem proof, the new
  Section 6 (wide windows), and the results section.

## Open (OFFEN)
- **Angular gap near E1.** Packings in the SEMI angular region with deviations between W* (1/50 to 1/10 deg) and 0.03 rad
  are not covered here. They are covered by SEMI-E1 only if their positions are already within 0.03. This needs a
  localisation lemma for larger windows, or an angle-only SEMI-E1.
- **Outside the type.**
  - theta - phi7 < 5 deg, i.e. the face-to-face 8|7 word. The pb forcing cell is incompatible with disjointness at
    phi7 = theta.
  - phi7 < 5 deg, and theta outside [10,80] deg.
  - Deviations above W* anywhere: the global layer must localise to W*.
- **Pocket band near theta0.** The band theta in [45,48] has only 1/10 guaranteed; cells with margin < 0.01 were not
  attempted.
