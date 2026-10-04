<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the iface worker's
stage-1 final reply (workflow wf_2f641b79-9ed); the worker's REPORT.md write was
blocked by the harness. Adversary: ../iface-adv/AUDIT.md. -->

# iface stage 1: interface stress certificate (B-20260924-011)

- Claim ID / family: candidate TEAM-B-R0924-07-ISC (claim.json); family: inter-component
  aggregation / local rigidity (LP duality, equilibrium stress).
- Producer: Team B worker iface, run 20260924-07, checkout codex/team-b at 27c7e26e;
  master inputs read at origin/main 7779d0f2.
- Status: author candidate, exact-replayed by the author only. No independent analytic
  audit. Adversary iface-adv should attack first: Lemma 2.1 (SAT arc argument), step (B2)
  (twin allowance), gradient/sign bookkeeping in (B3).
- Independence: MECHANISM.md (sha256 8e004a69...) was written before any NOTCH or centre-stars
  material was read; no file under research/master/centre-stars-* was opened in this stage.
  The allowed inputs control/STATUS.md and control/claims.json contain one-line summaries of
  NOTCH/CENTRE-STARS, seen incidentally; the mechanism does not use them.
- Sources: repository files only; no web source. One `git fetch origin` at start (no output;
  origin/main already 7779d0f2); otherwise read-only git show/log/ls-tree/grep.

## Exact statements (INTERFACE.tex)
Closed unit squares, closed container [0,L]^2, contacts allowed; hypotheses only on listed
pairs/walls; all other squares and pairs unrestricted.
1. Lemma 3.2 (stress identity): balanced certificate (exact force balance at u*, right+top
   multipliers sum to 1) => for all centres, frames, L:
   sum lambda_k sigma_k + sum wall slacks = L - Phi(u) + sum lambda_k (n_k - n_k*).(c_j - c_i).
2. Theorem A: frames exactly u*, centres in open polyhedron D(u*), stressed pairs
   interior-disjoint, stressed walls respected => L >= Phi(u*).
3. Theorem B: |eps_i| <= eta, |c_i - c_i^0|_inf <= rho, rational (BF) => L >= Phi(u*) - Delta(eta,rho).
4. Instance ISC-E1V-10: squares I={1,3,4,7,8,11,12,13,15,16} (4 components), 10 stressed pairs,
   5 cross-component: (1,7),(7,15),(3,15),(4,16),(12,13); 7 wall multipliers;
   Phi* = a/b ~= 4.6755300936046673.
5. Corollary 5.2: (i) witness in D(u*) at 2337/500 < Phi*: excluded with all placements in
   D(u*) at frames u*; (ii) frames within 1e-3 rad and centres within 1/200 of the witness =>
   L >= 4.67456 (eta=1/2000, rho=1/100 => L >= 4.67500). Squares 0,2,5,6,9,10,14 free.
6. Proposition 5.4: each of the 45 pairs of I is disjoint at some point of that box
   (frames u*, L=2337/500, all ten contained) -> no single-pair condition excludes the box.
7. Proposition 6.1 (S1 false): exact legal ten-square configuration, square 7 rotated by
   2atan(1/250) in [0.0079999,0.008] rad, others exact, centres within 1/100 of the witness,
   ten designated gaps exactly 0, L' ~= 4.6731057 < 2337/500.

## Proof
Complete in INTERFACE.tex (7 pages; pdflatex in %TEMP%\tb_tex_iface; no errors, one 2.7pt
overfull). Dependencies: planar convex separation theorem, Taylor's theorem, exact rational
arithmetic; SAT for closed squares proved there. SHORT-NEIGHBOUR used only to name components.

## Reproduction
python teams/team-b/runs/20260924-07/iface/check_interface.py (stdlib, Fractions, ~0.3 s);
prints "PASS: ISC-E1V-10 certificate exact (force balance, Phi*=4.67553009360467) ...",
writes CHECKS.json. Inputs pinned by sha256 (1436aff5... witness, 80517f41... E1V; match the
master short-neighbour CHECKS.json). Checked: force balance/normalisation; exact identity at
witness and E1V; fixed-frame branch forcing (worst -0.05657 witness, -0.05578 E1V); (BF) and
Delta for three boxes; E1V legality (136 pairs, containment), V >= Phi*; witness has exactly
ten cross overlaps and passes all 136 distance-angle rows; components; contact equality
control; collectivity control; counterexample legality (45 pairs, containment, box, exact
rotation, ten zero gaps) and consistency with Theorem B at eta=1/125 (bound ~4.66667 <= L').
Discovery (not evidence) in discovery/: disc1 exact simplex (<1 s), disc2 float gradient,
disc3 primal LP (5 runs ~2 s), disc4 one dual LP (<1 s); total << 5 CPU-min.

## Adversarial checks and controls
- E1V: in D(u*), stressed gaps >= 0, V - Phi* ~= 6.99e-5 = weighted slack sum exactly;
  retained. E1 at U: Phi* - U ~= 1.2e-13 (numerical only), so E1 cannot have exactly the
  rational frames u* with centres in D(u*); nothing depends on it. Box bounds with eta>0 lie below U.
- Contact control: axis square + 3-4-5 square, L=12/5, corner-to-side and wall contacts;
  Phi = L, sigma = 0.
- Joint witness: negative designated gaps are exactly the five cross pairs; intra gaps
  (~2.7e-6) and wall slacks >= 0; weighted cross sum ~ -2.042e-3 <= L - Phi* ~ -1.530e-3.

## Result review (control/RESULT_REVIEW.md)
- Validity stage: reported author candidate; exact author replay; no independent audit.
- Exact new information: an exact balanced stress on ten squares in four components forcing
  L >= Phi* (~U) at the E1V frames on an open centre polyhedron containing both E1V and the
  witness, and L >= 4.67456 on a 10-pose box (1e-3 rad, 1/200). The five cross-component
  contacts carry the witness's whole deficit.
- Overlap with accepted scopes: the witness point was already excluded (all-chord via 0/10/12;
  WALL-ADAPTIVE-CORE radius-1e-6 single-pair neighbourhoods with one angle free). It passes
  the 136 distance-angle rows / JOINT-CEILING rows. SHARED-ANGLE not tested. New vs this
  union: domain size (boxes exceed the overlap depths; Prop. 5.4: no single-pair condition
  covers them), the quantitative bound near U, independence from squares 0,2,5,6,9,10,14.
  ISC frees no angle, so it does not subsume the wall-adaptive all-angle statement.
- Bounds/domains: no scalar change (461300/99853 < s17 <= U). New local excluded domains only.
  k=7 not affected beyond this E1-basin neighbourhood; E1 is a feasible control only.
- Potential category (conditional): proof ingredient (local interface-rigidity certificate) +
  method obstruction (Prop. 6.1: ten-square skeleton is frame-local). Kandidat fuer einen
  Fortschritt in Aufgabe B-011; Pruefung offen. Not a breakthrough.

## Consumer (k=7) and remaining gap
- Inputs: ten labelled squares with frames within eta of u* and centres within rho of c^0
  (or in D(u*) at exact frames) = an E1-basin leaf of a future k=7 decomposition. No accepted
  theorem supplies such boxes for arbitrary k=7 packings: consumer not available today.
- S1 exactly refuted. One discovery LP (not evidence; branch forcing unverified) at the rotated
  frame gave ~4.67566 via a different network using (0,10),(7,10),(0,5),(5,16).
- G1 torque-balanced certificate (angular gradient zero on tilted squares) over the optimal
  dual face, needed beyond ~1e-3 rad = second-order local optimality of E1; unproved.
  G2 availability/reduction into the basin (essentially global). G3 nothing certified in
  [box bounds, U).

## Decision
Stop numerical expansion (no box coverage, frame sub-boxes or larger LPs). At most one bounded
follow-up on master decision: a single exact search for a torque-balanced combination of
stress networks at u* plus exact re-verification of Theorem B. Reopening condition: the master
values E1-basin leaves for G or a k=7 decomposition. Stage 2 (NOTCH comparison) proceeds as
planned; it should test whether the five cross interfaces are notch-type contacts.
