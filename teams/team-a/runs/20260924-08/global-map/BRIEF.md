# Brief: global-map (queue A-20260924-014 revision 1, part 1; compact bookkeeping, no new enumeration)

Master: `research/master/proof-strategy-20260924/REPORT.md` at 572c7d7 ("An exhaustive coarse coverage map").
Let tau_i be the unsigned tilt in [0, pi/4] and epsilon = 1/64 rad, with k = #{i : tau_i > epsilon}. Equality
belongs to the near-axis group. At L <= V the classes k = 0..17 are disjoint and exhaustive. C14 is k = 3, C13 is
k = 4, and E1 has k = 7.

Deliver `GLOBAL_MAP.md` plus `global_map.json`, as a versioned addendum to the existing ledger
`teams/team-a/runs/20260924-06/c14-residual-ledger/`. Do not edit the frozen ledger.
1. One row per k = 0..17. In each row give:
   - the ACCEPTED exclusions that apply, from `git show d17ef22:control/claims.json`: CM9, H16-R3, F15, H16W105,
     C14-FOUND, C14-O20-POINT, C14-SI20-FULL, EXT461 (a bound on L, not a class exclusion), WP147 and RC1 where relevant;
   - the PROPOSED or candidate exclusions, kept separate: RDZB (the 60 profiles), the round-2 merge (producer counts,
     pending master admission), T12-RC (k = 4, all four tilts <= 12 deg), MOM, ER6 and Team B candidates if relevant;
   - what remains, in exact set notation, with no percentage.

   Be exact about how the rank-angle conditions cut across classes. Examples: H16W105 gives tau_3 > t(21/20) > 1/64,
   which kills k <= 2. CM9 gives tau_1 > 9 deg. H16-R3 gives tau_2 > t(5479/5000).
2. Explain precisely why the C14 counts (19/21, 188/190, SI20) do not touch the k = 7 class of E1. E1 at U is a
   boundary control; a universal exclusion at L <= V cannot cover it, because U < V.
3. Inside k = 3, list the remaining C14 complement: constant si 12, and moving si 4 and si 138 at L2, as producer
   counts. Include the third-angle comparison result from `teams/team-a/runs/20260924-07/c14-cut3/` if it has
   arrived; otherwise mark it pending.
4. Keep it compact: MD under about 150 lines. Master-accepted and proposed items are never mixed or added up.
Bounds: 461300/99853 < s_17 <= U.
