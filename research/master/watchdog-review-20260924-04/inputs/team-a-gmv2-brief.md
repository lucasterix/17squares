# Brief: global-map-v2 (queue A-20260924-014 revision 4: add the accepted FC1-RANK condition to the existing map and checker)

Base (read-only): GM-v1 `teams/team-a/runs/20260924-08/global-map/` (GLOBAL_MAP.md, global_map.json,
global_map_build.py, ERRATA.md), its check `teams/team-a/runs/20260924-08/global-map-check/` (gm_check.py), and the
master review `research/master/watchdog-review-20260924-03/` at fc5bfa7 (REPORT.md, FC1_RANK.tex, check_rank.py,
M1X_SCOPE.md, TEAM_A_NEXT.md). Read them via git show fc5bfa7:<path>.

**Accepted (FC1-RANK).** Every packing of N >= 17 closed unit squares in [0,L]^2 satisfies
L >= 2 + 1/w_(1) + 1/w_(2) + 1/w_(3). Here w = cos t + sin t, with the widths sorted over ALL squares.

Deliver GM-v2 in your directory as a versioned addendum. Do not edit GM-v1.
1. Add FC1-RANK to the accepted layer.
   - For each class k, state exactly which profiles it removes at L <= V beyond RANK, and whether it adds anything
     beyond RANK at all.
   - Compare against the UNION of the accepted scopes (CM9, H16-R3, H16W105, F15, C14-SI20-FULL, EXT461 as an
     L-range) and, separately, against the candidates (RDZB's 60 profiles, T12-RC).
   - Where subsumption is unknown, say so.
2. Checker v2 (a new file; gm_check.py stays frozen). Interval consumers must sort the certified UPPER width bounds
   of ALL squares, and reject only on strict excess: L < 2 + sum of 1/(upper w) over the three largest. Never assume
   that three selected exceptional labels are the three largest widths without proof. Include exact controls:
   E1 at U (must pass), E1V at V, and the profile controls in the master package.
3. Evaluate FC1-RANK exactly on the named hard profiles U1 = (45 ; 9^16), TP0 and TP1 from area-scope
   (`teams/team-a/runs/20260924-06/area-scope`). Report whether it rejects any of them at some L in
   (461300/99853, V], with the exact threshold L. The master expects it NOT to solve them; confirm or refute that exactly.
4. Keep it compact: an MD addendum of under 80 lines. No percentages. Bounds: 461300/99853 < s_17 <= U.
Relevance section at the end: validity stage, gain versus accepted scopes, remaining gap, proposed decision.
