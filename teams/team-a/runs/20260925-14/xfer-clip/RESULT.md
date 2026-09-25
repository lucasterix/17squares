# xfer-clip: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_f2125689-e08).

## Summary

xfer-clip (NON-AUTHOR, lens 1 of A-027, pinned 9f56007). Start 04:06:56Z, end 04:10:27Z; one exact process, 0.44 CPU-s. I read the BOUNDARY_TRANSFER.tex section "A clipped cotangent inequality" (sha256 a14c3c99...) before looking at any author code. I did not run the author's check_transfer.py and use none of its output as evidence. Dependencies, with status from control/claims.json at 9f56007: TRIANGLE-AREA is accepted-master-audited; SHORT-NEIGHBOUR is accepted-master-audited (used only through TRIANGLE-AREA); BOUNDARY-TRANSFER is master-proof-audit-pending.

Verdicts: all four items PROVED, which maps to SOUND. No blocking objection.

Item 1: I derived cot alpha_a = (b+c-a)/(4 Delta) myself, so the factor four is correct. The identity sum a*X_a = H = 16 Delta^2 holds, and q = N/(16 Delta) with N = sum min(l^2,2) X_e, the exact expression the proof uses. q >= 1/2 is equivalent to (N > 0 and N^2 >= 4H). On 6394 exact rational triangles, q computed from its definition with signed cot equals the formula every time.

Item 2: the three cases cover everything, and where they meet at endpoints they agree. My checker confirms every decomposition coefficient by coefficient. Case 1 uses my own certificate H0 - 4 = 4x + 4y - (x-y)^2 >= 3(x+y). Case 2 has the exact form N^2 - 4H = N0(N0-4) + 2a(N0-4)t + a^2 t^2 + 4(b-c)^2, with N0 - 7 = (a-1)(7-a). Case 3 has N^2 - 4H = (8/3)s^2 + (8/3)[sum of squared pairwise differences]. Equality holds only at squared sides (1,1,2).

Item 3: the threshold l = sqrt2, long edges and obtuse angles are all handled correctly (the cotangent keeps its sign throughout). Near degeneracy gives q >= 1/(4 Delta), which tends to infinity. A counterexample with q < 1/2 is impossible; the exact minimum is 1/2. A control triangle with squared sides 1, 65/64, 65/64 has q = 7/16, which shows the sqrt2 hypothesis is needed and the all-short case really depends on TRIANGLE-AREA.

Item 4: the weak and strict inequalities fit together exactly. The all-short branch has every edge < sqrt2, and thm:main only needs every edge <= sqrt2.

## Verdicts

### 1. Normalization (cotangent/Heron, factor four, q in side-squared variables): **SOUND**

PROVED. Cosine rule plus 2Delta = sqrt(bc) sin alpha gives cot alpha_a = (b+c-a)/(4Delta). The exact identity a X_a + b X_b + c X_c = H = 16Delta^2 gives Delta = (1/4) sum l^2 cot. Because l^2 - (l^2-2)_+ = min(l^2,2), q = N/(16Delta) with N = sum min(l_e^2,2) X_e, which is the proof's N. The reduction q >= 1/2 <=> (N > 0 and N^2 >= 4H) is an equivalence. The cotangent keeps its sign throughout. On 6394 rational triangles, the definition (signed cot = dot/|cross|) and the formula agree exactly.

Repair or gap: none

### 2. lem:clip (three cases, exhaustiveness, N>0, polynomial decompositions): **SOUND**

PROVED. The cases cover everything: given a >= 1 and c >= 2, b <= 2 is case 1, b >= 2 >= a is case 2, and a >= 2 is case 3. Where two cases meet at an endpoint, they give the same result. Every identity was checked coefficient by coefficient in exact arithmetic. Case 1: N = H0 + (s-2)t, H = H0 + 2(s-2)t - t^2, N^2 - 4H = H0(H0-4) + 2(s-2)(H0-4)t + ((s-2)^2+4)t^2. Nonnegativity on [1,2]^2 follows from H0 - 4 = 4x + 4y - (x-y)^2 >= 3(x+y); the author's partial derivatives 4-2d and 4+2d are also verified. Case 2 in exact form: N^2 - 4H = N0(N0-4) + 2a(N0-4)t + a^2 t^2 + 4(b-c)^2, with N0 - 7 = (a-1)(7-a) >= 0, so the inequality is strict. Case 3: N = 2s and N^2 - 4H = (8/3)s^2 + (8/3)(sum of squared differences) > 0. N >= 4, 7 and 12 in the three cases respectively. Equality holds only at squared sides (1,1,2).

Repair or gap: Optional editorial changes only: state the dropped 4(b-c)^2 term explicitly in case 2, and cite the one-line certificate for H0 >= 4 in case 1.

### 3. Edge cases (threshold, long edges, obtuse, near-degenerate, counterexample attempt): **SOUND**

PROVED. At l = sqrt2 we have p = 0, and lem:clip (c >= 2) and thm:main agree there. Long edges: t is unbounded and every coefficient is nonnegative. Obtuse angles: a negative cot only increases q, and the proof never assumes a sign for cot. Near-degenerate triangles: q >= 1/(4Delta), which tends to infinity; checked exactly for eps = 10^-k with k <= 199. A counterexample with sides >= 1, one side >= sqrt2 and q < 1/2 is impossible by the proof; over 6303 exact hypothesis triangles the minimum of q is exactly 1/2, attained only at the right isosceles triangle. Necessity control: squared sides 1, 65/64, 65/64 give q = 7/16 < 1/2. This is not a packing; it shows the sqrt2 hypothesis cannot be dropped.

Repair or gap: Optional: state q >= 1/(4Delta) in the lemma region.

### 4. prop:localq (all-short case via TRIANGLE-AREA; hypotheses, sqrt2 boundary, weak/strict): **SOUND**

PROVED, conditional on TRIANGLE-AREA (accepted-master-audited). Centre distance >= 1 follows from the inscribed closed disks of radius 1/2. The split between 'some edge >= sqrt2' (lem:clip) and 'all edges < sqrt2' is exhaustive. In the second branch p = 0 and q = Delta; thm:main requires all distances to be at most sqrt2, which is weaker, and its objects are the same (three interior-disjoint unit squares, any orientation, contact allowed). Non-collinearity is assumed. The weak and strict inequalities match.

Repair or gap: none

## Overall

SOUND (lens 1). lem:clip is PROVED; prop:localq is PROVED conditional on TRIANGLE-AREA (accepted-master-audited). BOUNDARY-TRANSFER as a whole stays master-proof-audit-pending until lenses 2 and 3 and B013 come in.

Relevance. Validity stage: the lens-1 audit is complete and there are no objections.

Exact gain against the ACCEPTED scopes: none. The scalar interval 23099/5000 < s_17 <= U is unchanged. The gain is structural: every packed centre triangle, whatever its edge lengths, has q(T) >= 1/2. At the triangle level this removes the old premise that all interior edges must be <= sqrt2.

Remaining gap: the lem:del sign and pairing argument, the Euler/E/I/B identity (lenses 2 and 3), the wall-frame and boundary penalty (Team B), and the global boundary estimate near U. No scalar bound, k=7 closure or optimality claim follows.

E1 control: these are pointwise inequalities that exclude nothing at any L, so they cannot exclude E1. No E1 sweep was run.

Proposed decision: record lem:clip and prop:localq as independently audited SOUND by lens 1.

Full report text (REPORT.txt; the REPORT.md write was refused by the harness): items 1-4 as given in the verdicts. Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-14/xfer-clip/check_clip.py (sha256 8f495c31...). It should print 21 PASS lines, the line 'min q over hypothesis triangles: 1/2', and end with 'ALL PASS'.

## Adversary should attack

Whether the case-1 decomposition stays nonnegative on the whole claimed domain. It needs H0 >= 4 and s >= 2 on [1,2]^2; a >= 1 is essential there. Also whether the thm:main hypothesis (all distances <= sqrt2) covers every non-lemma triangle. My own reading found no gap in either.

## Files written

- xfer-clip/REPORT.txt
- xfer-clip/check_clip.py
- xfer-clip/check_clip.out
