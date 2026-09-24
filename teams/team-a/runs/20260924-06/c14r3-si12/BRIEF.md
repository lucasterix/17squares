# Brief: c14r3-si12 (A-20260923-007 rev 5: constant si 12, the last open constant orbit apart from si 20)

Ledger: `teams/team-a/runs/20260924-06/c14-residual-ledger/LEDGER.txt`. si 12 has holes {(0,1),(1,2)}. At L2,
28 multisets / 137 sign classes are open; there are 6 more at L1. The obstacles:
- EXACT relaxation witnesses for the coupled pair 0102-0102 mm and for the decoupled 0102-0102 mm / 0001-0002-0102 pmp.
  Those jobs can never close in the R14^X14 relaxation.
- Loose tilt-box enclosures.
- The flt_lp crash (cpairs_12_0101-0102_pm).
- 22 sign vectors in 12 multisets that need coupled triples (3200 boxes).

si 20 had the same kind of obstruction (pair witnesses). It was closed by a DIFFERENT route
(`teams/team-a/runs/20260923-04/c14-orbit20-2/`, release team-a-si20-20260924):
- the strengthened relaxation with S1 rows, W+ and Lemma S2 (candidate);
- 14 closed single types and 6 closed same-cell pair types;
- a pigeonhole over all 1140 type multisets.

Task: decide and execute the cheaper sound route for si 12.
- **Route (A):** the SI20 route transferred to si 12. Derive si 12's cells and types. Check that S1/S2/W+ apply
  verbatim (quantifiers, cell geometry) or re-derive them. Certify single and same-cell-pair types with the
  orbit20-2 tooling, copied and pinned. Then run the pigeonhole closure over all type multisets.
- **Route (B):** coupled triples for the 22 witnessed sign vectors, plus deepening of the loose jobs.

Rules:
1. Never resume c14r2-shards/const12 in place (hard links into the released merge). Copy into your directory.
2. Any rank cut must use only the repaired adapter
   `teams/team-a/runs/20260924-01/resolve/adversary-rks1-f1/c14_rankcut_s1red_repaired.py` (sha256 d02989df...),
   with the executed bytes recorded.
3. Certificates must be exact (Fraction). Use independent-kernel replay where one exists: the si20-kernel-check
   non-author kernel for the strengthened rows; kernel A plus kc for R14^X14.
4. Deliver the certificates, the closure computation, `claim_c14r3_si12.json` (candidate; with S2 and the SI20-style
   premises if Route A is used), and the exact open list if si 12 is not fully closed.
5. The master's S2 wording rule applies: rejecting a witness point by extra rows is not infeasibility of the
   relaxation. Use point-specific wording.
6. Use at most 3 concurrent processes, with checkpoints.
7. Controls: E1 lies outside C14; the 16-square cross-pair packings are points of the pair relaxation and must not
   be "excluded" by conditions on the sixteen alone.

Bounds: 461300/99853 < s_17 <= U.
