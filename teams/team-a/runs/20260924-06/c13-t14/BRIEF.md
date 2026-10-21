# Brief: c13-t14 (queue A-20260923-007 rev 4: C13 / exactly-four-tilts continuation; new coverage)

Base (read-only, committed at 642e0dc): `teams/team-a/runs/20260923-03/c13-residual-2/` with Theorem T12-RC
(no admissible packing at L <= V with exactly four tilts > 1/64 rad, all four <= 12 deg; certificate [9/10,12]^4,
LEDGER PASS) and its non-author audit `teams/team-a/runs/20260923-04/xaudit-c13-residual-2/` (all SOUND; its
independent certifier `xc_cert.py` exists). Read both RESULT_RUN04.md / RESULT.md and C13_RESIDUAL2.txt s.5-7.

Goal: **T14-RC** (or the largest theta* in (12, 17.45] you can certify): no admissible packing at L <= V with
exactly four tilts > 1/64 rad and all four <= theta*. New coverage over T12-RC: {k = 4, 12 < tau_1 <= theta*}.

1. Reuse, do not redo: T12-RC already closes [9/10,12]^4. Decide first (with proof) whether the cheaper ranked
   region {tau_1 in (12, theta*], tau_2..tau_4 in [9/10, tau_1]} (or a union of such boxes) suffices, instead of the
   full symmetric box [9/10,14]^4 whose roots 0-2 are closed and root 4 is checkpointed in the base directory.
   Use whichever is cheaper; the committed T14 partial shards may be reused only through a ledger that re-verifies them.
2. Copy the certifier code you run into your directory, pinned by sha256 against the committed base
   (pf/FROZEN_SHA256_T12.txt); never edit the base directory. PIN' holds to 17.45 deg only; stay below it.
3. Deliver an exact ledger (LEDGER PASS) and a claim file TEAM-A-R05-C13-T14RC (candidate) with exact domain,
   dependencies (core lemma only, unless you add more), replay commands, node counts and hashes.
4. Resources: at most 2 concurrent compute processes (other workers share this 10-core machine); chunk and
   checkpoint long runs so an interruption loses little; no `timeout` binary. If the full target is too expensive,
   deliver the largest certified theta* and an exact cost estimate for the rest.
5. Controls: E1 (7 tilts > 1/64) is outside the class; keep the non-vacuity control (budget 3 -> 4 must fail).
Accepted interval: 461300/99853 < s_17 <= U. Report exact excluded domains and residuals, not percentages. Use the repaired rank-cut adapter only if you use a rank cut at all (C13 does not need it).
