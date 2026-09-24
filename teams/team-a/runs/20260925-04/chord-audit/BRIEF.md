# Brief: chord-audit (queue A-20260925-019 revision 2: non-author audit of UNIT_CHORD_FENCE, then a bounded comparison)

You are NOT an author. Object: `research/master/interface-integration-20260925/` at main 61ef939. Files:
UNIT_CHORD_FENCE.tex, chord_check.py, CHORD_CHECKS.json, FULL_COLUMN_FENCE_V2.tex, REPORT.md and TEAM_A_NEXT.md.
Read chord_check.py but do not import it, and use your own exact code. The revision-1 fence audit
(teams/team-a/runs/20260925-03/fence-audit) is finished: do NOT redo it.

**HARD CAP:** 30 minutes of wall time and 5 CPU minutes in total. Stop when the cap is reached or when a
theorem-strength consumer gap appears. Run at most 1 process at a time.

## Analytic audit
1. **Unit-length chords through the near-axis cores.** Check the signs and the contacts, and the minimum general chord
   min(1, sqrt(2) - 2u).
2. **Bands and the shared line.** Check the central empty band of radius d/2, and the joint one-centre width-one band.
   Check that the SAME full line satisfies both.
3. **Owner removal and the box test.** Check the removal of all thirteen owner positions, the rational open-interval
   box test, generic phases, and the six patterns for the wide-band rule alone.
4. **Controls.** Check the exact four-square probe-only control and the projected-x control. Keep them distinct from
   full residual-model feasibility and from packing feasibility.
5. **Inactivity proof for the wide-band-only rule** on all 13.5-degree roots. It does NOT concern the central-band
   rule. Never claim all FOLD/HM models are capped just because probe-only occupancy misses a control.

Give a verdict per item (SOUND / REPAIRABLE / FAILED / UNVERIFIED) with its derivation.

## Then, only if it fits in the cap
Assess the combined test against EXISTING immutable C13 root and box data and the actual FOLD/HM rows:
- the T(27/2)-RC data: `teams/team-a/runs/20260924-06/c13-t14`;
- the certifier: `teams/team-a/runs/20260923-03/c13-residual-2`, p3fold.

Return exactly one of:
- an exact additional rejection;
- a concrete redundancy proof;
- the specific undecided comparison.

A projected x-box passing an artificially weaker test is NOT a gain.

Do NOT start a full tree, a 14-degree search, an LP, XR1B-78, TLS, a strip campaign, or a high-dimensional owner
reconstruction. The master's C13-T135 replay is running: do not duplicate or modify it.

Include a relevance section. Bounds: 461300/99853 < s_17 <= U.
