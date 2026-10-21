# Brief: c14-residual-ledger (A-20260923-007 revision 5: per-orbit residual evidence ledger)

Master (status-review-20260924-r10): publish a per-orbit evidence ledger, not one ambiguous count. Keep the
preliminary coupled {4,138} criterion and the fifteen-orbit two-kernel criterion as separate evidence levels. Do not
silently change criteria. Do not repeat leaf scans.

Inputs: the round-2 merge `teams/team-a/runs/20260923-03/c14r2-merge/` (cff8876f, release team-a-c14r2-20260924),
the non-author coverage audit `teams/team-a/runs/20260924-06/c14r2-coverage-audit/` (read its report first),
the round-1 merge (`teams/team-a/runs/20260923-01/c14-merge/`, release team-a-certs-20260923), the SI20 release and
dependency map (`teams/team-a/runs/20260924-04/si20-release/`, `teams/team-a/runs/20260924-05/si20-depmap/`), the
C14 dependency audit (`teams/team-a/runs/20260923-04/c14-dep-audit/`) and coverage-map-v3.

Deliver `LEDGER.md` plus `ledger.json`:
1. One row per orbit (21 constant, 190 moving). JSON has every orbit. The MD shows every orbit that is open at some
   evidence level, plus totals per level. Each row carries:
   - status at each evidence level:
     L1 = decoupled certificates, both kernels complete;
     L2 = coupled certificates allowed (kernel A coupled extension, non-author, plus kernel B);
     L3 = the preliminary two-kernel criterion as reported earlier (if it differs, say why);
     SI20 = the separate strengthened-relaxation closure (si 20 only; W+/S1/S2);
   - the producer shard(s) and job ids that close or leave it open;
   - the independent kernel verdict;
   - the analytic dependencies (C14-TOK (c,e,g) / C14X sections, coupled rows, S1/S2/W+, rank cut none);
   - the exact residual domain: the open multisets and their sign vectors.
2. The dependency status of each level: accepted scoped C14-FOUND versus candidate C14-TOK/C14X and the coupled rows.
   No theorem promotion.
3. The exact remaining C14 complement as a list, and the next concrete obstacles per open orbit, taken from the
   shard reports: witnesses, loose enclosures, the flt_lp crash.
Current bounds: 461300/99853 < s_17 <= U. Keep it compact.
