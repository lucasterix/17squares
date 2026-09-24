<!-- Materialized by the Team A spawner from the worker's structured final output (wf_52560607-fbe). -->

# Result: fence-apply

Status: **partial**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** reported with exact checks; no separate non-author check, as fits the bounded 60-minute wave.
- **Result:** exact fence rows on si12 (0102,0102;-,-) I_7 x I_8 (F-V2, F-H3), but **no gain over the actual model**.
  - PAIR-DISK: on both fence regions the T0-T1 centre distance is below 1, so the existing T0-T1 row already rejects those poses at every angle.
  - NX-F: the fence's single-body content lies inside the XR anchor windows.
- **Missing interface:**
  - (M1) token-offset variables. A column-1 or row-2 token enters a reachable strip only when its offset exceeds 29229/40000; the model eliminated all token positions.
  - (M2) a centre premise for T2, which the model dropped.
  Neither is available in existing immutable data. Adding either is a model change that needs its own gate.
- **Gain against the ACCEPTED scopes:** none.
- **Proposed decision:** stop. I_7 x I_8 stays unresolved and DEFER stays. The C13 residual beyond T(27/2)-RC was not assessed within the budget.
- **Budget:** the wave used about 15.5 minutes wall time and less than 1 CPU-minute, inside the 60 min / 10 CPU-min limit.

## Report

fence-apply (A-019 part 2), Team A run 20260925-03, queue revision 29 at 7228c84. The harness refused REPORT.md, so the report is REPORT.txt.

The result is delivery type (a): one named input with exact fence inequalities, compared against the actual model. It gives NO GAIN. The report also names the precise interface a gain would need.

Named input: si12 = C14^c(H), H = {(0,1),(1,2)}, pair type (0102,0102;-,-), tilt box I_7 x I_8. T0 has its centre in Z(I_7) and T1 in Z(I_8).

Owners and full lines:
- The full bands are v2, v3, h0 and h3; each has four Fix tokens and no hole.
- For every t in C_k = (ks+d, (k+1)s), the line meets exactly the four column-k open cores (XR proof step 2), so no genericity is needed.
- Since d = 3693/5000 < 2sqrt2-2, each strip holds at most one non-owner centre.
- Only two strips reach Z:
  - F-V2: the left strip of a line in C_2;
  - F-H3: the lower strip of a line in C_3.

Exact fence rows (CONDITIONAL on FULL-COLUMN-FENCE):
- F-V2: NOT (x0 > 22071/10000 and x1 > 22071/10000).
- F-H3: NOT (y0 > 63827/20000 and y1 > 63827/20000).

Comparison with the actual model (Z typing + XR rows + exact T0-T1 row; T2 and token-token rows dropped):
- PAIR-DISK (COMPUTED_RIGOROUS): on the F-V2 region the squared distance between the T0 and T1 centres is at most about 0.96553, and on the F-H3 region at most about 0.95835. Both are exact rationals below 1. The incircles therefore overlap, and the existing T0-T1 row already rejects these poses at every angle.
- NX-F (PROVED): the fence's single-body content, projected onto T's pose, is "the chord lies in an anchor window". Every XR window of a full band lies inside its anchor window, so the fence adds no single-body row.
- The feasible set is unchanged.

Precise missing interface:
- (M1) Token-offset variables. A column-1 token (x-offset delta) or a row-2 token (y-offset eps) enters a reachable strip exactly when its offset exceeds 29229/40000; the window up to 3693/5000 is nonempty. The model eliminated all token positions.
- (M2) A centre premise for T2, which the model dropped.
Neither is in the existing immutable data.

Budget: about 25 minutes of wall time, under 1 CPU-second, one process. No search, no LP, no web access, no MCP tools.

## Exact statements

- **FA-FULL** [COMPUTED_RIGOROUS] (si12 (0102,0102;-,-), I_7 x I_8, centres in Z(I_7) x Z(I_8); closed squares with disjoint interiors; open strips): On si12 C14^c(H), H={(0,1),(1,2)}, at L<=V: the bands v2, v3, h0 and h3 carry four Fix tokens each. For every t in C_k=(ks+d,(k+1)s), the line x=t (resp. y=t) meets exactly those four open cores. Only two fence strips reach Z(I_7) and Z(I_8): the left strip of a line in C_2=(27071/10000,11811/4000), and the lower strip of a line in C_3=(73827/20000,3937/1000).
  Replay: cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260925-03/fence-apply/fence_apply_check.py
- **FA-ROWS** [CONDITIONAL] (same as FA-FULL; L<=V): Every packing in the class satisfies NOT(x0>22071/10000 and x1>22071/10000) (row F-V2) and NOT(y0>63827/20000 and y1>63827/20000) (row F-H3). Reason: at most one non-owner centre lies in each strip, since d=3693/5000<2sqrt2-2.
  Replay: cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260925-03/fence-apply/fence_apply_check.py
- **FA-PAIR-DISK** [COMPUTED_RIGOROUS] (Z(I_7) x Z(I_8), all orientations): On the F-V2 region the squared distance between the T0 and T1 centres is at most an exact rational of about 0.96553, which is below 1. On the F-H3 region the bound is about 0.95835. The radius-1/2 incircles therefore overlap, so the model's exact T0-T1 interior-disjointness row already rejects every pose that F-V2 or F-H3 rejects, at every angle.
  Replay: cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260925-03/fence-apply/fence_apply_check.py
- **FA-NX-F** [PROVED] (si12 consumer, full bands v2, v3, h0 and h3): Take a non-owner square T and a full band. The fence's single-body content, projected onto T's pose, is exactly this: T's open chord on each line t in C_k lies in an anchor window, one of [0,d], [(i+1)s,(i+1)s+d] or [4s,V]. The forward direction holds because the core chords have length s and contain the anchors. The converse holds by choosing offsets 0 below and d above. All 20 XR windows of the full bands lie inside the anchor windows, so XR-feasible implies fence-single-feasible.
  Replay: cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260925-03/fence-apply/fence_apply_check.py
- **FA-M1** [COMPUTED_RIGOROUS] (Fix token ranges, offsets in [0,d]): A column-1 token (1,l), l in {0,1,3}, with x-offset delta_{1,l}, and a row-2 token (k,2), k in {0,2,3}, with y-offset eps_{k,2}, enters the F-V2 or F-H3 strip exactly when its offset exceeds 29229/40000. The window (29229/40000, 3693/5000] is nonempty. The resulting T-token fence rows need token-offset variables, which the actual model has eliminated.
  Replay: cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260925-03/fence-apply/fence_apply_check.py

## Remaining gap

si12 I_7 x I_8 remains unresolved. The fence carries new information there only through (M1) token-offset variables, which the model eliminated, or (M2) a centre premise for T2, which the model dropped. Neither is in the existing immutable data, and adding either is a model change that needs a separate gate. FULL-COLUMN-FENCE master admission, with O1-O3, is pending. The C13 residual beyond T(27/2)-RC (k=4) was not assessed.
