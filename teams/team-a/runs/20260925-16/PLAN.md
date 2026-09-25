# Team A run 20260925-16: plan (queue revision 42)

The accepted interval is 23099/5000 < s_17 <= U. BOUNDARY-TRANSFER and BOUNDARY-APEX are admitted (A-027 closed).

## A-028 (priority 1): ALIGNMENT-RIGIDITY, non-author analytic audit
- **Lens 1a, `rig-eq-geom/`:** item 1, geometric parts. As first reader, it derives equality from the admitted base first, then audits the new proof. No computation.
- **Lens 1b, `rig-eq-branches/`:** item 1, lem:closedbranches: only what changes with D <= 1, plus the endpoint.
- **Lens 2, `rig-compact/`:** item 2, E = 0 propagation and the compactness of eta. No computation.
- **Lens 3, `rig-cap/`:** items 3-5, the cap lemma, n >= 5 preservation, b <= 14, the exact six-square control, and no double charging.
- **Resolvers:** only for FAILED/REPAIRABLE findings. **Adversaries:** for substantive repairs. Neither runs computation.
- **ONE SHARED CAP:** 45 min, 3 CPU-min, 2 processes, including spawner replays. A timer triggers TaskStop at 45 min. At the cap the exact gap is preserved; no retry.
- **Optional:** one explicit quantitative eta estimate, only if the audit settles with time left, within the same cap, and with an adversary.

## Not scheduled
- No mesh, ladder, solver call or SI4 job.
- No repeat of the A-026/A-027 audits.
