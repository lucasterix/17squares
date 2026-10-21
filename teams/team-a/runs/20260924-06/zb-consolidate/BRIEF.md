# Brief: zb-consolidate (queue A-20260924-012 revision 1, part 1; bounded consolidation, no new bin scan)

Objects (read-only): the ZB release at `1822393e`: `teams/team-a/runs/20260923-03/rd-zone-2/` (claim_zb.json,
RD_ZONE2.md s.12, spec_ZB.json, weights, certs, RESULT_RUN04.md) and the non-author audit
`teams/team-a/runs/20260923-04/xaudit-rd-zone-2/` (RESULT.md, AUDIT_ZB.md). Master review:
`git show 8425ba2:research/master/status-review-20260924-r10/REPORT.md` and its inputs zb-claim.json / zb-audit.md / zb-spec.json.

Deliver in your directory (never edit the frozen producer or audit files):
1. `claim_zb_v2.json`: new versioned metadata that supersedes the stale fields of claim_zb.json. It holds
   - the producer commit 1822393e and the audit commit/directory;
   - the audit verdicts (all SOUND);
   - the sha256 of every load-bearing file: spec, weights, certificate bins, rdz_cert.py and the kernels, each
     recomputed and checked against the audit's pins;
   - the exact 60-profile scope, as a reference to spec_ZB.json with its hash and profile count, and the 38 profiles
     that are new relative to run 03 (list them; do NOT call them additions to an accepted cover);
   - status "candidate-master-integration-pending".
2. `ZB_DEPENDENCIES.md`: a compact dependency list for master.
   - Theorem ZB's chain (P0, CH, Z/Z', C, WB-A, Theorem WB, orthant lemma).
   - The phase-count and RD_AREA foundations, with their exact source files, commits, audits and current status.
     State which ones are not master-accepted.
   - rdz_cert.py / Lemma IR / D4 reduction, and what the audit independently re-proved versus replayed.
   - The certified band integrals and bins, with each weight's leaf counts.
   - The E1 control.
   - Current bounds: 461300/99853 < s_17 <= U.
3. A short note of every stale statement in the frozen files (for example "audit pending", or the old 147/32
   interval), with its corrected reading. Do not edit the frozen files themselves.
Keep it compact.
