# Brief — core-row-geometry (family A-CORE)

Goal: turn the observation "the three exceptional-row cores kill the near-miss
configurations" into a THEOREM over the whole surviving fifteen-core regime, or
find exactly where it fails. Aim at the exact optimum; this is a necessary step
for the fifteen-core class, not a prettier reduction.

## Setting (audited unless marked; cite the files)

`V = 11689/2500`, `s = 3937/4000`, `d = V - 4s = 3693/5000`,
`gamma = V - 4 = 1689/2500`, `D = s + d`, `h = s - d`, `I = (d, s)`,
`C_k = (ks + d, (k+1)s)`, `B = U_{j=0..3} (j+gamma, j+1)`, `J = U_k C_k`.
Fifteen squares have unsigned tilt `<= 1/64` rad, so each has a centred OPEN
axis-parallel core of side `s` inside its interior (`s <= ell(1/64)`).

Read: `archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex`
(thm:tokens, cor:packing, lem:gaps, cor:pin, lem:overlap, cor:connected,
thm:anisotropic, cor:unique, thm:negative, thm:twoparameter = TA1) and its audit
`.../r2_20260922/audit-tokens-pin-aniso/REPORT.md` (repair: `E subset [0,L]`);
`.../r3_20260922/family-B/SAME_CELL.tex` (SC1: `F <= D`; both exceptional tilts
`> 2.40 deg`, one `> 18.19 deg`) and `.../xaudit-family-B/REPORT.md`;
`.../r3_20260922/family-C/REPORT.md` sections 1, 4, 5, 8 (relaxation `R`, the
near-miss N1, the exact `R` witness at `s' = 12303/12500`, kill-by-cores) and
`.../xaudit-family-C/REPORT.md` (F2 gives the corrected N1 free intervals;
F3 domination); `.../reviews/master_parallel_audit_r2_20260922/REPORT.md`
(PAIR-WITNESS; boundary-column lemma) and `NEXT_STEPS.md`.

Facts you may use: after transposition the missing row `lambda = r` is
constant; the twelve cores in rows `l != r` occupy fixed cells `(k, l)` with
left coordinate in `[ks, ks+d]` and bottom in `[ls, ls+d]`; the three cores in
row `r` have bottoms in `[rs, rs+d]`, hence each contains
`(p_i, p_i + s) x C_r` for its left coordinate `p_i`; for every generic phase
`a`, the three probes `a + ks` with `k != kappa(a)` lie one in each of these
three x-intervals, and `kappa` is nondecreasing on `I`. All cores have pairwise
disjoint interiors and are disjoint from `int Q_1`, `int Q_2` (the two
remaining squares). Pinned gaps: `int Q_j` avoids `B x C_l` for `l != r` and,
at generic `a`, `{a + ks} x B` for `k != kappa(a)`. In the surviving regime
`F = f_1 + f_2 <= D`, `f_j = w_j - gamma (w_j^2 - 1)`.

## Tasks

1. PROVE that `G_x(Q_j) := proj_x( int Q_j ∩ (R x C_r) )` is a nonempty open
   interval (adapt `lem:overlap`/`cor:connected`: the band `C_r` has height
   `h < 1`; nonemptiness from `thm:anisotropic` plus the pinned rows). Then
   write the COMPLETE list of constraints `R_core` linking `p_1, p_2, p_3`,
   `G_x(Q_1)`, `G_x(Q_2)`, the twelve fixed cells and `kappa`; state the
   direction of every implication (actual packing => `R_core`).
2. Lower-bound `|G_x(Q_j)|` and locate it, in terms of tilt and centre, using
   the exact square geometry inside the band (the fat vertical interval of
   horizontal chords `> gamma` is `A'_j subset [rs, (r+1)s + d]`, so the centre
   is near row `r`; TA1's forced-band argument). Then count: the complement
   `(0, V) \ (G_x(Q_1) ∪ G_x(Q_2))` must contain three pairwise disjoint open
   intervals of length `s` in a pattern compatible with the probe rule for a
   nondecreasing `kappa`. Determine exactly for which tilts/positions this is
   impossible. Deliver a theorem "in the fifteen-core class with `F <= D`,
   [explicit sub-regime] is impossible" with a `Fraction` certificate covering
   its whole stated continuum, or a complete exclusion of `F <= D`.
3. Tests your obstruction must pass: it kills N1 (use the corrected intervals
   from xaudit-C F2) and PAIR-WITNESS; explain its behaviour at the alternate
   scale `s'` (the `s'` witness is a control for the relaxation, not a
   packing); it must not exclude any configuration for which you can exhibit
   an exact `R_core` witness. If you find an exact `R_core` witness (two
   squares plus three row-`r` core intervals plus twelve fixed cells, all
   constraints satisfied with rational data), certify it: that is a valuable
   negative result, and you must then name the next lost information (for
   example the vertical positions of the three row-`r` squares, or the full
   squares' widths `w >= 1 > s` around each core).
4. Do not assume the `4 eps` excess conjecture, an endpoint-phase lemma, or
   that both exceptional tilts are large. E1 is not in the fifteen-core class
   (confirm from its tilt multiset) and cannot be excluded by anything here.

## Deliverables (in this directory only)

`CORE_ROW.md` or `.tex` (definitions, lemmas, proofs), exact checker(s) `.py`
with JSON output, `REPORT.md`, `claim.json` for any candidate
(`TEAM-A-R01-CORE`). Final reply: the structured object requested by the
spawner.
