# Refuter report — objection item 8 (auditor rp4-audit-analytic), lens 3 (statement level)

- Claim ID / approach family: A-RP (refuter vote on an audit objection); no new
  mathematical claim about packings is made here.
- Producer and immutable base commit: master,
  `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex` at
  c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6 (file unchanged at worktree HEAD
  d4e75045, which only adds Team A round files).
- Status: exact-replayed (own Fraction checker) for the row-level inequalities;
  PROVED for the row-independent analytic argument below.
- Refuter: rp4-audit-analytic-f0-l3. I did not author the theorem or the audit.
  I read the auditor's `VERDICTS.md`, `DERIVATION.md` (section D4) and the
  item-8 entries of `own_kernel_check.json`; I imported and ran no producer or
  auditor code.
- Objection under review (auditor item 8, verdict REPAIRABLE, text only):
  in the proof of `thm:four`, the sentence

  > "By convexity of e_H and e_R and (eq:fourwalls), each lies in [0,V] and has
  > left endpoint at most V-1+E."

  needs `e_R(w) <= E` for every type-T width `w in (w(delta), w(beta)]`;
  the auditor says (eq:fourwalls) controls only `e_R(w(beta))`, that the left
  end `e_R(w(delta))` needs the unwritten comparison
  `e_R(w(delta)) <= e_H(w(delta))` (from `R < H`), and proposes inserting that
  comparison.

## Verdict in one paragraph

**objection_valid = false, severity = cosmetic, repair_valid = yes (correct
and sufficient, but not necessary).** The step is fine as written: the two
ingredients the sentence cites — convexity of `e_R` and (eq:fourwalls), which
reads `E >= max(0, e_H(w(delta)), e_R(w(beta)))` — already imply
`e_R(w) <= E` on the whole interval `[1, w(beta)]`, because `e_R(1) = 0 <= E`
and `e_R(w(beta)) <= E` are both in (eq:fourwalls) and a convex function on a
closed interval is bounded by the larger endpoint value. The type-T range
`(w(delta), w(beta)]` is a subset of `[1, w(beta)]`. No comparison between
`e_R` and `e_H`, no use of `R < H`, and no hypothesis beyond the displayed
ones is needed. The auditor's reading applied convexity on `(w(delta), w(beta)]`
instead, which makes `e_R(w(delta))` appear as an uncontrolled endpoint; that
is a choice of interval, not a gap in the hypotheses. The only thing the text
could add is the phrase "on `[1, w(beta)]`" (and "on `[1, w(delta)]`" for
`e_H`), exactly as the proof of `thm:main` spells out for `e_H`. The theorem
statement, every certificate row and both corollaries are unaffected.

## Setting (re-derived, not copied)

Conventions: closed unit squares, pairwise disjoint interiors, container
`[0,L]^2` enlarged to `[0,V]^2`, `V = 11689/2500`; unsigned tilt
`t in [0, pi/4]` modulo quarter turns; `w(t) = cos t + sin t`; open interior
chords only. `w` is nondecreasing on `[0, pi/4]` (`w' = cos t - sin t >= 0`)
and `w(t)^2 = 1 + sin 2t in [1, 2]`, so `w in [1, sqrt2]`.

For a parameter `X in {H, R}` write

    ell_X(w) = w - X (w^2 - 1),      e_X(w) = 1 - w + (X/2)(w^2 - 1).

Identity used throughout: `(w + ell_X(w))/2 = w - (X/2)(w^2-1) = 1 - e_X(w)`.

Type A squares (tilt `<= delta`) have `w in [1, w(delta)]`; type T squares
(tilt in `(delta, beta]`) have `w in (w(delta), w(beta)]`.

`lem:chord` gives, for a square with centre coordinate `p` and width `w`
inside `[0,V]^2` (so `w/2 <= p <= V - w/2`), the open interval
`K_X = (p - ell_X(w)/2, p + ell_X(w)/2)` on which the perpendicular line has
an interior chord `>= H` (`X = H`) or `> R` (`X = R`). Its left endpoint obeys

    p - ell_X(w)/2 <= V - w/2 - ell_X(w)/2 = V - 1 + e_X(w).

(The lemma displays this for `X = H`; for `X = R` it is the same line of
algebra, and the auditor did not dispute it. I checked that
`0 < ell_R(w) <= w` on `[1, sqrt2]`: `ell_R' = 1 - 2Rw < 0` for `R > 1/2`, so
`ell_R(w) >= ell_R(sqrt2) = sqrt2 - R > 0` since `R < 1`; hence `K_R` is a
subinterval of `[0, V]`.)

The disputed step needs:

    (A)  e_H(w) <= E   for all w in [1, w(delta)]        (type A intervals K_H)
    (T)  e_R(w) <= E   for all w in (w(delta), w(beta)]   (type T intervals K_R)

## Derivation: the step is closed by exactly what the sentence cites

Hypotheses of `thm:four` used: `H <= 1`, `5H > V`, `R = V - 4H`, and
(eq:fourwalls) `E >= max(0, e_H(w(delta)), e_R(w(beta)))`. From `H <= 1` and
`V > 9/2`, `R >= V - 4 > 1/2 > 0`; so `e_R'' = R > 0` and `e_H'' = H > 0`:
both functions are convex on `[1, sqrt2]`. Both vanish at `w = 1`.

Route 1 (as written). A convex function on a closed interval is at most the
maximum of its two endpoint values. Hence

- for `w in [1, w(delta)]`:
  `e_H(w) <= max(e_H(1), e_H(w(delta))) = max(0, e_H(w(delta))) <= E`;
- for `w in [1, w(beta)]` (which contains `(w(delta), w(beta)]`):
  `e_R(w) <= max(e_R(1), e_R(w(beta))) = max(0, e_R(w(beta))) <= E`.

Both lines use only convexity and (eq:fourwalls). The `0` in the max of
(eq:fourwalls) is precisely the common value `e_H(1) = e_R(1) = 0` at the lower
end of the width range, mirroring the explicit sentence in the proof of
`thm:main` ("on `1 <= w <= w(delta)` its maximum is attained at an endpoint").
So the sentence under objection is a correct, if terse, justification: the
interval on which convexity is applied is not named, but the natural interval
`[1, w(beta)]` — the one the `0` in (eq:fourwalls) is there for — closes the
step. This is what "actually fine as written" means here.

Route 2 (the auditor's). Apply convexity on `[w(delta), w(beta)]`, obtaining
`e_R(w) <= max(e_R(w(delta)), e_R(w(beta)))`; then
`e_R(w) - e_H(w) = (R - H)(w^2 - 1)/2 <= 0` because `R < H` (equivalent to
`5H > V`, a listed hypothesis) and `w^2 >= 1`, so
`e_R(w(delta)) <= e_H(w(delta)) <= E`, while `e_R(w(beta)) <= E` is in
(eq:fourwalls). Every line is correct (identity re-verified exactly, Part A of
`check_item8.py`). It is a valid alternative proof of (T) and it changes no
hypothesis. It is not necessary, because Route 1 needs no comparison at all.

Route 3 (row-specific, exact, large margin). `e_R(w) = (w-1)(R(w+1)/2 - 1)`.
On `[1, sqrt2]` this is `<= 0` as soon as `R (1+sqrt2)/2 <= 1`, i.e.
`R <= 2(sqrt2 - 1)`. Exactly: `1.414^2 = 1.999396 < 2`, so
`2(sqrt2 - 1) > 0.828`. In every one of the thirteen `thm:four` rows
`R = V - 4H <= V - 4(0.9759) = 0.7720 <= 0.828` (`H >= 0.9759` in F1-F13).
Therefore `e_R(w) <= 0 <= E` for every width `w in [1, sqrt2]` in every F row:
in the certified instances the hypothesis `E >= e_R(w(beta))` is implied by
`E >= 0`, and inequality (T) holds with room to spare. (For the `thm:main`
rows C11, C12 one has `R = 0.8488, 0.8876 > 0.828`, so this shortcut is not
available there; but `thm:main` never uses `e_R` or `K_R`, so nothing depends
on it. I record this so as not to over-claim "all 25 rows".)

Own enclosure numbers (exact rationals, upper bounds by convex-endpoint over my
own Machin-pi and alternating-Taylor enclosures of `w(delta)`, `w(beta)`;
pi enclosure width `1.4e-46`), Part C of `check_item8.py`:

| row | e_R(w(delta)) <= | e_R(w(beta)) <= | e_H(w(delta)) <= | E (table) |
|---|---|---|---|---|
| F1 | -0.004947764 | -0.037307394 | 0.000120161 | 0.000120161 |
| F2 | -0.002793036 | -0.037307394 | 0.000037745 | 0.000037745 |
| F3 | -0.010726587 | -0.037272827 | 0.000587913 | 0.000587914 |
| F4 | -0.015655776 | -0.037168990 | 0.001298741 | 0.001298741 |
| F5 | -0.018015874 | -0.037134332 | 0.001751334 | 0.001751334 |
| F6 | -0.020085174 | -0.036578474 | 0.002210357 | 0.002210358 |
| F7 | -0.019816822 | -0.035036474 | 0.002140902 | 0.002140902 |
| F8 | -0.019540481 | -0.033563442 | 0.002072503 | 0.002072504 |
| F9 | -0.019198442 | -0.032047255 | 0.001990716 | 0.001990717 |
| F10 | -0.018849865 | -0.030599516 | 0.001910313 | 0.001910313 |
| F11 | -0.018434284 | -0.029135567 | 0.001816157 | 0.001816158 |
| F12 | -0.018013621 | -0.027711627 | 0.001723712 | 0.001723712 |
| F13 | -0.015532074 | -0.022582367 | 0.001119008 | 0.001119008 |

(Displayed to 9 decimals, rounded; the comparisons in the checker are exact
rational comparisons of the upper bounds against the tabulated `E`.) The
worst-case margin for the objection's inequality `e_R(w(delta)) <= E` is
`0.00279` (row F2), five orders of magnitude above any rounding involved. The
`e_H(w(delta)) <= E` column reproduces the tabulated `E` to within its `1e-9`
upward rounding, which independently confirms the producer's `E` column for
the F rows (agreeing with the auditor's kernel, e.g. `e_R(w(beta)) <= -3.73e-2`
for F1).

## Answers to the lens-3 questions

1. **Does the theorem as displayed, with its listed hypotheses and its
   certificate rows, remain true as far as this objection is concerned?** Yes.
   The step follows from the displayed hypothesis (eq:fourwalls) (`E >= 0` and
   `E >= e_R(w(beta))`) plus the convexity the text invokes. No hypothesis has
   to be added, no constant, window `W`, or row changes. (My verdict is about
   item 8 only; the truth of `thm:four` as a whole also rests on items 1-7 and
   9-13, which the auditor rated SOUND and which are outside my lens; RP4
   remains audit-pending until all votes and master review close.)
2. **Is the repair necessary and sufficient?** Sufficient: yes, every line of
   the auditor's inserted text is correct and it yields the left-endpoint bound
   for all listed intervals. Necessary: no. The repair's own first sentence
   (for `e_H` on `[1, w(delta)]`) is Route 1; applying the same one-liner to
   `e_R` on `[1, w(beta)]` closes the step without the `R < H` comparison.
   Inserting the auditor's text is harmless. My recommended minimal wording
   (optional, cosmetic): replace "By convexity of e_H and e_R and
   (eq:fourwalls)" by "By convexity of e_H on [1, w(delta)] and of e_R on
   [1, w(beta)], with e_H(1) = e_R(1) = 0 and (eq:fourwalls)".
3. **Effect on the corollaries.** None. `cor:four` (1)-(3) cite rows F1, F6,
   F11, whose constants are unchanged; the `thm:main` corollary does not
   involve `e_R` at all. The excluded orientation domains are exactly those
   listed in the auditor's `VERDICTS.md`; nothing is added or removed by this
   vote. The unrestricted lower bound 4.5625 is unchanged: every excluded domain
   requires all tilts `<= 8.28 deg` and at most four above `delta`.

## Reproduction

    cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260922-01/refute/rp4-audit-analytic-f0-l3
    /opt/homebrew/bin/python3 check_item8.py

Expected: `Part A ... True`, `Part B ... for all 13 F rows => True` with the
informational line `R<=0.828 fails for ['C11', 'C12']`, the Part C table above
with all rows `True`, `Part D E1 control (FLOAT): 7 tilts > 8.28 deg`,
`ALL_PASS: True`, exit code 0. Output file `check_item8.json` (8 KB). Standard
library only; `fractions.Fraction` for every certificate comparison; floats
appear only in Part D and in the printed rounding of exact bounds. Constants
were re-typed by me from the TeX tables (commit c91f22d4); no producer or
auditor code was imported or executed.

Enclosure directions: `pi` bracketed by Machin's formula with alternating
partial sums (`pi_lo = 16 atan_lo(1/5) - 4 atan_hi(1/239)`, `pi_hi`
symmetric); `sin`, `cos` at rational radians in `[0,1]` bracketed by
consecutive alternating partial sums (14 terms); `w(t)` enclosed using
monotonicity of `w` on `[0, pi/4]` and the lower bound `w >= 1`; `e_X` over an
enclosure `[w_lo, w_hi]` bounded above by the larger endpoint value
(convexity). All upper bounds are then compared exactly with `E`.

## Adversarial checks and negative controls

- The identity `e_R - e_H = (R-H)(w^2-1)/2` was checked at 200 random
  rationals (it is one line of algebra; the check guards against a typo in my
  own definitions).
- Independence: my Part C enclosures agree with the auditor's kernel values
  quoted in `own_kernel_check.json` (e.g. F1 `e_H(w(delta))_hi = 1.202e-4`,
  `e_R(w(beta))_hi = -3.731e-2`), with different code.
- E1 negative control (FLOAT, labelled): folding the 17 tilts of
  `archive/legacy_workspace/candidate_data.json` into `[0, 45] deg` gives
  sorted tilts `[0 (ten times), 36.624, 39.805 (six times)]` (degrees,
  rounded; from `check_item8.json`); 7 of 17 exceed `8.28 deg` (and the same 7
  exceed `1/64 rad`), so E1 lies in none of the 25 excluded rows. My vote adds no exclusion, so this is a consistency check,
  not a new obligation.
- Honesty note: my first draft of Part B asserted `R <= 0.828` for all 25
  rows; the exact check refuted it for C11 and C12 (where `e_R` is unused).
  The checker and this report were corrected to claim only the 13 F rows.
- LaTeX: no TeX engine is installed; I did not compile the producer file and
  make no claim about compilation. My suggested wording is plain text.

## Coverage gained and exact remaining gap

No new coverage; this is a vote on an audit objection. Result: the objection
does not identify a mathematical defect (statement, hypotheses, rows and
corollaries intact); it identifies an expository terseness of severity
"cosmetic" (the interval of convexity is not named). The proposed repair is
correct, sufficient, harmless, and not necessary. Remaining gap of RP4 as a
whole is unchanged and lies elsewhere (other audit items, the transcendental
enclosures behind the nine-digit constants, and the `m >= 5` case, which the
producer explicitly does not claim). An adversary should not spend further
effort on item 8.
