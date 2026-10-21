# Brief: h16w-f1-review (queue A-20260924-011 revision 2; bounded diff review)

Our full H16W audit (runs/20260924-04/xaudit-b-h16w) and the release transfer (runs/20260924-04/h16w-release-diff,
finding f0: the decimal "tau_3 > 2.9416 deg" is unsafe) are delivered. Do NOT repeat the audit or the certificate replay.

Object: Team B's versioned correction at `c49fc63359ef6f96a8a57465da52f40120679358` (plus `fa952bce`: claim.json
remaining_gap_as_repaired), relative to the audited release `cfe8ee49b15e93d5b482805b389dea335dea3c2f`.
Team B's own non-author diff check: `teams/team-b/runs/20260924-03/h16w-f1-check/` (read it, do not trust it).

Tasks (review ONLY the actual changes):
1. `git diff cfe8ee4 c49fc63 -- teams/team-b/runs/20260923-01/h16w` and `git diff cfe8ee4 fa952bce -- .../claim.json`.
   Confirm by sha256/blob comparison that the certificate, the verifier and every non-.tex proof/checker file are
   byte-identical to cfe8ee4. List every changed line.
2. For each changed line, decide: wording only, a correct strengthening of precision, or a proof change. Audit any proof
   change mathematically. The corollary must read tau_3 > t(21/20) = 2 atan((20 - sqrt 359)/41) (exact) or > 2.9415 deg;
   verify t(21/20) in (2.94157493, 2.94157494) deg yourself with Fraction/Decimal bounds.
3. N1 (exact covered and uncovered sets) and N2 (RS+(E) at the true h_N): check that the new statements are exactly
   what the unchanged certificate proves; nothing may be claimed beyond the certified cover.
4. Grep the whole h16w release at c49fc63 (and REPORT.md, HANDOFF, claim.json) for any remaining flat inequality
   "> 2.9416"; "approximately 2.9416" is acceptable, a strict lower bound of 2.9416 is not. Report each remaining place.
5. Verdict per item and overall: does our SOUND verdict transfer to c49fc63 with the correction closed?
