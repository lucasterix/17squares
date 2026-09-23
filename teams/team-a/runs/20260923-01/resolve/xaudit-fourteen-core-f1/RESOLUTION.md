<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/xaudit-fourteen-core-f1

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f1/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f1/resolve_labelwit.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f1/resolve_labelwit.json

## Derivation

Resolver report: objection C14-LABELWIT (xaudit-fourteen-core, finding f1). The harness refused REPORT.md, so the full report is in REPORT.txt. The input is commit f505750, FOURTEEN.tex Prop. prop:labelwit.

RESOLUTION: REPAIR, severity 'statement'.
- The written witness is invalid, and this is certified.
- The existential conclusion survives with an explicit repaired witness, proved sufficient.
- No exclusion depends on this proposition.
- Dependencies: only the definitions of FOURTEEN.tex, all re-derived. No RP3/RP4, MP6/MP7, STRUCT or RP4O1 is used.

0. Definitions re-derived
- Lemma chord: for tilt t>0 and width w, the set {offset: vertical chord > z} (z<1) is centred and has length w - z(w^2-1).
- So A_i (chord > gamma) and E_i (chord > c = (1+gamma)/2) are CONCENTRIC, with lengths f and e.
- Their difference is f - e = ((1-gamma)/2)(w^2-1), which is > 0 for w > 1. Call this (*).
- Prop. labels holds at the gamma level: a chord > gamma plus 4 cores exceeds 4 + gamma = V. So at most 2 distinct labels are demanded per generic phase, and all lie in K(a).
- E-exclusivity: on a 3-core column, 3 + 2c = V, so at most one E-demand per label.

1. Part A: the written witness fails (PROVED, COMPUTED_RIGOROUS)
- Its demands have measure e_i - d = 3h/5, so they are E-demands. They force E_L = (s, s+d+3h/5), E_S = (2s-2h/5, 2s+d+h/5) and E_R = (3s-3h/5, 3s+d).
- e(w) is strictly decreasing on [1, sqrt2], so e0 = d + 3h/5 fixes a width w0 ~ 1.1433247 > 1.
- By (*), each A_i is E_i widened by g0 on both sides, with exact bound g0 > 0.0249070.
- On the phase window (s-g0, s), labels 0 (L), 1 (S) and 2 (R) are all demanded. On (d, d+g0), labels 1, 2 and 3 are demanded.
- Three distinct labels violate Prop. labels for EVERY K(a), not only for K = {1,2}.
- Enclosure direction: demands grow with g0, so using the lower bound gives certified subsets of the true demands.
- No other reading rescues the data. If the listed sets were read as the gamma-level demands, the type-L bound beta - d >= f - d would give 3h/5 >= f - d > e - d = 3h/5, a contradiction.
- The objection is therefore correct: as written, the proposition checks only the weaker E-level form of the label condition.

2. Part B: the written widths cannot be kept in this pattern (PROVED)
- Pattern: K = {1,2}, with L on C1, S on C1 and C2, R on C2.
- Lower bounds on E-measures:
  - L and R: at least (f+e)/2 - d each. This uses u >= s and g < d.
  - S: at least e_S - d, provided e_S <= s.
- The per-label E budgets then give (f_L+e_L)/2 + (f_R+e_R)/2 + e_S <= 2s + d. With equal widths this is f + 2e <= 2s + d.
- At w0, f0 + 2e0 exceeds 2s + d by more than 6.84e-4 (exact). So the repair must change the widths, not only move the squares.
- The equal-width window for the pattern is w in [~1.143580, ~1.169490), i.e. tilts from about 8.96 to 10.79 degrees. w0 lies just below it.

3. Part C: the repair (re-derived and proved sufficient; the auditor's witness)
- Take w = 23/20 for all three squares. Then e = 1759619/2000000, f = 932119/1000000, g = (f-e)/2 and y = (e-d)/2.
- Footprints: A_L = (s, s+f), A_S = (2s-y-g, 2s+d+y+g), A_R = (3s+d-f, 3s+d), each E_i concentric with its A_i.
- Types, checked exactly:
  - L lies on C1 only; its left end s is in the closed gap G1.
  - R lies on C2 only; its right end 3s+d is in G3.
  - S meets C1 and C2 and contains G2.
  - No footprint meets C0 or C3.
- Gamma-level demands, each of measure f - d:
  - L: (d, f)x{1}
  - S: (s-(f-d)/2, s)x{1} and (d, d+(f-d)/2)x{2}
  - R: (s+d-f, s)x{2}
- Labels used are exactly {1,2} = K. Each label has at most 2 users, and at most 2 labels are active per phase.
- E-demands are disjoint per label, with gaps (2s+d-f-2e)/2 = 7681/10^6.
- The wall lemma holds.
- 2e - D = 36769/10^6 > 0 and 2f - D > 0.
- Tilt: sin t = (23 - sqrt271)/40. With a Machin upper bound for pi, t > 8.03 degrees (t ~ 9.41).
- So all three conditions cited by the proposition hold with no pair e_i + e_j <= D. The conclusion survives: Thm demand cannot be sharpened at the demand level.

4. Part D: strengthening (COMPUTED_RIGOROUS)
- The repaired footprints are realised by three actual closed unit squares with a common tilt and centres (x_i, x_i) on the diagonal.
- They lie in [0,V]^2 and have disjoint interiors: a*w = 1 + 824563/(4*10^7) >= 1.
- Their vertical footprints equal the horizontal ones, with Lambda = {1,2}.
- This is not a C14 packing, because the fourteen A squares are absent.

5. Proposed text edit
Replace the data of Prop. labelwit with the Part C witness. Say that the demands are disjoint per label at the E level, while the gamma-level demands of (L,S) and of (S,R) overlap, which Prop. labels allows. Optionally sharpen the remark to the Part B inequality.

Replay: /opt/homebrew/bin/python3 resolve_labelwit.py, run from the resolver directory. Expected last line: RESOLVE_LABELWIT PASS. The checker uses Fraction only and imports no producer or auditor code. I read the auditor's O2 text and grepped xa_controls.py for its structure, without running it.

Controls: nothing is excluded, so E1 is untouched. Part B's infeasibility is limited to the fixed pattern and widths.

Remaining gap: none for this objection. Realising the pattern together with the fourteen cores (R14) is still open.
