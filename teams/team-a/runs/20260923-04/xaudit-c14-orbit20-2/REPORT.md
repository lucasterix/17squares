# xaudit-c14-orbit20-2 -- non-author adversary of worker c14-orbit20-2 (Team A run 20260923-04)

Status: IN PROGRESS (created early; updated after each result).

Assignment: audit TEAM-A-R04-C14O20-SINGLES, -TILE2, -SI20, -PT0101x0202, S2-NEEDED, Lemma S2 re-derivation,
E1/negative controls of teams/team-a/runs/20260923-04/c14-orbit20-2/.

## Interim results (2026-09-24, in progress)

- Own kernel xk_core.py + xk_verify.py (Fractions only, imports nothing from the producer) written from the
  definitions.  First version used a looser GE->LE conversion (interval coefficient times each variable separately)
  and REJECTED S_0102_p records 14+ (tc normal rows); the producer's rows keep the product n.(C - z) together.
  Re-derived: the same true coefficient multiplies the whole difference, so the tight form is valid; kernel
  rewritten with exact affine "terms".  After that: all 4 computed single jobs, the point certificate and
  H1H1_pm reproduce exactly (same leaf counts and min normalised margins).
- Full replay of all 4854 records running (run_replay.sh).
- xk_points.py: both exact points are exact points of their claimed relaxations.  PT0101x0202 also satisfies S1 on
  ALL 91 core pairs and S2 on all 28 T-core pairs.  S2-NEEDED's point violates S1 on 6 UNLISTED pairs (00:01 by
  -0.0106 etc.): it is a point of wl + aa(11) only.
- xk_e1.py: E1 and Team B's E1 at V have 7 tilts > 1/64 (outside C14); aa/ta/tt/tc rows hold on E1 at V.
- xk_symm.py: all 25 derived jobs have exactly the predicted image cells, signs and boxes.

(Final report: REPORT.txt -- the harness refused a REPORT.md rewrite.)
