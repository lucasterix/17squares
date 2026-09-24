<!-- Materialized by the Team A spawner from the worker's structured final output (wf_f09faa69-86c). -->

# Result — adversary-rks1

## Summary

FULL REPORT (teams/team-a/runs/20260924-01/adversary-rks1/REPORT.txt; the harness refused REPORT.md, so this .txt is the report)

adversary-rks1: non-author adversary of TEAM-A-R02-C14RKS1 (c14-rev5-lemmas)

- Worker: adversary-rks1, Team A run 20260924-01 (queue revision 5, eb7d432). I authored none of the object.
- Object: teams/team-a/runs/20260924-01/c14-rev5-lemmas/ at commit 00eafc0. Its MANIFEST_SHA256.txt was re-checked and every entry is OK; the directory is unchanged against 00eafc0. Master input: git show f2ed548:research/master/h16-c14-review-20260923/MASTER_LEMMAS.tex. Relaxation definitions: C14X.md section 3 (f2ed548 inputs) and ORBIT20.md section 3 (c14-orbit20). I also read both kernels' row code.
- My claim: TEAM-A-R02-RKS1ADV (candidate; claim.json). Status: complete for this brief (VERDICTS.json).
- Scope: C14 means exactly three unsigned tilts > 1/64 and fourteen <= 1/64. Squares are closed unit squares with disjoint interiors, and boundary contact is allowed. The container is [0,L]^2 with L <= V = 11689/2500, treated as [0,V]^2. The tilt parameter is m = tan(t/2) in [1/128, M], with M = 41422/100000, r = 54310919/2^30 and W0 = 5479/5000. Tilt boxes are closed.

VERDICTS
1. Generalised reduced S1: SOUND.
2. Triple cut E'_3 and Rule 2: SOUND.
3. Cross-pair (0101,0202) obstruction: SOUND and strengthened. Its wide-wide/Rule-2 consequence was supported only for signs (+,+); I repaired it for all four sign pairs.
4. Integration module: GAP G4-1, with an exact repair, plus hygiene, hardening and provenance findings.

E1 negative control: E1 (L ~ 4.67553 < V) has 7 tilts > 1/64 and 7 widths > W0, computed exactly from the 60-digit data read as rationals. So E1 is not in C14, and nothing in the object or here excludes it.

ITEM 1: generalised reduced S1 is SOUND (PROVED; own exact checker adv_s1_general.py)
- Setting. Take two A squares with centre difference (dX, dY). The S1 options are:
  - x s1 s2: s1 dX + s2 dY/64 >= 1;
  - y s1 s2: s1 dY + s2 dX/64 >= 1.
  Both kernels use this naming (o20_verify Inst.aa/_lin and kc_strong SInst._aa).
- Proof. Suppose the closed node box gives sx dX >= 0 and sy dY >= 0 at every point. Then:
  - x{sx}{sy} - x{s1}{s2} = (sx - s1) dX + (sy - s2) dY/64 >= 0, because each term is 0 or twice a nonnegative quantity;
  - the same holds for the y-options;
  - so the 8 options hold at a point if and only if x{sx}{sy} or y{sy}{sx} holds there.
- Boundaries: only the closed inequalities are used. At dX = 0 or dY = 0 both signs give the same value, so no strictness is needed.
- The per-node check is sufficient:
  - the rows of the chosen option are used only in descendant nodes;
  - z-splits only shrink boxes (I read check_tree and check_tree_c);
  - every configuration that reaches a leaf lies in the box of the 'ad' node, where it satisfies a kept option.
- Exact checks:
  - dominance holds in all 32 sign/option cases;
  - the kept forms equal |dX| + |dY|/64 and |dY| + |dX|/64 at 1600 exact points;
  - Fix boxes: exactly 72 pairs are determined and 48 are not, with min |difference| = s - d = 4913/20000 > 0;
  - for all 120 hole pairs, my own W14 and W+ boxes lie in Fix;
  - 12:21 box maxima match the object: -63869/256000 and -11199/51200 for the impossible options, and 440067/256000 for the dominated ones.
- Mutations rejected by both kernels: dominated names, impossible names, exchanged subtrees, and pair 12:23.
- Same-column pair 01:02:
  - refused at the root and after one split;
  - accepted after the two splits X_01 <= c <= X_02 (options x++ and y++);
  - accepted in the mirrored case (options x-+ and y+-).

ITEM 2: triple cut and Rule 2 are SOUND (PROVED; own exact checker adv_rule2_check.py)
- Each A square has width <= 1 + t <= 65/64 < W0.
- If two exceptional squares had width <= W0, there would be sixteen narrow squares. The inscribed disk of the third square would then contradict H16-R3 (master-ACCEPTED). So at most one exceptional square has width <= W0.
- The threshold r:
  - w' > 0 on [0, r];
  - w(r) < W0, with W0 - w(r) = 2398099916223/5779355902647357685000;
  - w(m) - W0 = -(10479 m^2 - 10000 m + 479)/(5000(1 + m^2));
  - the smaller root m0 satisfies r < m0 <= r + 2^-32.
- Consequences:
  - Triple cut: E'_3 contains no tilt triple of a C14 packing.
  - Rule 2: a point outside E'_3 has two coordinates > r. So if all three sub-pairs are excluded on [r,M]^2, with the triple's signs, the triple is excluded.
- Exact covers, by my own elementary-cell method on the breakpoints {MMIN, r, M}; the union of closed boxes is closed:
  - [MMIN,M]^2 = cut ∪ [r,M]×[MMIN,M] ∪ [MMIN,M]×[r,M];
  - [MMIN,M]^3 = E'_3 ∪ three wide-wide slabs, and dropping any slab loses coverage;
  - all 8 small/wide patterns are handled;
  - 3125 exact points, including coordinates equal to MMIN, r, M and r ± 2^-40.
- Caveat: Rule 2 is stated but not implemented in the module. An implementation must certify the non-dyadic box [r,M]^2 with an exact non-dyadic cover, not with o20_verify.covered. Rule 2 is valid only in C14.

ITEM 3: the (0101,0202) obstruction is SOUND and strengthened
(a) Own replay (COMPUTED_RIGOROUS), with adv_row_eval.py. It evaluates R14X+ from the written definitions and uses no kernel code:
  - W14/W+ bounds by a DAG sweep (not the kernels' Bellman-Ford iteration);
  - X4/Y4, with liveness decided using exact sqrt2;
  - Z box (B1-B3) and the ch rows;
  - pk (np, m0..m4 with p/lo/hi/lc/hc), tt, coupled tc, aa for all 91 core pairs, and ta for all 28 (T, core) pairs.
  Results:
  - All 4 points pass: 156 disjunctions and 36 ch rows. Min slack is 0.109591, and 0.015184 at (1/8,1/8).
  - Controls: the 8 coupled orbit-20 witnesses are points of the original relaxation and fail once W+ boxes or aa are added.
  - 20 perturbations of the 4 points are rejected.
  - Both kernels branch only on pk, tt, tc, aa and ta, so the object's list of 156 disjunctions is complete.
(b) The points are ACTUAL 16-square packings (COMPUTED_RIGOROUS, adv_pack16_exact.py).
  - Construction: 14 axis-parallel A squares at the core centres, plus the two T squares with rational rotations cos = (1-m^2)/(1+m^2) and sin = 2m/(1+m^2).
  - Exact checks: containment in [0,V]^2, and edge-normal separation for all 120 pairs. Min gap is 0.1096, and 0.0152 at (1/8,1/8).
  - Core centres lie in the W+ boxes, so Fix holds and the hole set {(1,1),(2,2)} is constant.
  - The T squares satisfy the typing (B2) and sub-labels (B3) of cells 0101 and 0202.
  - At (r + 2^-20, 1/128) the second T square has tilt <= 1/64, so it is near-axis there.
  - Consequence: these are configurations of the pair job itself. No sound argument that uses only these 16 squares can exclude these tilt points. That includes any strengthening of R14X+, with or without the rank cut and the reduced S1.
(c) Scope repair. The object claims the pair is closable "not even on the wide-wide box" and that "Rule 2 cannot use it". Only (1/8,1/8) with signs (+,+) lies in [r,M]^2, so the claim was supported only for (+,+). I added exact wide-wide 16-square packings:
  - (-,-) at m = (1/8, 1/8): exact transpose image;
  - (+,-) at m = (6661931/47055997, 10876115/86955139) ≈ (0.14157, 0.12508), and at m = (1/8, 7151956/57215625);
  - (-,+) at m ≈ (0.12508, 0.14157): exact rotation-by-pi image.
  All of them are R14X+ points (worst slack >= 0.0026), with min gap >= 0.002 and T tilts of 14.25 to 16.12 degrees. The (+,-) points came from a float search and were rationalised; only the exact checker certifies them. The claim is therefore TRUE for all sign pairs, and Rule 2 can never use the cross pair.
(d) Realisation as 17 squares (HEURISTIC).
  - At every certified configuration the float clearance for a 17th square is 0.11 to 0.29, which is < 1/2.
  - A penalty descent with a third T square (8 restarts × 3000 iterations, L = V) found no feasible packing. The best max overlap was 0.0108, and that run had left the class; the other runs ended at 0.038 to 0.093.
  - No candidate packing was found below U or at V.

ITEM 4: integration module — GAP with an exact repair
I read the adapters line by line and ran 48 mutations with adv_mutations.py. 43 behaved as required:
- rk leaves: rk leaves inside or straddling the wide-wide box, boxes above r by 2^-60, triples with one small coordinate, single jobs, wrong dimension and boxes below MMIN are all rejected. The closed corner and E'_3 boxes are accepted.
- rkclip: a dropped, moved, duplicated or swapped piece is rejected. A clip-mode F-domain missing any kept box is not covered.
- ad: see item 1.
- Header: a missing H16-R3, a wrong class string, r + 2^-30 or a wrong tag is rejected.
- python -O: all three loaders refuse, and bad rk leaves are still refused.
- exact_cover agrees with my own cover test on 2100 random instances (adv_cover_diff.py).
- I replayed the 8 reduced point certificates with both kernels for information: they pass.
Findings:
- G4-1 (GAP, verifier soundness). The class is only a declared string; the job structure is never checked.
  - Mutation D5: holes [[1,1],[2,2],[0,0]] (13 cores) with the class declared as C14. The rk leaf [1/128, 262563/12800000]^2 is accepted.
  - Both host kernels build 13-core structures, so ordinary records of such a job would verify, and tile_coverage would add the cut region.
  - With 13 near-axis squares there are four exceptional squares, and the pair cut is invalid.
  - Repair: in header_rank_cut require exactly two distinct holes in {0..3}^2 (equivalently, exactly 14 cores) and N in {2,3}. Apply the same "exactly 14 A cores" check to moving-hole formats.
  - The existing demo tiles and point certificates are two-hole jobs and are unaffected.
- G4-2 (hygiene). H16-R3 is matched only as a substring, so "H16-R3 is NOT assumed here" passes. The C14X candidate dependency does not have to be declared. Repair: require the exact dependency entries.
- G4-3 (hardening). A kc_strong module already in sys.modules bypasses the sha256 pin: a fake module made kernel 'kc' accept a garbage tree. Repair: load all four kernel-A files with spec_from_file_location, or check module.__file__ against the pinned paths and re-hash.
- G4-4 (provenance). Several inputs are missing from 00eafc0, so "kc accepts" and the demo builds cannot be replayed from the immutable commit:
  - kc_strong.py and c14x_verify.py are in no commit on any ref;
  - c14-orbit20-2/certs_tile is not in the commit;
  - c14-merge/certs/singles_summary.json is git-ignored.
  Repair: commit these files at their pinned hashes.

REPRODUCTION (from the worktree root, with /opt/homebrew/bin/python3; A = teams/team-a/runs/20260924-01/adversary-rks1, O = teams/team-a/runs/20260924-01/c14-rev5-lemmas/obstruction)
1. adv_s1_general.py → ADV S1 GENERAL PASS
2. adv_rule2_check.py → ADV RULE2 CHECK PASS
3. adv_row_eval.py O/exact_*.json A/pack16/*.json → ADV ROW EVAL PASS
4. adv_pack16_exact.py (same inputs) → ADV PACK16 EXACT PASS
5. adv_controls.py → ADV CONTROLS PASS
6. adv_mutations.py → "tests 48 unexpected 5", ADV MUTATIONS DONE
7. adv_cover_diff.py → ADV COVER DIFF PASS
Checks 1-4 also pass under -O. Float discovery commands are listed in REPORT.txt.

DISCLOSURES
- The producer's checkers are not used as evidence. The object's module and kernels were run only to audit item 4.
- The float scripts are HEURISTIC.
- No file outside my directory was written.

GAP
- Nothing is excluded, and no orbit is closed.
- si-20 triples containing (0101,0202) need the third exceptional square: triple jobs with E'_3, or a room argument.
- All C14 exclusions remain CONDITIONAL on C14X.
- G is unresolved: 147/32 <= s_17 <= U.

## Overall

TEAM-A-R02-C14RKS1: the mathematical statements hold. Generalised reduced S1 and Rule 2/triple cut are SOUND. The cross-pair obstruction is SOUND: its four points are exact 16-square packings, not just relaxation points. Its claimed wide-wide / Rule-2 consequence needed a repair (evidence existed only for signs (+,+)); I supplied it with exact wide-wide 16-square packings for all four sign pairs. The integration module has one verifier-soundness GAP (G4-1): the declared class is not checked against the job's hole structure, so rank-cut leaves are accepted on 13-core jobs. An exact one-line repair is given. The other three findings (G4-2 to G4-4) cover header hygiene, pin hardening and provenance. The existing certificates are unaffected. Nothing is excluded, E1 is untouched, and G is unresolved: 147/32 <= s_17 <= U.

### 1 generalised reduced S1 (8 S1 options <=> x{sx}{sy}, y{sy}{sx} on sign-determined boxes; 72 Fix pairs; per-node adapter check) — SOUND

Independent proof: kept form dominates each option by (sx-s1)dX+(sy-s2)dY/64 >= 0 on the closed quadrant; boundary dX=0/dY=0 harmless; per-node check sufficient because z-splits only shrink boxes. Exact checks: 32 dominance cases, 1600 points, 72/48 Fix pairs with gap s-d, W14/W+ inside Fix for all 120 hole pairs, 12:21 maxima match. Kernel naming verified in o20_verify and kc_strong. Mutations (dominated/impossible names, swapped subtrees, pair 12:23) rejected by both kernels; z-split sign determination works.

Repair / gap: none; uses remain CONDITIONAL on C14X

### 2 triple cut E'_3 and closure Rule 2 — SOUND

Re-derived from H16-R3 (at most one exceptional width <= W0) and exact monotone threshold (r < m0 <= r+2^-32, W0-w(r)=2398099916223/5779355902647357685000). Exact elementary-cell covers of [MMIN,M]^2 and [MMIN,M]^3 (independent of the object's exact_cover), all 8 patterns, 3125 exact points incl. boundary values.

Repair / gap: Rule 2 not implemented in the module; implementation must certify the non-dyadic [r,M]^2 by an exact non-dyadic cover. Valid only in C14.

### 3a exact R14X+ points of the cross pair (0101,0202) (4 points) — SOUND

Own evaluation from the written definitions (no kernel code): all 4 pass (156 disjunctions incl. all 91 aa and 28 ta; min slack 0.109591 / 0.015184). Controls pass. Stronger: all 4 are EXACT actual packings of 16 unit squares in [0,V]^2 (axis-parallel A squares at core centres, rational T rotations, strict separation), satisfying Fix/W+ and B1-B3 typing; so no 16-square pair argument can exclude them.

Repair / gap: At (r+2^-20, 1/128) the second T square is near-axis (tilt <= 1/64); harmless for the relaxation statement.

### 3b consequence 'not closable even on the wide-wide box; Rule 2 cannot use it' — REPAIRABLE

Object supported it only for signs (+,+) at (1/8,1/8). Repaired: exact 16-square packings with both T tilts in [r,M] for (-,-) (1/8,1/8), (+,-) (~0.14157,0.12508 and 1/8,~0.125) and (-,+) (~0.12508,0.14157), all R14X+ points; statement now proved for all four sign pairs. 17-square realisation: float attempt failed (best max overlap 0.0108 after leaving the class; clearance for a 17th square < 1/2 at all certified configurations) - HEURISTIC.

Repair / gap: Repair supplied (pack16/*.json, exact).

### 4 integration module (pinned loading, rk/rkclip, ad, covers, -O refusal) — REPAIRABLE

48 mutations, 43 as required. G4-1 GAP: declared class 'C14-exactly-three' not cross-checked with the job structure; a 3-hole (13-core) header accepts rk leaves, and both host kernels build 13-core structures (pair cut invalid with four exceptional squares). G4-2: H16-R3 substring-only; C14X dependency not required. G4-3: pre-imported sys.modules 'kc_strong' bypasses the sha256 pin (garbage tree accepted). G4-4: kc_strong.py, c14x_verify.py in no commit; c14-orbit20-2 tiles and singles_summary.json not in 00eafc0. exact_cover agrees with my own cover test on 2100 cases; -O refusal works.

Repair / gap: Require exactly two distinct holes in {0..3}^2 (14 cores) and N in {2,3} in header_rank_cut; exact dependency entries; load kernel-A files by spec_from_file_location or verify __file__ + hash; commit pinned inputs.

