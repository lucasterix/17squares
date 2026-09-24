<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — ext461-analytic (non-author)

## Summary

# ext461-analytic: independent derivation of the EXT461 proof chain (A-20260924-010)
(REPORT.txt: the harness refused a REPORT.md write in this directory.)

## Claim or experiment
- Claim ID / family: EXT461 (external), weighted threshold covering with strict cores.
- Producer: Kleddamag (direction) with OpenAI Codex (research, code, certificate);
  lineage credited by them: Mira-acc/17squares ac464dd, Guzhou0806/N17 R038
  32edfd3, Joshua Levy jlevy/squares. Pinned: github.com/Kleddamag/
  17-squares-certified-bound, tag v1.0.0, commit a499e2c739ce7853fa04c8bcdc85caf1c2b01b37
  (MIT); global-certificate.json sha256 0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec.
  Team A base: codex/team-a worktree, queue revision 7 (c5e9ba0).
- Status of this audit: analytic chain SOUND with two textual repairs (O-1, O-2);
  the full-row computational premise CP stays CONDITIONAL (other workers).
- Exact statement audited: every admissible packing of 17 closed unit squares
  (arbitrary rotations, pairwise disjoint interiors, boundary contact allowed) in
  [0,s]^2 has s > 461300/99853 = 4.61979109...; same s_17 as PROBLEM.tex.
- Dependencies: none on our registry (not WP147, CM9, F15/I-X, RC1, nor any
  candidate C14-TOK, C14X, C13-TOK, RD-EXT, H16-R3, S1/S2/W+). Only premise not
  re-proved here: CP = "for all 7853 rows the minimum over open cells meeting
  the open centre domain is >= Gamma = 1000020517 units".

## Reading depth (SOURCE_POLICY)
Full, line by line: PROOF.md, README.md, VERIFICATION.md, ATTRIBUTION.md,
AUTHORS.md, exact_mixed.py, integer_sweep.py, verify.py, prepare_secondary.py,
upstream exact_parent_side_scan.js, and the adapted secondary checker (we rebuilt
it ourselves from the pinned bytes + secondary-adaptation.json into the scratch
runs dir; sha256 b145b1eb... matches; read, NOT executed). Partial:
independent_controls.py (l.1-120), audits/audit_candidate_schema.py. Certificate:
structure read, fully parsed by our own code (not copied into the repo). Evidence:
RESULT.json, structure.json, FINAL-VERIFICATION.json, release-environment.json,
bounds.json; per-row records of evidence/release-replay/python.json were read
programmatically for comparison only (information, not evidence). Master triage
ed0775d: REPORT.md, METHODS.md, EXTERNAL_TRIAGE.json, TEAM_A_NEXT.md,
triage_external.py (read; not used as a verifier). Not read: NOTICES/*, the jlevy
review (not acquired; no network). No producer code was executed by this worker.

## Proof (own derivation; full text in DERIVATION.txt)
Lemma 1 capacity: disjoint sets receive each point / 2-of-3 feature at most once;
w >= 0; so sum C(X_i) <= M. Lemma 2: concentric K in int P iff
B(|cos d|+|sin d|) < A (vertex criterion); Cor. 2': strict cores of
interior-disjoint parents are disjoint closed sets even if parents touch.
Lemma 3: with alpha = 1+ut, beta = u-t, containment for ALL u in [a,b] is a
sign-split pair of rational quadratics, checked exactly. Lemma 4: G-invariant
weights (all 8 maps verified), orientation mod pi/2, fold by the diagonal
reflection per parent; rows contiguous from 0 to 207107/500000 > sqrt2-1.
Lemma 5: legal centres [h, L-h]^2, h = (A/2) f(u); f >= min(f(a),f(b)) on
[a,b] by concavity of q(u) = (1+2u-u^2) - m(1+u^2); the union is exactly
[r, L-r]^2 and both checkers sweep exactly that set, querying exactly the open
cells meeting the open domain. Lemma 6: charge = signed sum of closed rectangle
indicators at every centre; new exact lemma: every triple has diameter < 0.39913
< B_min 0.99836, so no pair/triple rectangle is ever empty or degenerate (the
"omitted degenerate rectangles" clause is vacuous); USC of the logical charge
extends the open-cell bound to event lines, corners, tangencies and the domain
boundary. Assembly: 17 Gamma <= sum C(K_i) <= M contradicts surplus 1921433 > 0.
Lemma 7: the feasible-side set is closed (compact poses; containment and
interior-disjointness closed), non-empty (E1), up-closed, and misses (0, L/A];
hence s_17 = min exists and s_17 > 461300/99853.

## Verdicts on BRIEF items
1 strict core containment: SOUND.  2 disjointness incl. boundary points: SOUND.
3 capacities, budget, surplus: SOUND; the universal Gamma bound is CP
  (CONDITIONAL; 76-row own-code spot check agrees exactly).
4 symmetries, wraparound, endpoints: SOUND after O-1 (textual).
5 legal centre domain: SOUND; exactly the union (neither subset nor lossy superset).
6 closed event cells, degeneracies: SOUND (USC; degeneracy vacuous; no row has t=0).
7 rescaling, strict inequality by attainment: SOUND after O-2 (textual).
Objections: O-1 PROOF.md l.60 claims angles checked "throughout each interval"
while exact_mixed.py l.92 checks endpoints; repaired by monotonicity of
delta(u) (and confirmed by our whole-interval check). O-2 PROOF.md l.110 uses
monotonicity in the side length implicitly; repaired by one sentence.
No load-bearing objection; no counterexample. Full ledger: LEDGER.txt, ledger.json.

## Reproduction (own code, stdlib, exact; python 3.14.6 /opt/homebrew/bin/python3)
CERT=/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/repo/global-certificate.json
cd teams/team-a/runs/20260924-03/ext461-analytic
1) python3 premise_check.py $CERT  -> PASS_EXT461_NONSWEEP_PREMISES_ANALYTIC_OWN_CODE;
   M 16998427356, surplus 1921433, endpoint margin 1/1000000000000 (premise_check.out.json). ~5 s.
2) python3 degeneracy_check.py $CERT -> PASS_NO_DEGENERATE_THRESHOLD_RECTANGLES. ~1 s.
3) git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json > E1 (sha256 80517f41...);
   python3 e1_control.py $CERT E1 -> PASS, sum 11593844126 <= M (e1_control.out.json). ~2 s.
4) python3 sweep_spot.py $CERT $(cat sweep_spot.rows.txt) -> PASS_SPOT_ROWS 36 (~4 min);
   same with sweep_tight.rows1.txt / rows2.txt -> 20 + 20 rows; with --negate-theta 6237 2474 7852
   -> identical minima. Summary: sweep_spot.summary.json.
Script sha256: premise_check 4d511216..., e1_control f45c1f4d..., sweep_spot 11aed05c...,
degeneracy_check 7a5606d0.... Scope: 1-3 are complete exact checks of their
premises; 4 is a bounded sample (76 of 7853 rows), same method class as the
producer (arrangement + slab sweep + range minimum), not a different algorithm.

## Adversarial checks
- Non-author derivation of every step; producer checkers not imported or run.
- Negative control E1: exact rational E1 at V re-verified admissible (exact SAT);
  scaled by L/V and shrunk, its 17 disjoint closed squares carry total charge
  11593844126 <= M; only 6 of 17 reach Gamma (side 0.9866 < A: out of scope).
  EXT461 excludes only s <= 4.6198 < U, so E1 is not excluded. Team A relaxation
  witnesses (PAIR-WITNESS, N1, s', NCORE_r1) are fifteen-core relaxation
  witnesses at scale V, not packings; they cannot bear on an exclusion at L/A < V.
- At all 79 argmin cells: direct logical charge (closed-square membership in
  container coordinates) equals the sweep value; all 4 corners >= it (USC).
- Sign convention test (theta -> -theta) on 3 rows: identical minima.
- Producer's slab/cell counts reproduced exactly on 76 rows.

## Coverage gained and exact remaining gap
No new coverage of our own; this is an audit. If CP is confirmed by the fresh
complete replay (ext461-replay) and the code inspection (ext461-code) finds no
implementation defect, the analytic chain here supports ACCEPT of
s_17 > 461300/99853 (superseding 147/32 as the recorded lower bound; still far
from U). Until then EXT461 stays pending on CP only. Remaining gap to G is
unchanged: 461300/99853 < U. A full own-code replay with sweep_spot.py is
feasible (about 3.2 CPU-s per row, about 7 CPU-hours for 7853 rows, checkpointable
per row) and would be a non-author implementation of the same method class.

## Overall

ANALYTIC_CHAIN_SOUND_WITH_TWO_TEXTUAL_REPAIRS; EXT461 (s_17 > 461300/99853) remains CONDITIONAL only on the full-row computational premise CP. Recommend ACCEPT once the fresh complete replay and the code inspection pass; otherwise STILL_PENDING. No load-bearing objection and no counterexample were found. The E1 negative control is consistent.

### 1 strict core containment — SOUND

Lemma 2: a concentric core K lies in int P iff B(|cos d|+|sin d|) < A, by the vertex criterion. Lemma 3: in half-angle form (alpha=1+ut, beta=u-t), containment for every u in [a,b] reduces to sign-split rational quadratics. Own exact minimisation passes on all 7853 rows: min P > 0, and the endpoint margin minimum is exactly 1/10^12.

Repair / gap: none

### 2 disjointness including boundary points — SOUND

Corollary 2': K_i is contained in int P_i, and the open parents are pairwise disjoint, so the closed cores are pairwise disjoint including boundary points, whatever contacts the parents have. The counting lemma needs only disjoint sets.

Repair / gap: none

### 3 threshold capacities, budget, surplus; charge >= Gamma in every legal core — SOUND

Capacity is 1 for points and 1 for 2-of-3 triples (two disjoint 2-subsets would need 4 elements), with w >= 0. Exact budgets: M=16998427356, 17*Gamma-M=1921433, |accumulator| <= 26431672460 < 2^50. The universal bound C >= Gamma reduces soundly (Lemma 6) to the finite computational premise CP, which is not re-proved here.

Repair / gap: CP (all 7853 row minima >= 1000020517) is CONDITIONAL on ext461-replay and ext461-code. Own-code spot check: 76 rows agree exactly, including the global-min row 6237.

### 4 angle symmetries, orientation wraparound, interval endpoints — SOUND

Site and triple weights are invariant under all 8 container symmetries (verified exactly). Orientation matters only mod pi/2; each parent is folded individually by the diagonal reflection. Rows are contiguous closed intervals from 0 to 207107/500000 > sqrt2-1, and pi/4 is interior to the last row. The theta sign convention is not load-bearing: theta-negated minima are identical on 3 rows.

Repair / gap: O-1 (textual): PROOF.md l.60 says angles are checked throughout each interval, but code l.92 checks only endpoints. Repair: delta(u) is continuous and strictly increasing, so its interval image lies in [-pi/4,pi/4]. Also confirmed by the own whole-interval check.

### 5 legal centre domains — SOUND

The union of legal centre squares over u in [a,b] equals [r,L-r]^2 exactly, with r=(A/2)min(f(a),f(b)), by concavity of q(u). Both the Python and JS checkers sweep this set. Their per-slab queries select exactly the open cells meeting the open domain, so the domain is neither a subset nor a lossy superset. Producer per-row slab and cell counts are reproduced exactly on 76 rows.

Repair / gap: Faithfulness of the implementation is left to ext461-code.

### 6 closed event cells and degeneracies — SOUND

The logical charge is USC (a nonnegative combination of indicators of closed sets), which covers event lines, corners, tangencies and the domain boundary. New exact lemma: triple diameter < 0.39913 < B_min 0.99836, so no pair or triple rectangle is ever empty or degenerate, and the omission clause is vacuous. No row has t=0. At 79 argmin cells the logical charge equals the sweep value, and all corners are >= it.

Repair / gap: none

### 7 rescaling and strict optimum inequality via attainment — SOUND

Scaling by 1/A maps side-A parents in [0,L]^2 to unit squares in [0,L/A]^2. The feasible-side set is closed: poses lie in a compact space, and containment and interior-disjointness are closed conditions. It is also non-empty (E1) and up-closed, and it misses (0,L/A]. Hence s_17 > 461300/99853.

Repair / gap: O-2 (textual): PROOF.md l.110 uses monotonicity in the side length implicitly. Repair: a packing in [0,s]^2 with s<L/A is a packing in [0,L/A]^2.

### CP computational premise (full 7853-row sweep minimum >= Gamma) — UNVERIFIED

This worker did not replay CP in full. Own non-author code, same method class, covers 76 rows (36 sampled plus the 40 tightest) with exact agreement in minimum, slabs and cells; minimum 1000020517 at row 6237.

Repair / gap: Needs the fresh full replay (ext461-replay) and code inspection (ext461-code). Optional: an own-code full replay with sweep_spot.py, about 7 CPU-hours, checkpointable per row.

