# Hypotheses actually used vs displayed — thm:main and thm:four

Producer: `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex` @ `c91f22d4`.
Auditor: `rp4-audit-adversary` (did not author). Method: every inference of each
proof was re-derived by hand (REPORT.md, sections A1-A6), and each inequality or
fact it needs was matched against the displayed hypothesis list. Legend:
D = displayed in the theorem statement; I = implicit but proved inside the text;
N = numeric fact about the fixed constant V; U = used nowhere (harmless surplus).

## Global conventions (both theorems)

| # | Fact used | Where used | Status |
|---|---|---|---|
| G1 | closed unit squares, pairwise disjoint interiors, inside `[0,L]^2`, `L <= V` | container enlargement, chord disjointness | D (preamble) |
| G2 | unsigned tilt in `[0, pi/4]` mod quarter turns; `w(t)=cos t+sin t` is the width in both axis directions | all width statements | D (preamble) |
| G3 | `0 <= delta < beta <= pi/4`; type A = tilt `<= delta`, type T = `delta < tilt <= beta` | type split; `w` increasing so `1/w(delta) >= 1/w(beta)` | D |
| G4 | `9/2 < V < 5`, hence `V-4 > 1/2`, `V/5 < 1`, `4 - V < 0`, `(V-2)^2 > 2` | `1/2 < R < H`, window comparisons, final reflection step | N (V is a fixed rational; all four are exact rational facts) |
| G5 | open chords of distinct squares on one line are disjoint and lie in `[0,V]`, so their lengths sum to at most `V` | every capacity count | I (proved in thm:main's last paragraph) |
| G6 | Lemma lem:chain (five-chain), including the clique/colouring dichotomy for arbitrary signed rotations | chain existence | I (proved) |
| G7 | Lemma lem:chord: chord formula, `K_H`, `K_R`, endpoint bound `V-1+e_H(w)`, `K subset [0,V]`, tilt 0 case | intervals, capacities, coverage | I (proved; independently validated exactly here: `chord_lemma_check.py`, 768 formula + 3840 threshold checks, 0 failures) |

## thm:main (single grid, at most three T)

| # | Fact used | Where | Status |
|---|---|---|---|
| M1 | `H <= 1` | lem:chord threshold regime (`H <= 1/cos t`); `R >= V-4 > 1/2` | D (eq:bounds1) |
| M2 | `5H > V` | `R < H`, `n_0 <= 4` | D |
| M3 | `a <= 1/w(delta)`, `b <= 1/w(beta)` | box sides of A and T | D |
| M4 | `a >= b` | "inscribed box side at least b in either type" — but this already follows from M3 + G3 | D, U (redundant) |
| M5 | `2 + a + 2b > V` | interior chain members are T | D (eq:chaincond) |
| M6 | `S <= w(delta) - H(w(delta)^2-1)` and `H > 1/2` (from M2 + G4) so `ell_H` decreases on `[1, sqrt2]` | every A interval has length `>= S` | D (eq:bounds2) + I |
| M7 | `E >= max(0, e_H(w(delta)))` and convexity of `e_H` | left endpoints `<= V-1+E` | D + I |
| M8 | `R := V-4H`, `Z <= ell_R(w(beta))/2`, `ell_R` decreasing (`R > 1/2`) | pinned chord `> R` | D (eq:bounds3) + I |
| M9 | `1/2 < S <= 1` | `L_2 < U_1` uses `S > 1/2`; `L_2 - U_2 < 0` uses `S <= 1` | D |
| M10 | `S >= b` | monotonicity of `P_k^+ - Z - kS`, `P_k^- + Z - kS` in `k` (eq:phase3 implies eq:pinnear3) | D |
| M11 | `4S > V-1+E` | `L_1 < U_1` and the covering (`q_3 > V-1+E`) | D (eq:covercond) |
| M12 | `2 + 5b/2 + Z > V + E` | `L_1 < U_2`, `L_2 < U_1`, `L_2 < U_2` | D (eq:zonecond) |
| M13 | `E >= 0` | `L_2 < 1-E-S <= 1-S` | D |
| M14 | generic phase exists (finitely many excluded `c` in a bounded open window) | covering of every A interval | I (proved) |
| M15 | `c - S < 0` (from `c < S`) and `c + 3S > V-1+E` | indices `j <= -1`, `j >= 4` impossible | I (from the window) |

Verdict: every fact used is displayed or proved in the text. No missing hypothesis
of the FF1 `sigma >= bmin` type: the chain step here bounds one interior A by `a`
and the two other interior members by `b` (no ordering between `a` and `b` is needed
for that bound, and M4 is displayed anyway).

## thm:four (reflected probes, at most four T)

| # | Fact used | Where | Status |
|---|---|---|---|
| F1 | `H <= 1`, `5H > V`, `R = V-4H` | `1/2 < R < H <= 1`; capacities | D |
| F2 | `a <= 1/w(delta)`, `b <= 1/w(beta)`, `2+a+2b > V` | interior members are T (no endpoint-type assumption) | D (eq:fourchain) |
| F3 | `a >= b` | not needed (see M4) | D, U |
| F4 | end contributions `(w+1/w)/2 >= 1` for ANY tilt, interior `h >= b` | pins eq:pins hold whatever the endpoint types are | I (proved in lem:chain) |
| F5 | `0 < S`, `S <= ell_H(w(delta))`, `S <= ell_R(w(beta))`; `ell_H, ell_R` decreasing | every A interval and every T interval has length `>= S` | D (eq:visibility) + I |
| F6 | `S <= 1` | not used in the proof of thm:four (only `c < S` and `q_3 = c+3S` matter) | D, U |
| F7 | `Z_H <= ell_H(w(beta))/2` | pinned chords `>= H` on `q_1, q_2` (needed for "Q* on q_1 or q_2 forces n_j <= 2") | D (eq:fourzones) |
| F8 | `Z_R <= ell_R(w(beta))/2` | pinned chord `> R` on `q_3` | D |
| F9 | `E >= max(0, e_H(w(delta)), e_R(w(beta)))`, convexity of `e_H, e_R` | left endpoints of all A and T intervals `<= V-1+E`, and `E >= 0` in the last line | D (eq:fourwalls) + I |
| F10 | window `W` nonempty (eq:phase4), explicit `max_k`/`min_k` (no monotonicity in `k`, so `S >= b` is NOT needed here) | phase exists; `c < S`; `c+3S > V-1+E`; `|q_k - p_{k+1}| < Z_k` for every allowed pinned position | D |
| F11 | generic `c` avoiding both lattices `c + SZ` and `V - c + SZ` | covering in both grids | I (proved; in the F rows it is in fact vacuous because every interval length exceeds `S` strictly: `covering_edge_cases.json`) |
| F12 | reflection `x -> V-x` preserves: the container, disjoint interiors, unsigned tilts, disjointness of open box projections (with reversed order), hence the SAME chain reversed is a five-chain with the SAME interior set; `V - [P_{4-k}^-, P_{4-k}^+] = [P_k^-, P_k^+]` | reflected pins, identity of `Q*` | I (stated; verified exactly in `chain_examples.py`) |
| F13 | `2q_3 - V > V - 2 + 2E >= V-2 > sqrt2 >= w` | final contradiction | N + D (`E >= 0`) |
| F14 | exactly four T squares (from `14 <= 13` when only three) and hence a unique extra `Q*` | Q* definition | I (proved) |

Verdict: every fact used is displayed or proved in the text; `a >= b` and `S <= 1`
are displayed but unused (harmless). No hidden hypothesis found.

## Hypotheses of thm:four that the auditor's shortcut O1 shows to be UNNECESSARY

(see REPORT.md, O1 and `reflected_wall_count_certificate.py`): `S <= ell_R(w(beta))`
(T visibility), `Z_H`-pins at `k = 1,2` (pins `> R` suffice), and the whole
uniqueness-of-`Q*` step. What O1 needs beyond thm:main is only `2c + 3S < V` for the
chosen phase, which holds throughout every F window (`2c_+ + 3S < V` in all 13 rows)
and is compatible with every C window (12/12 rows certified).
