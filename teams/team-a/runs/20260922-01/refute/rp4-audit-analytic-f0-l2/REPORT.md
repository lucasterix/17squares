# Refuter report: rp4-audit-analytic finding item 8 (lens 2, computational)

- Claim ID / approach family: A-RP refuter vote on objection "item 8" raised by
  worker `rp4-audit-analytic` against `thm:four` in
  `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex`.
- Producer and immutable base commit: master, `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6`
  (sha256 of the TeX file `0bb38b66d42f28b9d2129b76dd46820f8cd141c38849f674a14bc0bca3266c02`,
  identical in this worktree and in `git show c91f22d4:<path>`; verified).
- Status: exact-replayed (all checks in this directory pass); this is one
  refuter vote, not a promotion of RP3/RP4.
- Exact domain and quantifiers: the sentence in the proof of `thm:four`
  "By convexity of e_H and e_R and (eq:fourwalls), each lies in [0,V] and has
  left endpoint at most V-1+E", for every type T square (unsigned tilt
  t in (delta, beta], width w = cos t + sin t in (w(delta), w(beta)]) under the
  displayed hypotheses H <= 1, 5H > V, R = V - 4H, 0 <= delta < beta <= pi/4,
  E >= max(0, e_H(w(delta)), e_R(w(beta))), where e_X(w) = 1 - w + X (w^2 - 1)/2.
  Boundary conventions as in the TeX: closed unit squares, pairwise disjoint
  interiors, open interior chords only, container enlarged to side
  V = 11689/2500, tilts unsigned modulo quarter turns.
- Exact statement audited: for every type T square, e_R(w) <= E, hence the
  interval K_R = (p - ell_R(w)/2, p + ell_R(w)/2) of line positions with open
  chord > R has left endpoint <= V - 1 + E.  Sub-question of the auditor:
  is e_R(w(delta)) <= e_H(w(delta))?
- Dependencies: only PROBLEM.tex conventions and elementary calculus. RP3/RP4
  are not used as accepted results (this audits their text). No producer code
  imported or run; constants parsed from the TeX tables by my own parser; the
  producer JSON files are read only as data to cross-check my transcription.

## Verdict

| Field | Value | Why |
|---|---|---|
| objection_valid | **false** | The sentence as written is a complete argument: apply convexity of e_R on [1, w(beta)] (which contains the whole T range); its two endpoint values are e_R(1) = 0 and e_R(w(beta)), and (eq:fourwalls) bounds exactly max(0, e_R(w(beta))) by E. The auditor's "unwritten left end" appears only if convexity is restricted to [w(delta), w(beta)], which the text never asks for. |
| repair_valid | **yes** | The proposed insertion (e_R - e_H = (R-H)(w^2-1)/2 <= 0 since R < H, hence e_R(w(delta)) <= e_H(w(delta)) <= E) is correct under the hypotheses and sufficient. It is not needed, and it uses one more hypothesis (5H > V) than the text's own argument. Inserting it does no harm. |
| severity | **cosmetic** | At most a clarifying clause ("both functions vanish at w = 1") is missing; the same evaluation (e_H(1) = 0) is left unwritten in the proof of thm:main, which the auditor rated SOUND. Statement, proof logic and all 25 certificate rows are unaffected. |

## Derivation (own)

Notation. e_X(w) = 1 - w + X (w^2 - 1)/2, ell_X(w) = w - X (w^2 - 1) for
X in {H, R}. The TeX defines e_H and ell_H in lem:chord and uses e_R, ell_R by
the evident substitution H -> R; the left endpoint of K_R is
p - ell_R(w)/2 <= (V - w/2) - ell_R(w)/2 = V - (w + ell_R(w))/2 = V - 1 + e_R(w),
the same one-line computation as in lem:chord (checked exactly in G1 below).

F0. w(t) = cos t + sin t is strictly increasing on [0, pi/4] (w' = cos t - sin t > 0
    for t < pi/4), w(0) = 1. So type A has w in [1, w(delta)], type T has
    w in (w(delta), w(beta)] which is a subset of [1, w(beta)].

F1. e_X''(w) = X > 0 (R = V - 4H >= V - 4 > 0), so e_H and e_R are convex;
    e_H(1) = e_R(1) = 0.

F2 (the text's sentence, made explicit; uses only what it cites).
    A convex function on a closed interval is bounded above by the larger of
    its endpoint values. For e_R on [1, w(beta)]:
        sup_{[1, w(beta)]} e_R = max(e_R(1), e_R(w(beta))) = max(0, e_R(w(beta))) <= E
    by (eq:fourwalls). Hence e_R(w) <= E for every type T width w. The only
    unwritten step is the evaluation e_R(1) = 0. R < H is not used.
    For type A the identical argument with e_H on [1, w(delta)] and
    max(0, e_H(w(delta))) <= E is what thm:main's proof already does.

F3 (the auditor's route, checked). e_R(w) - e_H(w) = (R - H)(w^2 - 1)/2, which
    is <= 0 for w >= 1 iff R <= H iff 5H >= V. Under 5H > V:
    e_R(w(delta)) <= e_H(w(delta)) <= E; with e_R(w(beta)) <= E and convexity
    on [w(delta), w(beta)] the same conclusion follows. Correct but longer.

F4 (row fact, stronger than needed). e_R'(w) = -1 + R w <= 0 on [1, w(beta)]
    whenever R * w(beta) <= 1. This holds in all 25 rows (largest value
    R * w(beta)^+ = 0.9953 in C12, 0.8692 in F13), so e_R <= 0 = e_R(1) on
    the whole T range in every certified row: the T-side left-endpoint bound
    is V - 1 + e_R(w) <= V - 1, with slack at least E + 0.0049 (F1) up to
    E + 0.022 (C6) against the bound V - 1 + E actually used. The A side is
    the binding one (e.g. F1: alpha_H = 3.675720156 vs V - 1 + E = 3.675720161).

Conclusion. No mathematical defect in statement, proof or certificate rows.
The auditor's own verdict ("statement unaffected, text only") already agrees
that nothing fails mathematically; my finding is that the sentence is also
complete as written, up to the evaluation e_R(1) = 0, so the objection does
not identify an omission. The proposed repair is a valid alternative proof.

## Exact computational checks (fractions.Fraction throughout; no float decisions)

### check_item8.py (428 checks, 0 failures)
Own enclosures: pi by Machin's formula with alternating partial sums (40
terms), sin/cos on [0,1] by alternating Taylor partial sums (24 terms), outward
rounding to denominator 10^40; degrees converted with the pi enclosure;
w enclosures use monotonicity of w. Rows C1-C12, F1-F13 parsed from the TeX
tables; every parsed constant equals the producer JSON value (transcription
cross-check, 9-11 fields per row, data only). Per row:
- K1 (text as written): max(0, e_R(w_beta^-), e_R(w_beta^+)) <= E. PASS x25;
  the max is 0 in every row (e_R(w(beta)) < 0).
- K2 (auditor's item 8): max(e_R(w_delta^-), e_R(w_delta^+)) <= E. PASS x25
  (values between -2.8e-3 and -2.2e-2, all < E).
- K3: e_R - e_H == (R-H)(w^2-1)/2 <= 0 at the four enclosure endpoints and on
  a 65-point rational grid of [1, 1.414214]. PASS x25.
- K4: R * w_beta^+ <= 1 (e_R nonincreasing on the T range). PASS x25.
- K5: H <= 1, 5H > V, 1/2 < R < H <= 1, E >= 0. PASS x25.
- K6 (A twin): max(0, e_H(w_delta^-), e_H(w_delta^+)) <= E. PASS x25.
- F0: w_delta^- >= 1 and w_delta^+ < w_beta^-. PASS x25.
Enclosure directions: e_X is convex, so its supremum over an enclosure
interval [w^-, w^+] is at an endpoint; evaluating both endpoints and taking
the max gives a valid upper bound for the true value; 1 <= w^- is checked.

### chord_examples.py (401 checks, 0 failures) - actual rational-tilt squares
Rows F1, F6, F11, F13. Pythagorean-triple tilts (cos, sin exact rationals),
each certified inside (delta, beta] by w_delta^+ < w <= w_beta^- (F0), three
per row: just above delta (the left end the objection is about; e.g. F1:
cos = 73340/73349, sin = 1149/73349, w = 1.015542 vs w(delta) = 1.015502),
middle, and near beta; plus an A tilt <= delta and tilt zero. Each square is
placed at the right wall (centre V - w/2) and at one interior position.
- G1: alpha_R = p - ell_R/2 equals V - 1 + e_R(w) exactly at the wall, and
  alpha_X <= V - 1 + E in all 40 placements; K_X inside [0, V].
- G2 (independent geometry): the open chord computed by clipping the vertical
  line against the four half-planes |c u + q dy| < 1/2, |-q u + c dy| < 1/2
  equals R exactly at x = alpha_R and at the right end, is > R at
  alpha_R + 1e-9 and < R at alpha_R - 1e-9; the lem:chord profile
  (plateau 1/cos t, tail (w/2-|u|)/(sin t cos t)) equals the clipped chord on
  81 offsets per square. Tilt zero: chord 0 on the supporting edge line and
  1 just inside (STATUS correction 9 respected).
- G3: ell_R(w) >= S, and for the wall square q_3 = c + 3S lies in K_R with
  chord > R at c = c_- + 1e-9, the window midpoint and c_+ - 1e-9, while q_2
  does not: the disputed bound does exactly what the covering step needs.
  Window widths recomputed from (eq:phase4) equal the TeX |W| column exactly
  for the four rows.
- X (labelled out-of-hypothesis): H_x = 23/25 gives 5H_x = 4.6 < V and
  R_x = 2489/2500 > H_x; at the F6 angles e_Rx(w(delta)) ~ +1.96e-3 while
  e_Hx(w(delta)) ~ -3.30e-3, so the auditor's intermediate inequality
  e_R(w(delta)) <= e_H(w(delta)) is FALSE there, yet the text's argument
  max(e_Rx(w_delta^-), e_Rx(w_delta^+)) <= max(0, e_Rx(w_beta^-)) <= E_x holds
  by convexity. This is not a counterexample to thm:four (its hypothesis
  5H > V is violated); it shows the two derivations differ in what they use.

## Reproduction

```
cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260922-01/refute/rp4-audit-analytic-f0-l2
/opt/homebrew/bin/python3 check_item8.py       # expected: ITEM8 EXACT CHECK: 428 checks, 0 failures  (~2 s)
/opt/homebrew/bin/python3 chord_examples.py    # expected: CHORD EXAMPLES: 401 checks, 0 failures     (~5 s)
```
Inputs: the TeX file at c91f22d4 (parsed), producer JSON as data for the
transcription cross-check only. Outputs: `check_item8_results.json`,
`chord_examples_results.json` (all values as exact fraction strings).
Python 3.14 standard library only; never run with -O (no assert-based logic
is relied on anyway; failures are printed and the exit code is nonzero).
Continuum scope: K1-K6 certify the inequalities for the whole tilt intervals
of each row via enclosures and convexity; G1-G3 are exact pointwise examples
(actual squares), not a continuum statement.

## Adversarial checks

- Independence: own enclosures, own parser, own chord clipping; no producer or
  auditor code executed. Auditor's `own_kernel_check.json` was only read to
  see which reading of the sentence they tested (they checked e_R(w(delta)) <= E
  per row and never the [1, w(beta)] route).
- Negative controls: the X example above deliberately breaks 5H > V and shows
  the auditor's intermediate inequality fail while the text's route survives;
  tilt-zero square confirms the open-chord convention at supporting lines.
- E1: this report states no exclusion, so E1 (tilts about 36.6 and 39.8
  degrees per archived data, outside every row's beta) cannot be affected.
- Vulnerable step of my own verdict: the reading "convexity on [1, w(beta)]"
  requires E >= 0, which (eq:fourwalls) supplies via its explicit 0 term, and
  e_R(1) = 0, which is unwritten. If a reviewer insists that every unwritten
  evaluation is an omission, the severity is still cosmetic and either the
  auditor's clause or the shorter one below closes it.
- Optional wording (proposal only; master owns the TeX): after "and
  (eq:fourwalls)" add "(both functions vanish at w = 1, and E >= 0, so on
  [1, w(delta)] resp. [1, w(beta)] each is at most E)".

## Coverage gained and exact remaining gap

No new domain is excluded and no bound changes; the unrestricted lower bound
remains 4.5625 and G stays open. This file is one refuter vote: item 8 does
not identify a defect (severity cosmetic); the auditor's repair is a correct
optional insertion. RP3/RP4 remain `master-proof-audit-pending` until the
other A-RP votes and master's review close. Nothing here depends on RP3/RP4
being accepted.
