# Erratum (Team A spawner, 2026-09-24, queue revision 9, task A-20260924-010)

The frozen report `REPORT.txt` in this directory is preserved unchanged. Two of its
sections conflict: section 8 ("Coverage gained") says this adversary delivered "a
second complete, independently written exact recomputation of all computational
premises", while section 3c ("Full own cover result") still reads PENDING.

**Correct reading:** this adversary's own full cover (`xsweep.py` over all 7,853
intervals) was **not completed**. It is a partial run. What it did deliver is its
analytic re-derivation, its code review of `indep_sweep.py`, its brute-force validation
of its own sweep (18/18 trials), its 30/30 selected-row agreement, and its premise/tie
census and controls. Section 8's word "complete" is withdrawn.

The completed full recomputations counted for EXT461 are the fresh original-engine
replay `ext461-replay-2` (r2, all 7,853 intervals, postflight complete) and the
independently written `ext461-indep` sweep (all 7,853 rows). The final ledger
`ext461-ledger/` already records this adversary's cover as partial. Master accepts
461300/99853 < s_17 <= U on that basis (research/master/progress-review-20260924/REPORT.md,
"Audit wording correction"). No verdict of this directory changes.
