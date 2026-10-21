<!-- Materialized by the Team A spawner from the worker's structured final output (wf_ef53309e-a3a). -->

# Result: atc-pilot

Status: **partial**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** independently audited candidate. xaudit-atc-pilot is SOUND on every item and replayed everything with its own code. There are wording notes N1/N2: display t in [42.1048, 42.4941] deg by inward rounding.
- **Dependencies:** Lemma ATC, which is master-accepted in the ATC_ADMISSION.md scope (b90787a). The box application still has to be admitted separately; the master's scope explicitly does not promote interval pilots. Also accepted C14-FOUND.
- **Gate outcome:** STOPPED by the predeclared stop condition. Box (7,8) exceeded the 1200 CPU-s per-box cap, with no survivor found. The strip is NOT covered. No escalation was run.
- **Exact gain against the ACCEPTED scopes:** one closed tilt box, I_7 x I_7 (side 1/256 in m, t about 42.10-42.49 deg), for the si12 pair type (0102,0102;-,-). It is a positive-measure exclusion around the old coupled-relaxation witness, which sits at its corner. It is conditional on ATC and on admission of the box method. Nothing else is covered: 119 of the 120 strip boxes and all other si12 types, signs and residuals remain open.
- **Proposed contribution category (conditional):** a tiny proof ingredient/box, plus a cost obstruction of this configuration. It is not a model counterexample: all 25 grid points of box (7,8) are excluded, and no feasible point was found.
- **Remaining gap:** the si12 residual (28 multisets) and si138. k >= 4 is untouched.
- **Proposed decision:** STOP this pilot route, as the gate requires. No scale-up and no cheaper-refinement rerun (that would be algorithmic, not new mathematics).
  - Reopening condition: new information beyond ATC(a). Candidates are ATC(b) probes, TS2 between T chords, or the SHARED-ANGLE/VS rows whose premise (token centres plus forced branches) the SAC decision named.
  - Future pilots enforce their CPU caps with an external alarm (audit recommendation).

## Report

REPORT: atc-pilot (Team A run 20260924-13; A-20260924-014 P2 / A-20260923-007), the single gated pilot. The harness refused REPORT.md, so REPORT.txt is the report file. This summary gives its full substance.

STATUS: STOPPED by the predeclared stop condition. The result is partial. One closed tilt box of side 1/256 is certified exactly (candidate TEAM-A-R13-ATCBOX77). The strip is NOT covered, and no escalation was run. Bounds are unchanged: 461300/99853 < s_17 <= U. G and OPT are unresolved. E1 (k=7, outside C14) is not in this model's domain and is never excluded.

Provenance and tools:
- Worktree codex/team-a at HEAD 48c61f5e; queue revision 17 at 708739c.
- Own code, Python standard library, exact Fractions. Git was used read-only. At most 2 processes ran at any time.
- Interaction code was read and pinned, not imported: tp_point.py (c9fc5f86), tp_general.py (dc8a1c6a), tslib.py (38bc0a8c), w14_check.py (c0f51b4e), LEMMA_ATC.md (7a73b72b). All match the producer's SHA256SUMS.

1. TARGET AND PREDECLARED CONFIGURATION (PILOT_CONFIG.txt, pinned in out/PRE_RUN_SHA256.txt)
- Model: the T-only ATC model with three rows:
  - the C14X typing box of cell 0102 (C14-FOUND);
  - single-square ATC(a) on the 328 band lines of tp_point.py, using the Fix tokens of H={(0,1),(1,2)};
  - disjoint interiors of the two T squares.
- Signs are (-,-). The tilt variable is m=tan(t/2).
- Strip: |m-M0|<=1/32 intersected with [r3,M], where M0=497689/1280000 and M=41422/100000.
- Grid: I_j=[M0-1/32+j/256, min(.., M)] for j=0..14. That gives 120 boxes with i<=j (label exchange), processed in rings around (M0,M0).
- Enclosures:
  - Lemma OCT inner octagon K=kappa R_th0 Q cap kappa R_th1 Q, with kappa=(1+cos Delta)/2 <= cos(Delta/2).
  - Chord extremes are taken at the corners of the centre box.
  - Typing box Z(I) uses f_lb=f(w_up).
  - Pair test: an exact aggregate Minkowski/SAT condition over the endpoint edge normals.
- Centre quadtrees: start depth 5, maximum depth 18.
- Caps: 1200 CPU-s per box, 6300 CPU-s for the pilot lane, 2 CPU-h overall.
- Floats are used only to choose which line to try and which boxes to split. Every refutation is decided exactly.

2. RESULTS
- (R1) THEOREM ATCBOX77 (CONDITIONAL on TEAM-A-R08-ATC).
  - Class: every admissible packing at L<=V in C14^c(H) (si12). Closed squares, disjoint interiors, contact allowed, open chords.
  - Statement: no two sign(-1) T squares are both typed in cell 0102 with m_0 and m_1 in the closed interval I_7=[492689/1280000, 497689/1280000] (t in [42.1047, 42.4942] degrees).
  - The witness tilt point (M0,M0) is a corner of this box.
  - Certificate: 4756 leaves (2668 refuted on named lines, 2088 kept, depth <= 12); the exact pair condition holds on 8 normals.
  - Replayed by the independent checker: PASS.
- (R2) STOP at box I_7 x I_8 = [492689/1280000, 497689/1280000] x [497689/1280000, 502689/1280000]. It was not refuted because it exceeded the 1200 s per-box cap. The cap is only checked between rounds, so the process reached 1412 CPU-s; the worker then killed it. This is logged in out/pilot.log.
- (R3) Uncovered: 119 boxes with i<=j (list in out/UNCOVERED.txt), plus their mirror boxes. Box (7,8) failed. The other 118, including (8,8), were not processed.
- (R4) Feasible-point search in box (7,8) (51 CPU-s):
  - All 25 exact tilt pairs of a 5x5 grid are point exclusions.
  - No feasible point was found, so no model obstruction is exhibited.
- (R5, HEURISTIC) In box (7,8), the worst aggregate excess is 0.0416, 0.0176 and 0.0068 at centre depths 12, 13 and 14. The opposite normal stays at -0.00057. Extrapolating the trend gives a limit near -0.002. The failure looks like a refinement-cost failure.
- (R6, DISCOVERY, not counted) Box (8,8) was refuted at depth 16 in a run that was not saved.

3. CONTROLS
- Point mode reproduces TP POINT EXCLUDED (--) with the producer's exact round counts.
- Cross-pair control on the nine actual 16-square packings (si20; used to test the box machinery):
  - 20 tilt-interval combinations.
  - No box containing an actual centre was refuted, at any depth from 0 to 18 or on any of the 328 lines.
  - The pairs are admitted, so the soundness stop was not triggered.
- The si12 coupled witness is refuted in its tilt boxes.
- atcbox_check.py uses independent code (clipped polygon, edge-intersection chords, greedy decision, integer extremes): PASS.
- All 8 certificate mutations were rejected.
- Exact samples: 400 actual squares from refuted leaves violate ATC(a); 400 actual pairs from kept leaves overlap.

4. FOR THE JOB
- Implied: the si12 pair type (0102,0102;-,-) has no packing with both tilts in I_7. This is a positive-measure box. The coupled R14^X14 relaxation has a witness at its corner.
- Not implied: the rest of the job's tilt domain, the other si12 types, the other signs, si4, si138, C13 or k>=4. No job, orbit or class is closed.

5. BUDGET: at most about 2400 CPU-s in total (pilot 1412, discovery at most 820, checks and replays about 160). This is under 2 CPU-h.

6. REPLAY: run zsh replay.sh from the directory (about 72 CPU-s). It prints PASS for check, mutations, sample and control, and then "25 excluded, 0 not excluded".

7. RELEVANCE
- Validity stage: reported, with an exact own-code independent replay. There is no non-author audit yet.
- Dependency status in control/claims.json at 708739c:
  - C14-FOUND: accepted-master-audited.
  - H16W105: accepted-master-audited (inactive here).
  - TEAM-A-R08-ATC: not registered (a Team A candidate with a SOUND non-author audit). It is the only non-accepted dependency.
- Exact gain against ACCEPTED scopes: one box I_7 x I_7 of the si12 residual, which no accepted scope covers. It upgrades the point exclusion TP(i)(--) to a positive-measure box. The gate's success criterion is not met.
- Remaining gap: 119 of 120 boxes, and everything beyond the strip.
- Proposed decision: STOP per the gate, with no scale-up. Give the (7,7) certificate to the planned non-author adversary.
  - Proposed category: a cost obstruction of this configuration, not a model counterexample, plus a tiny proof ingredient (candidate).
  - Reopening condition: new information beyond ATC(a), such as ATC(b) probes or TS2 between T chords.
  - A cheaper refinement schedule would be an algorithmic change. It is not new mathematics and is not authorised here.

## Exact statements

- **TEAM-A-R13-ATCBOX77** [CONDITIONAL] (Closed tilt box I_7 x I_7 (side 1/256 in m; t in [42.1047,42.4942] degrees for both squares); all centres; closed squares; disjoint interiors; boundary contact allowed; open chords. Dependencies: TEAM-A-R08-ATC (not in claims.json at 708739c; Team A candidate, non-author audit SOUND) and C14-FOUND (accepted-master-audited).): No admissible packing at L<=V=11689/2500 in C14^c(H), H={(0,1),(1,2)} (si12), has two T squares of sign -1 that are both typed in cell 0102 with m_0 and m_1=tan(t/2) in the closed interval I_7=[492689/1280000,497689/1280000]. Equivalently, the T-only ATC model is empty on the closed tilt box I_7 x I_7 for (0102,0102;-,-). The committed witness tilt point (497689/1280000, 497689/1280000) is the corner of this box.
  Replay: cd teams/team-a/runs/20260924-13/atc-pilot && /opt/homebrew/bin/python3 make_cert.py && /opt/homebrew/bin/python3 atcbox_check.py
- **LEMMA-OCT** [PROVED] (Unit square Q=[-1/2,1/2]^2; all such angle intervals.): For th0<th1 with Delta=th1-th0<pi/2 and 0<kappa<=cos(Delta/2), the octagon kappa R_th0 Q cap kappa R_th1 Q lies in R_theta Q for every theta in [th0,th1]. The pilot uses kappa=(1+cos Delta)/2, which is rational for rational m.
  Replay: (analytic; exercised by /opt/homebrew/bin/python3 atcbox_sample.py 400)
- **PILOT-STOP-7-8** [COMPUTED] (Pilot configuration of PILOT_CONFIG.txt (centre depth <= 18; 328 lines).): Box I_7 x I_8 = [492689/1280000,497689/1280000] x [497689/1280000,502689/1280000] was not refuted within the predeclared limits. The per-box CPU cap of 1200 s was exceeded; the process was killed at 1412 CPU-s. The pilot stopped, and 119 of the 120 boxes with i<=j remain uncovered (out/UNCOVERED.txt).
  Replay: zsh run_pilot.sh (not re-run: it would redo box (7,7) and stop at the cap on (7,8))
- **FEAS-7-8-GRID** [COMPUTED_RIGOROUS] (The 25 grid tilt pairs; signs (-,-); si12 cell 0102 twice.): The T-only ATC model (328 lines, typing, T-T) is exactly empty at each of the 25 rational tilt pairs of the 5x5 grid of I_7 x I_8. No T-only-ATC-feasible point was found, so no obstruction is exhibited. These are measure-zero point statements only.
  Replay: /opt/homebrew/bin/python3 feas_search.py 7 8 5 580
- **BOX-MACHINERY-CONTROL** [COMPUTED] (Finite controls; a consistency check of the implementation, not a proof.): For the nine actual 16-square cross-pair packings (si20, cells 0101/0202) and each 1/256 tilt interval containing their m (20 combinations): every dyadic box containing an actual centre, at depths 0 to 18, is refuted on none of the 328 lines, and the depth-18 box pairs are not certified as overlapping. In addition, 8 of 8 certificate mutations are rejected, and 400+400 exact samples pass.
  Replay: /opt/homebrew/bin/python3 atcbox_control.py; /opt/homebrew/bin/python3 atcbox_mutations.py; /opt/homebrew/bin/python3 atcbox_sample.py 400
- **FAILURE-DIAGNOSTIC-7-8** [HEURISTIC] (Float-guided diagnostic after the STOP.): In box (7,8), the worst aggregate pair excess is 0.0416, 0.0176 and 0.0068 at max centre depth 12, 13 and 14 (the opposite normal is -0.00057). Extrapolating suggests a negative limit near -0.002, i.e. a refinement-cost failure rather than a model obstruction.
  Replay: /opt/homebrew/bin/python3 disc/margin.py 492689/1280000 497689/1280000 497689/1280000 502689/1280000 14

## Remaining gap

The pilot stopped at box I_7 x I_8 (CPU cap exceeded; not refuted, and no feasible point found). 119 of the 120 strip boxes with i<=j, and their mirrors, are uncovered; the exact list is in out/UNCOVERED.txt. Only I_7 x I_7 is certified, and it is conditional on TEAM-A-R08-ATC. Also untouched:
- the rest of the pair type's tilt domain [r3,M]^2;
- the other five si12 same-cell types;
- the other sign classes;
- si4, si138, C13 and k>=4.
No job, orbit, class or bound is closed. The certificate has had no non-author audit yet. Per the gate there is no escalation. The reopening condition is new information beyond ATC(a), such as ATC(b) probes or TS2.
