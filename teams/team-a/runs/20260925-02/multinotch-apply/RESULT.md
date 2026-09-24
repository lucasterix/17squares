<!-- Materialized by the Team A spawner from the worker's structured final output (wf_859dc37c-0d2). -->

# Result: multinotch-apply

Status: **partial**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** reported, with exact certificates. There is no separate non-author check, which fits the bounded 60-minute wave.
- **Result:** delivery type (a) as an exact demonstration, but with NO gain over the actual model.
  - On the six two-notch corner domains of si12 (0102,0102;-,-) I_7 x I_8, each notch separately admits an orientation, yet the shared orientation is excluded (exact certificate, e.g. D-c on a 1/1000 box).
  - Against the ACTUAL model, however, nothing changes. **R-A:** every notch rectangle is an XR avoidance row already present at the same angle, so the exact feasible set is unchanged. **R-B:** the model pins the tilt to a 0.39-degree arc, and on every named box one notch's rows already fail on the whole arc.
- **Precise unavailable premises for a genuine gain:**
  - (P1) notch rectangles that are NOT already exact same-angle rows of the model, i.e. a proved forced body outside XR and the container;
  - (P2) orientation freedom that meets the per-notch arcs separately but misses their intersection.
  Neither is present in existing immutable data.
- **Gain against the ACCEPTED scopes:** none.
- **Proposed decision:** stop. I_7 x I_8 remains unresolved and DEFER stays. Reopen only with P1 and P2.
- **Budget:** the wave used about 16.5 minutes of wall time. The measured CPU (audit about 5 s, apply about 35 s) was well within the 60 min / 10 CPU-min limit.

## Report

multinotch-apply (A-018 part 2), Team A run 20260925-02, queue revision 28 at 712d8a2. The harness refused REPORT.md, so REPORT.txt is the report; its full text follows.

MULTINOTCH-APPLY: bounded applicability assessment of MULTI-NOTCH. I did not write MULTI-NOTCH, NOTCH, XR or the run-20 consumer. Bounds are 461300/99853 < s_17 <= U, and the outcome is open. About 35 s of CPU with one process at a time, about 30 min of wall time. No search, no LP.

DELIVERY: type (a).
- The named input is the six two-notch corner domains of the si12 (0102,0102;-,-) consumer on I_7 x I_8. They are the pairwise intersections of the run-20 premise sub-boxes for the same T (premise_check_output.json at 57d0ea53, sha256 cf3b6ea3...f279).
- For each of T0 and T1:
  - D-a: v0+ window [11811/4000, 9189/2500] with h3- window [1, 4189/2500].
  - D-b: v2- window [2, 6689/2500] with h1+ window [3937/2000, 6689/2500].
  - D-c: v2- window [3, 9189/2500] with h3- window [2, 6689/2500].
- The notch rectangles are XR rectangles rebuilt from xr_structure. Positive size, common edge, a+b<1 and 0<d<1/2 are asserted exactly at the corners of each box. The audited cardinal table agrees with direct exact SAT geometry 20/20 at each named point.

Exact inequality (COMPUTED_RIGOROUS; the exclusion is CONDITIONAL on XR), worked for D-c:
- The point is P=(11183/5000, 3993/1250). The per-notch segment values |.|^2 are 25916161/10^8 and 24235109/80000000, both >= 1/4, so each notch separately admits an orientation.
- Certificate: v=(243/1250, 941/2000), w=(9939/20000, 1183/5000), t=38004593/58498285.
- |tv+(1-t)w|^2 = 1411053119336169/5849828500000000 < 1/4.
- On the box P+[-1/2000,1/2000]^2, the coordinatewise upper-bound vectors give 1415086284415649/5849828500000000 < 1/4.
- D-a and D-b behave the same way at the points and boxes listed in REPORT.txt.

Lemma C (PROVED; it needs only NOTCH necessity plus Cauchy-Schwarz): the certificate excludes every angle on the box.

Comparison with the ACTUAL model (T at one pose with m in I_T, exact avoidance rows for all 28 XR rectangles):
- R-A (PROVED; the NX forward implication). Any XR-feasible pose satisfies every notch row at its own u. So the MULTI-NOTCH exclusion is contained in what XR already excludes, and the exact feasible set is unchanged.
- R-B (COMPUTED_RIGOROUS). The model pins the tilt to an arc of 0.39 degrees. On every named box, for both sign conventions, ONE notch's rows already fail on the whole arc. The proof uses the chord bound (lam+mu)^2 <= 2/(1+p.q) with rational arc endpoints. So per-notch NOTCH at the actual angle already excludes these boxes.
- HEURISTIC (floats): with a free angle, splits occur at 31 to 910 of 3721 grid points per domain; restricted to either actual arc, there are 0.

Controls:
- S1J-WIT78 T0 lies in D-b. Its hull value is 25600997/10^8 >= 1/4, the rows hold, and SAT confirms it misses all four rectangles, consistent with R-A.
- E1 (k=7) lies outside si12. It is never excluded, and no claim is made at any L.
- The three-square and four-rectangle examples were used as controls only.

Precise unavailable premise for any genuine gain:
- (P1) notch rectangles that are not already exact same-angle avoidance rows of the model, i.e. a proved forced body outside XR and the container;
- (P2) orientation freedom that meets the per-notch arcs separately but misses their intersection.
Neither is present in existing immutable data.

Dependencies (status from control/claims.json at 712d8a2):
- NOTCH: accepted-master-audited (per-angle rows, necessity direction).
- MULTI-NOTCH: master-proof-audit-pending. Only its certificate direction is used, and that direction is re-proved here.
- TEAM-A-R16-XR: unregistered candidate.
- Lemma TY: unregistered pilot lemma, used only for naming the domains.
- C14-FOUND, ATC, ATCBOX77 (I_7 x I_7 only), S1J-78 (disjoint neighbourhood) and EXT461: accepted-master-audited.
- S1J-WIT78: candidate-master-integration-pending (control only).
- E1: inherited-exact. G and OPT: unresolved.

Replay: from the worktree root, run PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260925-02/multinotch-apply/apply_check.py. The first line must be "PASS multinotch-apply exact checks". Never run it with -O.
- sha256 apply_check.py c0fb59fa...6a5e
- sha256 apply_check_output.json a01a6c2f...14ce
- sha256 disc_corners.py (DISCOVERY) 2ce35a98...2cf2d

RELEVANCE
- Validity stage: reported by a non-author. The exact certificates are COMPUTED_RIGOROUS; Lemma C, R-A and the arc bound are PROVED. Not yet audited.
- Exact gain against ACCEPTED scopes: NONE. No domain is admitted, and the bounds are unchanged. The named boxes lie in the unresolved si12 I_7 x I_8, their exclusion is conditional on the unregistered XR, and XR implies it (R-A), as do the per-notch rows at the actual tilt (R-B).
- New information: the separate-versus-shared distinction does occur on real consumer data, but only for a free angle. It disappears under the model's tilt pin. This is a method obstruction for this consumer.
- Remaining gap: P1 and P2, plus MULTI-NOTCH admission with the wording repairs R1-R4.
- Proposed decision: no_demonstrated_gain for applicability. Keep MULTI-NOTCH as a proof ingredient. No consumer, campaign or runtime study. Reopen only if a forced body outside the model (P1) arrives on a domain with wide orientation freedom (P2).

## Exact statements

- **MNA-CERT-Dc** [CONDITIONAL] (Closed unit square vs closed XR rectangles; interiors disjoint and contact allowed; 0<d<1/2 and a+b<1 verified exactly at the box corners; L<=V): For T in {T0 (m in I_7), T1 (m in I_8)} of si12 (0102,0102;-,-), with the notch rectangles taken as the XR rectangles bounding v-band-2 window [3,9189/2500] (T left of the band) and h-band-3 window [2,6689/2500] (T below the band): every centre in P+[-1/2000,1/2000]^2, P=(11183/5000,3993/1250), is excluded for every orientation. The exact certificate uses the upper-bound vectors v=(243/1250,941/2000), w=(9939/20000,1183/5000) and t=38004593/58498285, giving 1415086284415649/5849828500000000 < 1/4. At P each notch separately has squared segment distance >= 1/4. The same holds for D-a at (14777/10000,807/250) and for D-b at (22513/10000,6163/2500), each with radius 1/2000.
  Replay: cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260925-02/multinotch-apply/apply_check.py
- **MNA-LEMMA-C** [PROVED] (Any finite set of cardinal notches satisfying the NOTCH hypotheses, at one prescribed centre): If nonnegative row vectors are componentwise bounded by v-bar, and some convex combination z of the v-bar vectors has |z|^2 < 1/4, then no nonnegative unit frame u satisfies every row v.u >= 1/2. Consequently, by NOTCH necessity, no orientation avoids the notch rectangles.
  Replay: -
- **MNA-RA** [PROVED] (Consumer model: XR rows + typing + [0,V]^2 + T0-T1, with m in I_T): On the si12 I_7 x I_8 consumer, every centre excluded by the MULTI-NOTCH certificate built from XR notch rectangles is already excluded by the consumer's exact same-pose XR model. Adding the multi-notch rows leaves the model's exact feasible set and its projection unchanged (NX forward implication, corrected scope).
  Replay: -
- **MNA-RB** [CONDITIONAL] (Named boxes; tilt arcs 2atan(I_7) and 2atan(I_8)): On each of the six named radius-1/2000 boxes, and for both sign conventions of the I_T tilt arc (u from t or from 90deg-t), a single notch's rows fail for every u on the whole arc. The certificate is M^2*2/(1+p.q) < 1/4 with rational endpoint frames p,q. So per-notch NOTCH rows at the model's actual angle already exclude the boxes.
  Replay: cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260925-02/multinotch-apply/apply_check.py
- **MNA-GRID** [HEURISTIC] (Six corner domains; floating-point discovery only): On a 61x61 float grid of each corner domain, the split 'each notch feasible, shared angle infeasible' occurs at 31 to 910 points when the angle is free, and at 0 points when the angle is restricted to either single actual tilt arc.
  Replay: -

## Remaining gap

Two premises are missing on one unresolved domain: (P1) notch rectangles that are not already exact same-angle avoidance rows of the model, i.e. a proved forced body outside XR and the container; and (P2) orientation freedom that meets each per-notch feasible arc but misses their intersection. In si12 I_7 x I_8, every notch rectangle is an XR row and the tilt is pinned to a 0.39-degree arc. MULTI-NOTCH master admission, with repairs R1-R4, is still pending. XR is unregistered. No bound changes.
