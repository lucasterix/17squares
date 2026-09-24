<!-- Materialized by the Team A spawner from the worker's structured final output (wf_9e244eed-ad0). -->

# Result — xaudit-ext461-indep (non-author)

## Summary

xaudit-ext461-indep REPORT (full text; REPORT.txt in /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260924-03/xaudit-ext461-indep/ has the long form, and its section 3c still says PENDING; the result below replaces it).

SCOPE: this is a non-author adversarial audit of TEAM-A-R02-EXT461-INDEP. EXT461 is the claim s_17 > 461300/99853 (Kleddamag n17 v1.0.0, external commit a499e2c7). I re-hashed the certificate on every run: sha256 0288aaac...9cec. I used none of WP147, CM9, F15, RC1 or the candidates. I did not import or run any producer or worker code; I only read it, hashed it and compared its JSON outputs. Python 3.14.6, standard library only, never -O.

OWN DERIVATION (section 1 of REPORT.txt):
- (R1) The legal centres of a row lie in D_k = [-H,H]^2. This holds because cos(phi) + sin(phi) is concave and the row minimum is at an endpoint. Using this superset is the safe direction.
- (R2) Strict containment: I derived 16 quadratics in u from the core vertices; 4 are distinct.
- (R3) D4 folding. For phi > pi/4 I reflect in the diagonal and use u -> (1-u)/(1+u). pi/4 itself is covered because rows are closed intervals and containment is checked for all real u.
- (R4) Counting: disjoint closed cores give sum of charges <= M. The direction is packing implies relaxation.
- (R5) Scaling plus attainment (by compactness) give the strict inequality.
- Lemma U: I re-proved it via upper semicontinuity.
- Cell selection: I re-derived the floor/ceil criterion with lo convex and hi concave.

CODE REVIEW of indep_sweep.py, line by line: no defect. The frame, domain, kinks, lohi, bisect bounds, sentinels, update order, pair-union and Blocks structure are all correct. Ties are harmless because all end and start events at a breakpoint are applied before any triple is recomputed. The worker's output files hash-match fullcover_summary. The frozen checker is byte-identical to indep_sweep.py (46da3547...).

OWN CHECKS (exact):
- xpremises.py: PASS.
  - D4 invariance holds site by site and for every triple under all 8 symmetries.
  - Budget M = 16998427356; 17*Gamma - M = 1921433.
  - Rows chain from 0 with b_last = 207107/500000.
  - All 125,648 containment quadratics are positive on their intervals.
  - Minimum margin is exactly 1e-12, in rows 7843-7846.
  - Tie census: min over rows of max(|C/g|, |S/g|) = 806453250551 > N; B*R*D is never an integer; S > 0 in every row.
- xsweep.py is a different algorithm from the worker's: it sweeps along e1, uses a lazy segment tree with argmin descent, counts coverage >= 2 for triples, and builds witnesses by polygon clipping.
  - xbrute.py: on synthetic D4 families checked against every arrangement cell, 18/18 trials equal (10 with a nonzero minimum).
  - The worker's 30 selected rows: 30/30 equal to the producer, and all witnesses agree.
- xcontrols.py: PASS.
  - C1 mutations with my sweep: Gamma-1000 and Gamma-2000, as the worker found.
  - C2 row-6237 argmin cell: closure values are >= Gamma and upper semicontinuity holds.
  - C3 an actual 16-parent packing with 6 folded parents: every charge >= Gamma (minimum 1002070341), the cores are disjoint, and the sum 16250274676 <= M.
  - C4 E1 control: U exceeds the bound by 0.0557, so E1 is not excluded.
- Own full cover (run_full.sh; output in scratchpad runs/xaudit-ext461-indep/full_A.jsonl and full_B.jsonl): NOT FINISHED.
  - I was required to return before it completed, and ending my turn stops the background run.
  - Rows checked: at the last check, 846 of 7853 rows plus the 30 selected rows. In every one, my minimum equals both the producer's and the worker's value, and every witness agrees exactly.
  - The run resumes from its checkpoint. To finish: `run_full.sh 0 3927 A; run_full.sh 3927 7853 B` (about 90 minutes wall with 2 processes), then xaggregate.py; the expected status is PASS_OWN_FULL_COVER.

THE AUTHOR'S FIVE WEAKEST STEPS, all resolved by proof:
1. Lemma U: re-proved.
2. Data conventions: soundness does not depend on them. The counting inequality holds for any family with nonnegative weights, and folding needs only the D4 invariance of the family as it is actually read, which I checked.
3. Simultaneous activity changes: handled by the update order.
4. pi/4: covered by (R3).
5. Analytic chain: re-derived as (R1)-(R5), no gap found.

MINOR NOTES (none load-bearing):
- N1: ext461-indep/REPORT.md is a stale stub; the real report is REPORT.txt.
- N2: degeneracy.py was edited after degeneracy.json was produced, and no frozen copy exists. Those tests are only samples; C1-C3 re-establish the load-bearing witnesses.
- N3: the wording "finer partition" compares query counts, not a refinement.
- N4: "four quadratics" matches my 16 (4 distinct).

REMAINING GAPS:
- My own full replay needs to be completed.
- Master acceptance of EXT461 is still needed.
- All three implementations share the same reduction, which I re-derived myself.
- G stays open: even with EXT461, 461300/99853 < s_17 <= U.

### EXT461-INDEP-COVER — SOUND

Checked three ways:
- Line-by-line review of indep_sweep.py: domain, kinks, floor/ceil cell selection, sentinels, activity update order, pair-union for triples, sqrt-decomposition and witnesses are all correct.
- The output files hash-match the summary, and the frozen checker is byte-identical.
- My own independent sweep (different axis, data structure and triple rule), validated by brute force, matches the producer's and the worker's minima exactly in every row it finished: 846+ of 7853 rows plus the 30 selected rows, with all witnesses agreeing. The Gamma minimum in row 6237 and the mutation witnesses reproduce.
Caveat: my own full replay was cut off before it finished, so the full cover rests on the worker's run of its reviewed code, plus agreement with the producer's histogram, plus my partial own replay.

### EXT461-INDEP-PREMISES — SOUND

My own xpremises.py checks all of this exactly:
- D4 invariance for every site and every triple under all 8 maps.
- M = 16998427356 and 17*Gamma - M = 1921433.
- The rows chain from 0, with b_last = 207107/500000 > sqrt2 - 1.
- 125,648 vertex-derived containment quadratics are positive for all real u (checked with endpoints and the discriminant).
- The minimum margin is exactly 1e-12, in rows 7843-7846.

### LEMMA-U — SOUND

Re-proved it myself:
- The charge is upper semicontinuous and constant on open cells, and D_k is the closure of its interior.
- The cell criterion x_i < ceil(sup hi) and x_{i+1} > floor(inf lo) follows exactly, because the projection of the interior onto a strip is the open interval (inf lo, sup hi), with lo convex and hi concave.
- Tested by brute force (18/18 trials) and by the row-6237 closure check (C2).

### NO-EVENT-TIES — SOUND

I re-derived the tie criterion myself: a tie needs either |C/g| and |S/g| both <= N, or B*R*D an integer. My census reproduces the worker's: 806453250551 > N, B*R*D is never an integer, and S > 0 in every row. This is not load-bearing, since all three sweeps handle ties anyway.

### EXT461-THEOREM — SOUND

The CONDITIONAL label is correct. I re-derived the whole analytic chain myself and found no gap:
- legal-centre superset;
- strict containment for real u;
- D4 folding, including exactly pi/4;
- counting over disjoint closed cores, in the direction packing implies relaxation;
- scaling;
- compactness and attainment for the strict inequality.
The end-to-end packing control (C3) and the E1 control (U exceeds the bound by 0.0557) pass. It stays pending until master accepts it and my own full replay finishes. Even if accepted, G stays open.

