# Refuter report — rp4-audit-analytic item 8, lens 1 (analytic re-derivation)

- Claim ID / approach family: A-RP (adversarial refuter vote on an audit objection); no new claim, no `claim.json`.
- Producer and immutable base commit: master `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex`
  at `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6` (read from the worktree; content identical at HEAD).
- Objection under review: `teams/team-a/runs/20260922-01/rp4-audit-analytic/VERDICTS.md`, item 8
  ("e_R(w) <= E on [w(delta), w(beta)]; e_R(w(delta)) <= e_H(w(delta))?"), auditor verdict REPAIRABLE (text only),
  with the proposed insertion quoted there.
- Status: **refuter verdict delivered** (see below). Labels of my own work: PROVED for the algebraic derivation;
  COMPUTED_RIGOROUS for the 13 F rows (exact `fractions.Fraction`, whole enclosures, no sampling).
- Exact domain and quantifiers: the sentence in the proof of `thm:four`
  "By convexity of e_H and e_R and (eq:fourwalls), each lies in [0,V] and has left endpoint at most V-1+E",
  quantified over every type A square (unsigned tilt in [0,delta], width w in [1,w(delta)]) and every type T
  square (unsigned tilt in (delta,beta], width w in (w(delta),w(beta)]) of a packing of seventeen closed unit
  squares with pairwise disjoint interiors in [0,V]^2 (V = 11689/2500; boundary contact allowed; tilts modulo
  quarter turns in [0,pi/4]), under the displayed hypotheses of `thm:four`, in particular
  (eq:fourwalls) E >= max(0, e_H(w(delta)), e_R(w(beta))), H <= 1, 5H > V, R = V - 4H.
- Dependencies: `PROBLEM.tex` definitions; `lem:chord` as written (its chord profile is item 2 of the audit,
  not re-audited here; only its one-line left-endpoint computation is re-derived below because item 8 needs it).
  Nothing from RP3/RP4 is used as an accepted fact; this report decides only whether one proof step is written
  correctly.

## Verdict

| Question | Answer |
|---|---|
| Is the mathematical assertion of the step true? | Yes (proved below; exact check 222/222 over all 13 F rows). |
| Does the objection identify a genuine gap in the proof as written? | **No.** The two cited ingredients, convexity of e_R and (eq:fourwalls), close the step by themselves when convexity is applied on [1, w(beta)], the interval that contains every type T width; the left endpoint value there is e_R(1) = 0, which is exactly the "0" inside the max of (eq:fourwalls). No comparison of e_R with e_H and no value e_R(w(delta)) is needed. This is the same convention the proof of `thm:main` writes out explicitly ("on 1 <= w <= w(delta) its maximum is attained at an endpoint"), where the "0" in (eq:bounds2) plays the identical role. |
| Is the auditor's proposed repair correct and sufficient? | Yes, it is correct mathematics and sufficient, but it is not necessary: it uses a second (also valid) route via e_R <= e_H, relying on R < H, which the proof establishes two sentences earlier. It may be inserted without harm; a shorter clarification (below) is enough. |
| Severity | **cosmetic**: the text does not name the interval on which convexity is applied, and e_R is never displayed as a definition (only e_H is). Neither affects statement, hypotheses, certificate rows or the logic. |
| objection_valid | false |
| repair_valid | yes (valid and sufficient; non-minimal and unnecessary) |

## Derivation (from PROBLEM.tex and the accepted setup; original)

Conventions. A packing is seventeen closed unit squares with pairwise disjoint interiors inside [0,L]^2,
L <= V, enlarged to [0,V]^2; boundary contact is allowed. The unsigned tilt t of a square is taken modulo
quarter turns in [0, pi/4]; w(t) = cos t + sin t is its horizontal and vertical width.

Fact W. w(0) = 1, w(t)^2 = 1 + sin 2t in [1,2], so w in [1, sqrt2]; w'(t) = cos t - sin t > 0 on [0, pi/4),
so w is strictly increasing on [0, pi/4]. Hence: tilt in [0,delta] <=> w in [1, w(delta)];
tilt in (delta, beta] <=> w in (w(delta), w(beta)], and in particular w in [1, w(beta)].

Fact K (the one line of `lem:chord` that item 8 needs, re-derived). For a constant 0 < C <= 1 (C = H or
C = R) put ell_C(w) = w - C(w^2-1) and e_C(w) = 1 - w + C(w^2-1)/2, and let
K_C = (p - ell_C(w)/2, p + ell_C(w)/2) where p is the centre coordinate along the chain axis. Since the
square lies in [0,V]^2 and has width w in that direction, w/2 <= p <= V - w/2. Therefore
    p - ell_C(w)/2 <= V - (w + ell_C(w))/2 = V - w + C(w^2-1)/2 = V - 1 + e_C(w).
(Check: V - 1 + e_C(w) = V - 1 + 1 - w + C(w^2-1)/2.) The lemma displays this for C = H; the identical line
gives it for C = R, which is how the proof of `thm:four` uses it. Also 0 < ell_C(w) <= w on [1, sqrt2]
(C(w^2-1) >= 0, and ell_C(w) >= w - (w^2-1) = 1 + w - w^2 >= sqrt2 - 1 > 0), so K_C is inside
[p - w/2, p + w/2] and hence inside [0,V]: this is the "each lies in [0,V]" half of the sentence.

Fact C (convexity). e_C''(w) = C > 0, so e_C is convex on the real line; and e_C(1) = 0.

Step as written, type T squares. Let Q be a type T square, width w. By Fact W, w in [1, w(beta)].
By Fact C and convexity on the interval [1, w(beta)],
    e_R(w) <= max(e_R(1), e_R(w(beta))) = max(0, e_R(w(beta))) <= E,
where the last inequality is (eq:fourwalls) verbatim: E >= max(0, e_H(w(delta)), e_R(w(beta))). By Fact K
the left endpoint of K_R is at most V - 1 + e_R(w) <= V - 1 + E. QED for the T squares.

Step as written, type A squares. Identical with C = H and w in [1, w(delta)]:
e_H(w) <= max(e_H(1), e_H(w(delta))) = max(0, e_H(w(delta))) <= E by (eq:fourwalls). This is literally the
argument the producer wrote in the proof of `thm:main`, whose covering argument the proof of `thm:four`
says it reuses "without change".

Conclusion on the objection. The auditor's reading applies convexity on the T-range (w(delta), w(beta)]
itself and then needs the left value e_R(w(delta)), which (eq:fourwalls) does not list. That reading is
possible but is not what the cited ingredients require: the "0" in the max of (eq:fourwalls) is precisely the
endpoint value e_R(1) = e_H(1), and it has no other function in the theorem. Under the natural reading
(the one made explicit in `thm:main`), "By convexity of e_H and e_R and (eq:fourwalls)" is a complete
justification. So the step is fine as written; the only improvement is to name the intervals.

Auditor's alternative route (verified). e_R(w) - e_H(w) = (R - H)(w^2 - 1)/2 exactly. R - H = V - 5H < 0
because 5H > V is a hypothesis; w^2 - 1 >= 0 on [1, sqrt2]. Hence e_R <= e_H on [1, sqrt2], so
e_R(w(delta)) <= e_H(w(delta)) <= E, and with e_R(w(beta)) <= E from (eq:fourwalls) the convex maximum
over [w(delta), w(beta)] is <= E. Correct and sufficient. The proof already states 1/2 < R < H <= 1 in the
same paragraph, so the repair introduces no new dependency. It is a detour, not a missing step.

Side fact (exact, all 13 rows). w(beta) < 1/R in every certified row, so e_R'(w) = Rw - 1 < 0 on
[1, w(beta)]: e_R is decreasing there and e_R(w(beta)) < 0. Consequently the term e_R(w(beta)) in
(eq:fourwalls) is never active for the certified rows (E equals the rounded-up e_H(w(delta)) in every row),
and for the T squares E >= 0 alone would suffice. This is informational; the proof does not rely on it.

Recommended optional wording (shorter than the auditor's insertion; either is fine):
"By convexity of e_H on [1, w(delta)] and of e_R on [1, w(beta)], with e_H(1) = e_R(1) = 0, and
(eq:fourwalls), each lies in [0,V] and has left endpoint at most V - 1 + E."
Optional hygiene: display e_R(w) = 1 - w + R(w^2-1)/2 next to e_H in `lem:chord`, and state the
left-endpoint bound there for a general constant 0 < C <= 1 (the proof of `thm:four` uses it for C = R).

## Reproduction

- Exact checker: `teams/team-a/runs/20260922-01/refute/rp4-audit-analytic-f0-l1/check_item8.py`
  (standard library only, `fractions.Fraction` throughout; no producer code imported or run).
  Command (from the worktree root):
  `/opt/homebrew/bin/python3 teams/team-a/runs/20260922-01/refute/rp4-audit-analytic-f0-l1/check_item8.py`
  Expected output: `rows=13  pass=222  fail=0` then `ALL CHECKS PASS  (n_checks=222)`; writes `check_item8.json`
  (per-row enclosures and bounds as exact fraction strings).
- Inputs: the 13 F-row constants (delta, beta, H, E) transcribed from the two F tables in the TeX. As a
  transcription control only (not evidence), a one-off script compared them with
  `research/master/reflected-probes-20260922/four_tilted_certificate.json`: all 13 rows match
  (delta, unit, beta, H, E, and R = V - 4H).
- Enclosures: pi by Machin's formula with alternating partial sums (index 23/24); sin, cos on [0,1] by
  alternating Taylor partial sums (index 12/13; terms decrease for |x| <= 1, so consecutive partial sums
  bracket); degree arguments via the pi enclosure; sin increasing and cos decreasing on the argument range;
  every enclosure rounded outward to denominator 10^40.
- Enclosure directions: e_H, e_R convex, so e(w_true) <= max(e(w_lo), e(w_hi)) (upper bounds); ell_R concave,
  so ell_R(w_true) >= min over endpoints (lower bound). All comparisons with E are then exact rationals.
- Scope: continuum in w for the algebra (the proof is symbolic); the 13 rows are whole-interval rational
  certificates for the row constants, not samples.

What is checked per row: 5H > V (hence R < H); E >= 0; enclosure sanity 1 <= w(delta) < w(beta) <= sqrt2;
(eq:fourwalls) itself (E >= e_H(w(delta)), E >= e_R(w(beta)) with convex-max over enclosures); e_R(1) == 0;
AS WRITTEN: max(0, e_R(w(beta))) <= E; type A: max(0, e_H(w(delta))) <= E; the identity
e_R - e_H == (R - H)(w^2-1)/2 at all four enclosure endpoints; AUDITOR route: e_R(w(delta)) <= e_H(w(delta))
and max(e_R(w(delta)), e_R(w(beta))) <= E; side facts w(beta) < 1/R, e_R(w(beta)) < 0, 0 < ell_R <= w.

## Adversarial checks / negative control

- I did not take the auditor's or the producer's word: the derivation above starts from PROBLEM.tex's
  admissibility and the TeX preamble's tilt/width conventions, re-derives the one-line endpoint bound, and
  uses only the two ingredients the disputed sentence cites.
- Attempted attacks: is there any type T width outside [1, w(beta)]? No: tilts are at most beta by
  hypothesis and w is increasing on [0, pi/4]. Is e_R(1) = 0 actually covered by (eq:fourwalls)? Yes, by the
  explicit 0 in the max (and by the separate hypothesis E >= 0). Could convexity fail? e_R'' = R > 0.
- Negative control (E1): this report states no domain exclusion of its own and does not alter any
  hypothesis or certificate row, so nothing here can exclude E1
  (`archive/legacy_workspace/candidate_data.json`) or any other packing. I did not re-run the E1 tilt
  check; it is outside the scope of a proof-step verdict.
- Vulnerable step, if any: none inside item 8. The residual risk of RP4 lies in the other audit items and in
  the transcendental enclosures behind a, b, S, Z_H, Z_R (third-kernel replay by rp4-audit-replay), not here.

## Coverage gained and exact remaining gap

- Coverage: none claimed (refuter vote only). Item 8 of the rp4-audit-analytic audit should be recorded as
  SOUND with an optional cosmetic wording improvement, rather than REPAIRABLE; the auditor's proposed
  insertion is correct and may be adopted as-is, but the proof of `thm:four` is not incomplete without it.
- Remaining gap: unchanged for RP4 (promotion still needs the other A-RP votes, the remaining items and
  master review). G is unresolved; the unrestricted lower bound 4.5625 is unaffected by anything here.
- Files: `REPORT.md` (this), `check_item8.py`, `check_item8.json`, `verdict.json`.
