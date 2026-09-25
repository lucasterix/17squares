# cost-linear: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_7c3b042b-06c).

## Summary

cost-linear (Team A, run 20260925-18, non-author) audited CAP-LINEAR-OBSTRUCTION, lens 3 of A-20260925-029 rev 1. Registry status at 8e161af: master-proof-audit-pending. Start 2026-09-25 05:33:18 UTC, end 05:36:44 UTC. I ran one exact process (Fraction only), taking 0.02 CPU-s. I did not open REPLAY.json or the master's replay.py. The analytic derivation was written before the control ran.

All six items are PROVED, so the overall verdict is SOUND. I raise no objection.

Two small presentation suggestions:
- State a separating normal for the p-r pair. The rational normal (1,-1) gives a strict gap of x+v-c > 7/10.
- Name the spread measure when the constant is quoted. The 1/32 uses the maximum pairwise orientation distance. Measured against the apex's own orientation distance, the same family gives 1/16.

Extra result (my own addition): adding an axis-parallel square at q=(-1,-1) makes opr a deficient boundary cap with an interior apex. So the shortfall also arises in the setting of the Consumer proposition.

Full report text:

cost-linear: non-author audit of CAP-LINEAR-OBSTRUCTION (A-20260925-029 rev 1, lens 3). The harness refused the REPORT.md write, so the report is in REPORT.txt.

SETTING
- Squares are closed unit squares. "Pack" means interiors are pairwise disjoint; boundary contact is allowed.
- d_o is the orientation distance modulo pi/2, with values in [0, pi/4].
- epsilon is the maximum pairwise d_o in the triple.
- Deficient boundary cap follows the RESIDUAL-Z-CUT wording (accepted-master-audited): one boundary side longer than sqrt2, the other two sides in [1, sqrt2], and area less than 1/2.
- Family: 0 < t <= 1/10, c = (1-t^2)/(1+t^2), s = 2t/(1+t^2), x = (2-t)/(2(1-t^2)), v = 3/4, delta = 2 arctan t.
- S_o = [-1/2,1/2]^2.
- S_p has centre p = (x,-v) and axes (c,-s), (s,c).
- S_r has centre r = (-v,x) and axes (c,s), (-s,c).
- The reflection sigma(X,Y) = (Y,X) maps S_p to S_r and fixes S_o.

ITEM 1 (PROVED)
- (1-t^2)^2 + (2t)^2 = (1+t^2)^2, so c^2 + s^2 = 1. Rational t gives rational c and s.
- By the half-angle formulas, cos delta = c and sin delta = s.
- On (0, 1/10], c > s > 0.

ITEM 2 (PROVED analytically for all t in (0, 1/10])
- Pair (o,p), normal (c,-s): xc + vs = (1+t)/(1+t^2) = (1+c+s)/2. This is exact contact, and x_t is exactly the contact value.
- Pair (o,r), normal (-s,c): the same identity holds, or apply sigma. Exact contact.
- Pair (p,r), my own derivation: with normal (1,-1), min over S_p of (X-Y) is x+v-c, which is greater than 7/10. By sigma, max over S_r of (X-Y) is -(x+v-c). So the line X=Y separates them strictly.
- The object's circumdisk argument for (p,r) is also valid: |p-r| = sqrt2(x+v) >= 1.7 sqrt2.
- Bound x_t < 1 holds because t < 1/2.
- Bound x_t >= 19/20 is equivalent to 19t^2 - 10t + 1 >= 0. The smaller root is (5 - sqrt6)/19 > 0.134, so the bound holds on the whole interval.

ITEM 3 (PROVED)
- |p-o|^2 = |r-o|^2 = x^2 + 9/16, which lies in [1.465, 1.5625).
- |p-r|^2 = 2(x+v)^2 > 2.
- Delta = (x^2 - v^2)/2, which lies in (0, 7/32).
- p.r = -2xv < 0, so the angle at o is obtuse.
- Sense of the cap: it meets every local hypothesis of thm:parallelcap except parallel sides. It is literally a deficient boundary cap of the three-centre hull conv{o,p,r}.
- My strengthening with q = (-1,-1):
  - S_q packs with all three squares.
  - o lies strictly inside triangle pqr.
  - The only full triangulation is the fan {opr, opq, oqr}.
  - opr is a deficient cap with interior apex o.
  - opq and oqr have area (x + 3/4)/2 >= 17/20, so they are not deficient.

ITEM 4 (PROVED)
- The orientations are 0, -delta and +delta.
- 2 delta = 4 arctan t <= 4t <= 2/5 < pi/4, so there is no quotient wrap and epsilon = 4 arctan t.
- 4t - 4t^3/3 <= epsilon <= 4t.

ITEM 5 (PROVED)
- A_o is the corner triangle with legs 1-(x-v), so A_o = (1-x+v)^2/2.
- The shortfall is 1/2 - Delta - A_o = (1-x)(x-v) = t(1-2t)(1-2t+3t^2)/(8(1-t^2)^2).
- It is positive: 1-2t > 0 on the interval, and 1-2t+3t^2 has discriminant -8.
- Series: S = t/8 - t^2/2 + O(t^3), and S/epsilon = 1/32 - t/8 + O(t^2), which tends to 1/32 from below.
- Consequences: S/epsilon^2 tends to infinity, so no finite M can work. Any valid linear constant K must satisfy K >= 1/32.
- Heuristic explanation of v = 3/4: to first order the shortfall is delta(v - 1/2)(1 - v), which is largest at v = 3/4. So 1/32 is only a lower bound on K; the sharp constant is unknown.
- Mechanism: p lies in int(2Q), which a parallel square touching S_o cannot reach.

ITEM 6 (PROVED; the object is not overstated)
The object claims only three things:
- PARALLEL-CAP fails for unrestricted frames.
- There is no O(epsilon^2) correction.
- Any linear coefficient must be at least 1/32, and none is asserted.

It does not refute:
- a linear repair with K >= 1/32;
- absorption of the shortfall by orientation costs elsewhere. ANGLE-COST-type costs are also linear in the orientation distance (m(v) - 1 ~ v/2), so this stays open;
- PARALLEL-CAP in the parallel case;
- any seventeen-square statement, the optimality of E1, or boundary methods in general.

No exclusion is claimed, so E1 is untouched.

EXACT CONTROL
- Replay command: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-18/cost-linear/control.py
- It checks t in {1/10, 1/20, 1/37, 1/100, 1/1000}.
- Checks per t:
  - frames and bounds on x;
  - contact identities;
  - a full separating-axis test on the four edge normals, using exact rational vertices;
  - A_o by exact polygon clipping;
  - the shortfall identity against the closed form;
  - a rational bracket showing S/epsilon < 1/32;
  - the q embedding.
- Result: ALL PASS. At t = 1/10 the shortfall is 83/9801.
- This is a finite control, not the proof.

RELEVANCE
- Validity stage: independent non-author analytic audit; all items PROVED (SOUND). The registry stays master-proof-audit-pending until master integration.
- Exact gain against ACCEPTED scopes: no scalar change; 23099/5000 < s_17 <= U is unchanged. It is a method obstruction: PARALLEL-CAP cannot be extended to unrestricted frames, there is no O(epsilon^2) correction, and any mixed-frame estimate needs a linear term of at least 1/32 per maximum pairwise orientation distance, including for interior apices.
- Remaining gap: the sharp linear constant, mixed-cap accounting, and whether linear orientation costs absorb the shortfall globally.
- Proposed decision: admit as stated, optionally with the two presentational additions and the q embedding. Direct mixed-frame compensation work to linear-in-epsilon estimates.

## Verdicts

### 1. Rational frame family: **SOUND**

PROVED: c^2+s^2=1 from (1-t^2)^2+(2t)^2=(1+t^2)^2. The half-angle formulas give cos delta=c and sin delta=s. On (0,1/10], c>s>0. Frames at -delta and +delta are (c,-s) and (c,s).

### 2. Non-overlap of all three pairs, exactly: **SOUND**

PROVED for all t in (0,1/10]. Pairs (o,p) and (o,r) touch exactly along the normals (c,-s) and (-s,c), because xc+vs=(1+t)/(1+t^2)=(1+c+s)/2. For (p,r) my own rational normal (1,-1) gives a strict gap: min over S_p of (X-Y) is x+v-c > 7/10. The object's circumdisk argument also holds. The bound x_t >= 19/20 follows from the roots of 19t^2-10t+1. A full separating-axis test on exact rational vertices passes at 5 values of t.

Repair or gap: Presentational only: state the p-r normal (1,-1) explicitly.

### 3. Deficient-cap hypotheses: **SOUND**

PROVED: |p-o|^2=x^2+9/16 lies in [1.465,1.5625). |p-r|^2=2(x+v)^2>2. Delta=(x^2-9/16)/2 lies in (0,7/32). The angle at o is obtuse. The configuration meets all local hypotheses of thm:parallelcap except parallelism, and it is a deficient boundary cap of the three-centre hull. My own addition: with q=(-1,-1), opr becomes a deficient cap with interior apex o in a four-centre fan triangulation. The other two triangles have area >= 17/20.

### 4. Maximum angular distance: **SOUND**

PROVED: the orientations are 0 and +-delta. 2 delta=4 arctan t <= 2/5 < pi/4, so there is no wrap and epsilon=4 arctan t, which tends to 0. Rational bracket: 4t-4t^3/3 <= epsilon <= 4t.

### 5. Shortfall form, positivity, limit 1/32: **SOUND**

PROVED: A_o=(1-x+v)^2/2 (a corner triangle). The shortfall is 1/2-Delta-A_o=(1-x)(x-v)=t(1-2t)(1-2t+3t^2)/(8(1-t^2)^2), which is positive. S/epsilon=1/32-t/8+O(t^2), which tends to 1/32 from below. No M epsilon^2 bound can hold, and any valid linear K must be >= 1/32. Checked by exact polygon clipping at 5 values of t.

Repair or gap: The constant 1/32 is tied to epsilon as the maximum pairwise orientation distance; measured apex-relative it is 1/16. The sharp linear constant is unknown.

### 6. Scope: **SOUND**

PROVED: the claims are limited to three points: the unrestricted PARALLEL-CAP is false, there is no quadratic repair, and any linear coefficient must be >= 1/32 with none asserted. The object explicitly leaves 23099/5000<s_17<=U and optimality unchanged. It does not refute a linear repair, global absorption by linear angle costs, parallel PARALLEL-CAP, or E1.

## Overall

SOUND

## Files written

- cost-linear/REPORT.txt
- cost-linear/control.py
- cost-linear/control.out
- cost-linear/RESULT.json
