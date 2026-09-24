# Brief: fence-audit (queue A-20260925-019 revision 1: non-author analytic audit of FULL_COLUMN_FENCE)

You are NOT an author. Object: `research/master/full-column-fence-20260925/` at main 7228c84. Files: FULL_COLUMN_FENCE.tex,
REPORT.md, TEAM_A_NEXT.md, check.py and CHECKS.json. Read check.py but do not import it, and use your own exact code.
Do not use the theorem's conclusion as a premise.

**HARD LIMITS** for the whole A-019 wave (this audit plus the applicability step after it): 60 minutes of wall time and
10 CPU minutes. Your share is about 35 minutes of wall time and 6 CPU minutes. No LP, tiling or search.

Load-bearing points:
1. The two-incircle uniqueness argument for one gap of height <= 1.
2. Adding both external gaps to the strip count.
3. The A - q(q-1) full columns from the generic core probes. Also check the claim of proved availability for A >= 13.
   Note that A = 10 does NOT force the column, so do not extrapolate to k = 7.
4. Positive surviving widths after truncation at the actual line.

Also check:
- closed contacts;
- strict strip boundaries;
- the excluded owners;
- that the remaining squares carry NO tilt restriction.

Recheck the actual five-square controls exactly. The eleven-square example is conditional at V = 3.9; it is not an
optimality claim, so check that the text does not say otherwise.

Overlap: compare with the admitted NOTCH (including S1/S2) and the C13 foundations (C13-PIN17), and state any overlap
explicitly.

Give a verdict per item, SOUND / REPAIRABLE / FAILED / UNVERIFIED, with a derivation, objections and repairs, using
exact arithmetic where needed. A correct proof is a reusable structural ingredient, not an excluded 17-square class.
Bounds: 461300/99853 < s_17 <= U.
