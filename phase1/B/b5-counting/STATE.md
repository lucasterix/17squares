# STATE b5-counting-hypothesis — FINISHED 2026-09-25 23:34 CEST (start 22:35; budget 90 min)

## Verdict (FLOAT-level)
Hypothesis 'counting sees the chain, not the pocket' NOT SUPPORTED; refuted in its operational form.
(1) Forward: fractional witnesses near the frontier are not 45-deg diagonal chains (chain END motifs
    present, no 45-deg diagonal run; pocket-pose mass 0.08-0.66 present).
(2) Converse: an integral 45-deg chain + fractional rest has conditioned point-LP residual exactly 9
    (< 11): total <= 15 < 17 at L = f(45)+0.002 (E1-type placement), 4.625 (diag-centred), 149/32
    (E1-type). Sampled duals (9 unit points; 1.6e7 internal + 1.2e7 independent samples; drop-one
    negative control). At L=U primal stays 9 but duals not certified.
Proximity 231001/50000 ~ f(45deg) (Delta 0.0013) = coincidence (VERMUTUNG).

## Key numbers
- f(45)=5/2+3/sqrt2=4.621320343559643; f(45)-231001/50000=0.00130034; f(45)-461300/99853=0.00152925
  (integer comparisons VERIFIZIERT-EXAKT, code/exact_numbers.py -> data/exact_numbers.txt)
- W1192 @149/32 (mass 17.087): axis 9.81 | 34-43: 2.36 | 43-45: 1.46 | near-diag share .36 vs .46
  STACK 1.07 INNER 1.12 (E1 3/2), pocket-pose 0.084
- conditioned residual (TRIV LP, exact vertex-probe depth rows, code/cond_chain.py):
  deep chain45-A 4.625: 9 (dual 9 unit pts, 12M indep min charge 1)  sha 56d393b3...
  deep E1-type45 4.62332: 9 (9 unit pts, 12M indep ok; drop-one control ok) sha 85ce6fe6...
  E1-type45 149/32: 9 (12M indep ok) ; at U: primal 9, duals NOT certified (min charge 0.8 / 0.0)
  first chain45-A dual had a thin hole at 12M samples (fixed by deep pricing, value unchanged 9)
  Not converged: chain45-B, E1-type 47.5, E1-type 50.195 (control, true >= 11), E1 chain@U (control)
- pierce_bb.py exhaustive interval B&B: aborted (1.7e7 boxes, 3.7 GB) — UNFINISHED.

## Files
b5_counting_note.tex (LaTeX draft, English), code/*.py, data/*.json|log, MANIFEST.json (69 files)

## Next step (if continued)
1. DFS interval B&B with union-of-overlaps (octagon arithmetic per theta cell) to make the 9-point
   piercing of the E1-type 45-deg chain exact (-> VERIFIZIERT-EXAKT 'chain at 45deg => <= 15 squares').
2. Conditioned LP along the E1-type chain family theta in [45, 50.2] deg with better pricing
   (warm start from E1 remainder/W1192 images): find theta* where residual reaches 11
   (= a conditioned-counting route to MAX-TILT).
3. Placement-family scan (v1,v2,v3, end slack) for the 45-deg chain.
