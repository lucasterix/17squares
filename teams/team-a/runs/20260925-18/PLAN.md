# Team A run 20260925-18: plan (queue revision 44)

The accepted interval is 23099/5000 < s_17 <= U. ALIGNMENT-RIGIDITY and CLIPPED-ETA are admitted (A-028 closed).

## A-029 (priority 1): ANGLE-COST, PARALLEL-CAP and CAP-LINEAR-OBSTRUCTION, non-author audit
- **Lens 1, `cost-angle/`:** ANGLE-COST. One small process after the derivation.
- **Lens 2, `cost-pcap/`:** PARALLEL-CAP and its consumer. No computation.
- **Lens 3, `cost-linear/`:** CAP-LINEAR-OBSTRUCTION, with an exact family check. One small process after the derivation.
- **After the lenses:** resolvers for FAILED/REPAIRABLE findings and adversaries for substantive repairs (no compute). In parallel, `adversary-core/` attacks all lens conclusions (no compute).
- **ONE SHARED CAP:** 45 min, 3 CPU-min, 2 processes. A timer triggers TaskStop at 45 min. At the cap the exact gap is preserved.

## Out of scope
- The strip-cut theorem (Team B).
- Mesh, ladder, solver and old replays.
- Treating the four-square 1/8 or E1V 15 controls as scalar bounds.
