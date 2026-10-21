<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — xaudit-c14-orbit20-2 (non-author)

## Summary

# xaudit-c14-orbit20-2 -- non-author adversary of worker c14-orbit20-2 (Team A run 20260923-04)
(The harness refused the REPORT.md write; REPORT.txt is the report. REPORT.md is the early interim stub.)

- Claims audited: TEAM-A-R04-C14O20-SINGLES, -TILE2, -SI20, -PT0101x0202, S2-NEEDED, the Lemma S2 re-derivation, and the E1 / negative controls. Family A-14: the typed coupled relaxation R14 ^ X14, strengthened by W+, S1 and S2, for the constant hole orbit si 20.
- Auditor: xaudit-c14-orbit20-2 (Team A run 20260923-04). I authored none of the audited work.
- Producer files: uncommitted working-tree files in teams/team-a/runs/20260923-04/c14-orbit20-2/.
  - Worktree HEAD is 8603ff1; only BRIEF.md of that directory is committed.
  - out/audited_inputs_sha256.txt pins 94 audited files by sha256.
  - o20_verify.py is byte-identical to the e07cb9d copy (sha256 72f6a598...).
  - The e07cb9d records of H1H1_pp (163) and H1H1_pm (83) are an exact prefix of the current files.
- Status: the audit is complete. Nothing here proves G, changes 147/32 <= s_17 <= U, or touches E1.

## Verdicts
- SINGLES: SOUND, conditional on the named candidates.
- TILE2: SOUND, conditional.
- SI20: SOUND, conditional.
- PT0101x0202: SOUND, and stronger than claimed: S1 holds on all 91 core pairs and S2 on all 28 T-core pairs.
- S2-NEEDED: SOUND as literally stated. Its gloss "S2 is decisive" is not established (A1; wording repair).
- Lemma S2 re-derivation: SOUND.
- E1 and negative controls: SOUND.

Conditional dependencies (named by the producer, unchanged):
- TEAM-A-R02-C14-TOK (e),(g) (Fix);
- C14X.md sections 1-3;
- the coupled rows tc / ch / pk:lc,hc, re-derived here (section 1.3);
- Lemmas W+ (uses Fix), S1 and S2, re-proved here.

Not used: WP147, CM9, F15, RC1, RP3/RP4, MP6/MP7, C13-TOK, RD-EXT, H16-R3, and the const-0 certificates.

Headline, with the auditor's own kernel:
- all 34 jobs, 4854/4854 records and 7,732,624 exact leaves pass;
- the leaf counts and minimum margins are the producer's (A3 explains one 1e-9 difference);
- my own cover test and pigeonhole give 20 types CLOSED and 0 open multisets of 1140.

## 1. Re-derivations (direction: an actual packing implies the condition)

1.1 Lemma S2. SOUND.
- The separating axis theorem (SAT) gives |n.D| >= h_T + h_A for an edge normal n of T or A.
- The half-width is wt(t - tau')/2, with wt(al) = |cos al| + |sin al| and tau' = sigma tau, |tau| <= 1/64.
- wt(al) >= cos al + sin al holds for EVERY al, so no range condition is needed.
- cos al + sin al = w cos tau' + (a - c) sin tau' >= w_lo(1 - eps^2/2) - |c - a|_hi eps = W.
- This gives 4 T-normal options with K = (1 + W)/2, and 8 A-normal options (|n.D| <= |Dx| + |Dy|/64 or the transpose).
- The A centre is the core centre, so the coupling is correct.
- Exact contact tests (rational rotations; the kernel's own rows; K at the degenerate box):
  - 3000 random pairs plus 1500 at m = 1/128 and m = 41422/100000;
  - S2 min slack 6.1e-7; tt and tc have exact slack 0; S1 >= 1.5e-4.

1.2 Lemma S1. SOUND.

1.3 Coupled rows (O2). SOUND.
- tc: SAT against the closed core, with half-widths s/2 and s w/2; the core centre is one shared variable.
- ch: W2, with preconditions re-checked from my own boxes.
- lc/hc: the four covering cores are recomputed. Their chords contain the ordered core chords, the T chord lies in
  [j, j + gamma], above Y_{j-1} + s/2 and below Y_j - s/2. The limit at E uses one j for all rows. The poke depth is
  <= gamma a c < min(a, c).

1.4 Typing. SOUND.
- X4 = (3693/5000, 7937/8000) U (147339/40000, 3937/1000).
- The unique live component is J = [7937/8000, 147339/40000]. The pieces [0,d] and [4s,V] are dead.
- The labels 1, 2 and B are exhaustive (the alternative pieces have length 29229/40000 < sqrt2 - gamma).
- This gives 9 cells and 18 types. W+ is re-proved, conditional on Fix.

1.5 Direction.
- One or two T squares of a packing give a point of the job.
- Dropping the third square or any disjunction only weakens the relaxation.
- Every tilt in (1/64, pi/4] has m in [1/128, 41422/100000].

1.6 Label exchange, pigeonhole and transfer. SOUND.
- Label exchange: only for same-type pairs.
- Pigeonhole: three squares in two cells, so two share a cell.
- Transfer: x -> V - x maps the phase a to s + d - a and k to 3 - k, so C14^c({(1,2),(2,1)}) maps onto C14^c({(1,1),(2,2)}).

## 2. Own kernel (xk_core.py, xk_verify.py) and full replay
- Fractions only; nothing from the producer is imported.
- Each row is a GE form with exact affine terms and interval coefficients.
- A first version enclosed n0*Xc and n0*x separately and rejected S_0102_p records 14+ (tc margins down to -0.07).
  Re-derived: the same true coefficient multiplies C - z, so the tight enclosure is valid.
- Replay results:
  - XK VERIFY PASS: 34 jobs, 4854 records, 7,732,624 leaves, 0 empty leaves.
  - Uses: ta 3.75M, tt 2.25M, pk 1.58M, tc 0.94M, aa 0.82M, ch 11,480.
  - Overall minimum normalised margin 1.3309e-7 (H1H1_pm).
  - Every image matches its source.
  - Coverage includes all ta leaves, all near-45-degree boxes, and the 14 H1H1_pp boxes straddling sqrt2 - 1.
- Positive controls:
  - The 8 const-0 coupled witnesses are exact points of the ORIGINAL relaxation under my rows (slack 1.5751e-4 and
    6.3468e-4).
  - Each lies outside the W+ boxes and violates S1 on 12:21 (-0.0128).
- Negative controls: 9 tampered certificates are rejected.
- Mutations: weakening any family (tc, ta, aa, tt, pk) by 1/100 breaks some genuine record.

## 3. Renamings and coverage
- xk_symm.py: all 25 images have exactly the predicted cells, signs and boxes (D, H, S; DS boxes swapped).
- They are verified from scratch anyway.
- xk_cover.py uses coordinate compression, a different algorithm from the producer's. Results:
  - 14 single types CLOSED (every box is necessary);
  - the pp and mm types CLOSED (1002 boxes each);
  - the pm types CLOSED (1088 boxes);
  - 0 open multisets of 1140.
- What is load-bearing: pm fails without the DS images or with un-flipped DS boxes, and pp fails without the swapped
  copies. The orientation is correct as used.

## 4. Points (xk_points.py)
- PT0101x0202:
  - in the box; ch rows >= 0.1375;
  - pk 0.2749, tt 0.1434, tc 0.1375, aa 0.1435, ta 0.1375;
  - S1 holds on ALL 91 pairs and S2 on all 28 T-core pairs.
- S2-NEEDED:
  - an exact point of wl + aa(11), min slack 9.22e-4;
  - violates S2 on 4 pairs;
  - the ta:1:12 point certificate verifies (12 leaves, 7.8e-5);
  - it ALSO violates S1 on the unlisted pairs 00:01 (-0.0106), 02:03, 23:33, 32:33, 21:31 and 30:31.

## 5. E1
- Own code: E1 and Team B's E1 at V (git show 49d4f23, sha256 80517f41) each have 7 tilts > 1/64, so they lie
  outside C14.
- On E1 at V: S1 1.495e-5, S2 1.104e-3, tt 1.49e-5, tc 7.89e-3.
- For information I also ran (not imported) the producer's neg_controls (PASS), e1_control2 (PASS) and exact_point
  --check (PASS).

## 6. Objections
- A1 (S2-NEEDED gloss).
  - The point is excluded by S1 on unlisted pairs (aa:00:01 -0.010619), so the necessity of S2 is not shown.
  - Repair: reword to "excluded by S2 (ta:1:12) and also by S1 on 00:01, 02:03, 21:31, 23:33, 32:33, 30:31;
    necessity of S2 not established".
  - The literal statement stands.
- A2: PT0101x0202 holds with S1 on all pairs. This is a strengthening.
- A3: H1H1_pp minimum margin, producer 3.780e-6 against my 3.783e-6.
  - Cause: the sqrt2 enclosure on the 14 straddling boxes.
  - On those records: 3.7827e-6 with mine, 3.7801e-6 with the producer's. Both enclosures are valid.
- No other objection. The author's weakest steps 1-8 are addressed in sections 1.1, 1.3, 1.4, 3, 3, 1.6, 7 and 2.

## 7. Disclosures
- My code is xk_*.py. I read the producer's scripts for names and formats only.
- Running exact_point.py created c14-orbit20-2/__pycache__/o20_verify.cpython-314.pyc. I deleted it at once; no
  producer file was changed.
- The cache and NOCACHE question is moot: my replay is independent of the producer's verifier, summaries and cache.

## 8. Replay
  cd teams/team-a/runs/20260923-04/xaudit-c14-orbit20-2 && sh run_all.sh
- This runs about 30 min.
- Expected: every XK * PASS line.

## 9. Coverage gained and remaining gap
- Conditional on C14-TOK (e),(g), C14X and W+/S1/S2, si 20 of C14 is closed, now with an independent full replay,
  cover test and pigeonhole.
- Remaining:
  - master acceptance;
  - si 12 and the moving-hole orbits;
  - all other classes of G.
- G and the Lean objective are unresolved.

### TEAM-A-R04-C14O20-SINGLES — SOUND

CONDITIONAL on C14-TOK (e),(g), C14X, the coupled rows, W+, S1 and S2, all re-derived here. My own Fraction kernel replayed every record of the 4 computed and 10 image single jobs (674 records, 19,636 leaves); the leaf counts and minimum margins are identical to the producer's. My coordinate-compression cover test gives 14 single types CLOSED, and every single box is necessary. The typing into 9 cells, the unique live component J and the relaxation direction were re-proved. E1 lies outside C14.

### TEAM-A-R04-C14O20-TILE2 — SOUND

CONDITIONAL, same dependencies. Full replay of all pair jobs and their images with my own kernel: 7.71M leaves, overall minimum margin 1.3309e-7, all PASS. xk_symm.py confirms that every image (D, H, DH, DS, HDS) has exactly the predicted cells, signs and boxes; each image is also verified from scratch. My own cover test gives pp/mm 1002 boxes and pm 1088 boxes, all CLOSED. The label exchange applies to same-type pairs only, and the DS re-orientation is load-bearing and correct. The H1H1_pp margin difference (3.780e-6 vs 3.783e-6) is fully explained by the sqrt2 enclosure.

### TEAM-A-R04-C14O20-SI20 — SOUND

CONDITIONAL. My own pigeonhole over all 1140 multisets of 3 of the 18 types finds 0 open. The transfer to the hole set {(1,2),(2,1)} was re-derived: x -> V-x maps the phase a to s+d-a and the column index k to 3-k, so a constant K stays constant and fixed cells map to fixed cells. The class needs exactly three tilts > 1/64, so E1 (7 tilts > 1/64) is outside it.

### TEAM-A-R04-C14O20-PT0101x0202 — SOUND

Exact check with my own rows. The point is in the typing and W+ box, and every ch row has slack >= 0.1375. Minimum best-option slack: pk 0.2749, tt 0.1434, tc 0.1375, aa 0.1435, ta 0.1375. The result is stronger than claimed: S1 holds on ALL 91 core pairs and S2 on all 28 T-core pairs. So no certificate that the kernels accept can close (0101+,0202+).

### S2-NEEDED — SOUND

The literal statement holds. The point is an exact point of wl + aa(11) (minimum slack 9.21965e-4), and the ta:1:12 point certificate verifies in my kernel (12 leaves, margin 7.8e-5). The gloss 'S2 is decisive' is NOT established: the same point violates S1 on six unlisted pairs, including aa:00:01 at -0.010619.

### Lemma S2 re-derivation — SOUND

Re-proved. wt(al) >= cos al + sin al holds for all al, so no range condition is needed. The bound W = w_lo(1-eps^2/2) - |c-a|_hi eps and all 12 options follow. The core centre is the A centre, so the coupling is correct. Exact contact tests (3000 random pairs plus 1500 at the domain ends) give minimum slack 6.1e-7. The E1-at-V pairs give 1.104e-3.

### E1 and negative controls — SOUND

My own code finds 7 tilts > 1/64 in both E1 and Team B's E1 at V (sha256 80517f41), so both lie outside C14. My negative controls reject 9 tampered certificates and 5 family weakenings. I ran the producer's neg_controls.py (6 rejected) for information only.

