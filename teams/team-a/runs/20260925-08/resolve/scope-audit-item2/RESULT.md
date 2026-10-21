# Resolver scope-audit-item2: materialized result (spawner)

Resolution: **repair**. Severity for admission: **cosmetic**.

This is the spawner's verbatim materialization of the resolver's structured output (workflow wf_9afc7ac7-b14).

```
RESOLVER REPORT: scope-audit item 2, EXT-462-FIXED-CHARGE-CEILING (Team A run 20260925-08)

Role: objection resolver. I am neither the scope-audit worker nor the master author.
Pins: I read the inputs from a0672b0:research/master/global-geometry-20260925/. Queue revision 35 at 0e57358 leaves A-023 and A-024 unchanged.

Registry status (control/claims.json at a0672b0; identical at 0e57358):
- EXT-462-FIXED-CHARGE-CEILING: master-proof-audit-pending, no dependencies. This is the object.
- EXT46198: master-proof-audit-pending. Context only, not a premise.
- EXT461: accepted-master-audited, giving 461300/99853 < s_17 <= U.

RESOLUTION: repair. The repair is wording and data labelling only. SEVERITY FOR ADMISSION: cosmetic.
- The load-bearing mathematics and the frozen evidence are valid as written.
- The registry statement and domain are already correctly scoped.
- I supply two documentation repairs, in REPAIR_SCRATCH.txt.
- One correction to the auditor's R2b: the "minimum_units" field is provably FALSE at L2 (certified below). The "bound" field is only UNCERTIFIED, not false, because s_17 > 231/50 is still open.

1. CLAIM UNDER TEST
Fixed data, all from candidate_462_base.json:
- 8988 sites: the D4 images of 1134 integer point orbits, with denominator 10^8, in the container [0,N]^2, where N = L2*10^8 = 461320860.
- 2008 triples.
- Nonnegative integer weights, with total M = 16998427356.
- L2 = 23066043/5000000 = A*231/50, where A = 99853/100000.

Charge rule: C(K) is the weight of the sites in K plus the weight of every triple that has at least 2 sites in K.
Conventions: parents are closed squares of side A. Packings have disjoint interiors; contact is allowed.

Statement: suppose a uniform single-parent certificate gives every legal parent pose at L2 a core, or a union of cores, CONTAINED in that parent with charge >= Gamma. Then Gamma <= C(P) = 589901223 < M/17. So 17*Gamma > M, which needs Gamma >= 999907492, is impossible for any orientation or centre subdivision.

Not claimed: other weights, relocated sites, other triple rules, cores that leave their parent, collective arguments, or any packing.

2. PROOF (re-derived)
(a) P is the axis-parallel square of side A with centre (4113894/10^6, 499266/10^6). Its slacks to the left, right, bottom and top walls are 3614629/10^6, 31/625000, 1/10^6 and 4518347/1250000. All are > 0, so P is a legal pose at orientation 0.
(b) Orientation 0 is fixed mod pi/2 by every element of D4.
- The D4 images of P are legal axis-parallel parents.
- The weighted system is exactly D4-closed (checked), so every image has charge C(P).
- Therefore any complete catalogue must certify P or one of its images, whatever fundamental domain it uses.
- For a row covering orientation 0, the centre box is H = L2/2 - A/2, which contains P's centre.
(c) Monotonicity. If K is a subset of P, then:
- sites(K) is a subset of sites(P);
- a triple with 2 or more sites in K also has 2 or more sites in P;
- all weights are >= 0 (asserted for each weight).
Hence C(K) <= C(P). This also holds for a union of contained cores. It also holds for the sum over pairwise-disjoint K_1..K_m inside P, because each site counts at most once and two 2-subsets of a 3-set intersect.
(d) No site lies on the boundary of P: the open and closed charges are equal. So the core boundary convention does not matter.
(e) Hence Gamma <= 589901223, and M - 17*589901223 = 6970106565 > 0. QED.

3. DIRECT VERIFICATION
Setup:
- Fresh exact code (integers and Fraction).
- I imported nothing from the author or the auditor.
- I re-derived the site-index convention by reading the atoms loop of scan_bounded_L.js (disclosed).
- The script is resolve_item2_check.py. It wrote resolve_item2_checks.json, returned PASS, and took 0.32 CPU-s in one process.

Results:
- Hash: sha256 056a8ba8...abed8 matches the PROVENANCE pin.
- Counts: 8988 sites and 2008 triples; the recomputed M equals budget_units.
- Closed P: 156 sites; charge 582819120 + 7082103 = 589901223. The open square gives the same value.
- Frozen evidence: NEW_GEOMETRY_CHECKS.json agrees in every field.
- Symmetry: D4 closure holds exactly.
- Monotonicity spot check: 200 random exact sub-boxes of P, all with charge <= C(P). This only illustrates the proof.
- R2b certificate: the file's own row 0 (a = 0) core, placed at P's centre, lies strictly inside P (exact corner test). Its charge is 396826169 < minimum_units = 999907492, so that field is false at L2. The scanner would REFUSE this file, not pass it.
- R2a check (informational): P extended to the right and bottom walls still has charge 589901223.
- Pattern: the map x -> 10x - 99853 sends the 462-base orbits exactly onto those of candidate_46198.json (sha 55bd4599...0056). The threshold orbits, entries, budget and minimum_units are identical, and N' = 10N - 2*99853.
- Frozen global gate range-0-3926: the recorded command uses --A 99853/100000, and parent_side and sha match. Its row-0 minimum is 1002070341. This equals the exact charge of the row-0 core at the legal corner (L'-A/2, A/2), which also equals the corner parent's charge. So there is no conflict with EXT46198. This is a necessary-condition check only, not an A-023 audit.

Replay (from the worktree root):
/opt/homebrew/bin/python3 teams/team-a/runs/20260925-08/resolve/scope-audit-item2/resolve_item2_check.py
Expected: PASS 589901223 6970106565 396826169 589901223 1002070341 1002070341 1002070341 <cpu>

4. RULINGS
R2a: justified as a scope clarification.
- Read alone, the last sentence of TeX section 5 would also cover non-contained disjoint schemes. Those are neither proved nor refuted.
- The registry already says "contained".
- R2a' (in REPAIR_SCRATCH.txt) adds "contained in that parent". It is sufficient by section 2.
- Severity: cosmetic.

R2b: justified, with a correction.
- minimum_units is false (certified counterexample above). bound is uncertified, not false.
- No load-bearing reader uses these fields.
- R2b' is a note in PROVENANCE.json and REPLAY.md: the file is a site, triple and weight source only, never a certificate.
- Severity: cosmetic.

No objection affects the hash-pinned data, NEW_GEOMETRY_CHECKS.json or the proof.

5. E1 NEGATIVE CONTROL
No exclusion is claimed at any L. E1 is untouched. P is not a packing.

6. REMAINING GAP
Non-contained disjoint schemes, reweighting, site relocation and collective arguments remain open. I did not compile the TeX; I only read it structurally.

RELEVANCE
- Validity stage: non-author audited candidate. It is valid in registry scope; master admission is pending.
- Exact gain against ACCEPTED scopes: zero. 461300/99853 < s_17 <= U is unchanged (EXT461, accepted-master-audited).
- Category if admitted: method_obstruction for one frozen functional at 4.62. It is not a limit on all weight methods.
- Remaining gap: EXT46198 is pending A-023. Above 4.62, only reweighting, relocation, non-contained or collective routes remain.
- Proposed decision:
  - Admit EXT-462-FIXED-CHARGE-CEILING as stated in the registry.
  - Apply R2a' and R2b' as documentation edits; they are not mathematical preconditions.
  - Change no global field.
  - Make no refinement-only attempts at 4.62 with this functional.
```
