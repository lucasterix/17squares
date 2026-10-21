<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit:c14-struct-decide

## Summary

# xaudit-c14-struct-decide — non-author adversary of c14-struct-decide (Team A, run 20260923-01)

(The harness refused REPORT.md, so this is REPORT.txt, as the rules instruct.)

- Claims audited: TEAM-A-R03-C14X-W14, TEAM-A-R03-C14X-CONST, TEAM-A-R03-C14X-MOVE (family A-14).
- Producer: worker c14-struct-decide. Its files were read in this worktree; they are uncommitted, so there is no immutable producer commit yet. The spawner should record the commit that freezes them.
- Auditor code: my own exact Fraction code in this directory. It imports nothing from the producer. I read the producer's verifier to learn the certificate format and the row names, and read the producer's JSON only as data for comparison. I did not run the producer's checkers.
- Status: audit complete. Verdicts: W14 SOUND, CONST SOUND, MOVE SOUND. All three stay CONDITIONAL on TEAM-A-R02-C14-TOK, which is a candidate: audited SOUND by xaudit-fourteen-core, not master-accepted.

## Scope, quantifiers and conventions (checked)

- Domain: admissible packings in [0,L]^2 with L <= V = 11689/2500, treated in [0,V]^2 because only containment is used.
  - Closed unit squares, interiors disjoint, boundary contact allowed.
  - Chords are open segments, so separation rows use non-strict inequalities.
  - Typing uses closed containment of the open fat interval.
  - Generic phases enter only through TOK.
- Exactly three unsigned tilts lie in (1/64, pi/4]. They are parametrised by m = tan(t/2) in (tan(1/128), sqrt2-1], inside [1/128, 41422/100000], with both signs.
- The C14 extras t_max > 8.03 deg and t_mid > 1.28 deg are indeed never used.
- E1 control, my own exact test:
  - E1 at U and Team B's E1 at V (git show 49d4f23) each have 10 tilts <= 1/64 and 7 tilts > 1/64.
  - Both lie outside the class, so nothing here excludes them.
- The fifteen-core witnesses (PAIR-WITNESS, N1, s', NCORE_r1) are relaxation witnesses of a different class, with 15 cores. My actual 14+2 configurations (below) play their role here.

## Re-derivation (my own proofs; direction is always actual packing => condition)

1. **Setting.** TOK (g) and (e) give the setting when K and Lambda are constant.
   - Every token has constant indices, so its core has p in [ks, ks+d] and q in [ls, ls+d].
   - Cells are distinct at generic phases, so there are 14 occupied cells, one A square each, and a 2-cell hole set H whose column multiset is K.
   - Core lemma: l(1/64) - s >= 451/196608000, exact (Taylor bounds; l is decreasing).
2. **W1 and W2.**
   - W1: c_x >= w/2 >= 1/2, so p >= (1-s)/2.
   - W2: by the separating axis theorem, some edge normal n satisfies |n.dc| >= 1.
     - The near-vertical normal gives |dx| >= 64(1-d) > V-1, which is impossible.
     - The near-horizontal normal gives |dx| >= 1 - d/64.
   - Two cores in one row have |dq| <= d and strictly ordered x-ranges. That gives the chains, and the two-pass longest-path values are valid bounds.
3. **Closed forms.** I checked every occupied cell of all 21 orbits exactly against the closed forms of C14X.md s1, for full rows and rows with one hole. The W14 bound table in w14_struct.json equals my values on both axes.
4. **X14 and typing.**
   - X14: for x in (P+, P- + s) the line crosses the open core, so the A-chord is >= 1. Distinct cells give disjoint chords, and the gap lemma gives the windows and the sum bound.
   - On X4 every T chord is <= gamma, so A_i misses X4. Also A_i is inside [0,V], since x >= w/2 >= f/2.
   - A full column k gives C_k inside X4 directly, because every one of its cores covers C_k.
   - A component that meets no hole band lies in one gap of length d < sqrt2 - gamma <= f.
   - Every live component meets only hole bands; my code asserts this.
   - The G_2 "iff" (K = {0,3} in x, Lambda = {0,3} in y) and the Prop G14 end-cover table match my own X4 and Y4 exactly.
5. **Sub-labels B3 and "e j j'".**
   - Exhaustive: A_i meets 1 or 2 consecutive bands, because C_j and C_{j+2} are s+d > 1 apart.
   - Each row is necessary.
   - The B3 end claim holds: a component holding C_k and C_{k+1} ends at or before (k+2)s+d and at or after (k-1)s+d, or at a wall. Checked exactly.
6. **Poke rows.**
   - A strict poke with x - f/2 >= E has depth p <= (w-f)/2 = gamma*a*c < min(a,c). So the line x = E crosses exactly the two edges at the extreme vertex.
   - Lines just outside E lie in X4 with c_g = 4. The T chord there lies in some [j, j+gamma], a subsequence keeps j fixed, and the limit chord lies in it.
   - (E,m) on or beyond the lower edge line is equivalent to m <= y_lo, because n_y < 0.
   - The side-normal table was derived by me for both signs and all four sides.
   - Exact test: 15,000 random pokes with the chord computed exactly from the polygon. Window membership is equivalent to the rows in every trial.
7. **TT and TC rows.**
   - SAT with half-widths 1/2 and (|n.u|+|n.v|)/2.
   - For TC: the open core lies in int A, so SAT applies to the closed core. The core half-width along u and v is s*w/2. The core box comes from W14.
   - Tested exactly with 1,660 disjoint T-T pairs and 1,323 disjoint T-core pairs. Disjointness was decided by exact polygon clipping (area 0), not by SAT. Some option holds, both with exact coefficients and with interval rows over random tilt boxes and core boxes containing the truth.
8. **Enclosures and Farkas.**
   - c decreases and a increases. w is unimodal (dw/dm = -2(m^2+2m-1)/(1+m^2)^2). f decreases on w >= 1/(2 gamma). Every bound is taken in its weakest direction.
   - Centred Farkas: sum y rho_hi + sum_j max|S_j| hw_j < 0 contradicts any z in Z.
9. **F-domains and closure.**
   - Single leaves plus open boxes partition [1/128, MMAX]. Pair jobs tile F x F'.
   - If a sub-multiset is closed for every sign vector, a certificate applies to the actual squares. This is valid for all three T squares, since every T lies in some cell.
   - Symmetry reduction: the reflection x -> V-x maps fixed column k to 3-k and slider band k to 2-k, and flips the tilt signs. Both signs are covered.
10. **Lemma M.**
    - From TOK (e) and (c): each token is fixed or a one-step slider.
    - The rules are necessary:
      - (i) a fixed token and a slider coincide on an open phase set;
      - (ii) same-band sliders collide for small a;
      - (iii) a phase product set contains generic points.
    - Counting cells: 14 + #chains = 16 - #fixed holes.
    - (d) of TOK is not needed.
    - My enumeration is by slider subsets with union-find. It gives 190 orbits (80 one-chain, 110 two-chain), in the producer's order.
    - The pattern relaxation uses only ranges (band closures) and chains between tokens with the same fixed index, and these are strictly ordered by rule (i). All of this is valid.

## Independent certificate replay (own code; COMPUTED_RIGOROUS replay)

xa_lib.py re-derives from row names every structure, pattern, Z box, row, option set, path discipline and Farkas leaf. xa_replay.py checks:
- the 1-D partitions of the singles, by exact contiguity;
- that the pair initial boxes equal the product of my own F-domains;
- the pair tilings, by containment, pairwise interior-disjointness (sweep) and exact area.

| level | jobs | checked | complete | exact leaves | failures |
|---|---|---|---|---|---|
| singles | 204 | 204 | 44 | 171,089 | 0 |
| pairs | 234 | 140 | 140 | 6,634,445 | 0 |
| msingles | 3132 | 3132 | 2271 | 1,040,135 | 0 |
| mpairs | 195 | 189 | 189 | 3,383,650 | 0 |

- Pair jobs listed incomplete are not used anywhere.
- Total: 11,229,319 leaves, 0 failures. The smallest normalised margin is 1.03e-9, and every margin is an exact strict inequality.
- My sqrt2 bound, 665857/470832, is tighter than the producer's and still valid.
- No coupled row (ch, lc, hc) occurs in any used certificate: my checker rejects them. Coupled mode (weakest step 4) is therefore not load-bearing.
- Two full runs gave identical results, job by job.
- **Closure** (xa_closure.py, own cells; either order of pairs accepted):
  - Constant: exactly the 13 claimed orbits are excluded. Their orbit sizes sum to 78 of 120 pairs. The open-multiset counts of the 8 open orbits equal the producer's.
  - Moving: 95 excluded (25 one-chain, 70 two-chain), 54 by singles alone, the same set as closure_moving.
- **Worked leaf.** It is reproduced exactly: the Z box, core (0,3) box and the eight margins 0.258, 0.285, 0.285, 0.258, 0.199, 0.174, 0.171, 0.202.
- **Sensitivity** (xa_mutate.py). The checker rejects each of these mutations:
  - a dropped option;
  - a sibling-option row;
  - a multiplier scaled by 1e4;
  - a widened tilt box;
  - swapped poke normals (26/46 records);
  - a wrong sub-label (46/46);
  - a missing leaf in a tiling.
  A sign flip is rejected on a singles sample. On pairs_00_0*00-0*00 it is legitimately accepted: those are pure-tt leaves that fail for either sign.
- Row usage in used certificates: tc, pk and tt all carry load (pk appears in about 45% of leaves), and there are 9,213 empty-box leaves in msingles.

## Counterexample attempts (none found)

- **Positive controls** (xa_controls.py): six exact actual configurations of 14 axis-parallel squares plus tilted squares, including the producer's own witness PC0. Disjointness was decided by exact clipping. Structures 8, 0 (stacked labels 0/1; label B), 16 and 3 were tested.
  - W14 holds on the actual cores, and typing finds the cells.
  - The full relaxation accepts every configuration: z is in Z, and every disjunction has an option whose true inequality meets the relaxed rhs (33, 33, 33, 16, 35 and 33 disjunctions).
  - No certified leaf of any job contains any configuration.
- Row-validity tests and extremal checks as above. No violation.
- **Lemma M completeness cross-check** (xa_lemmaM.py) against the independent HP-CLASS classification of TEAM-A-R03-C14P-PAT (read as data).
  - All 190 Lemma M orbits occur in HP-CLASS.
  - HP-CLASS has 6 more orbits. Each has two holes on one line with overlapping supports, and I prove them impossible: a token-level simulation of a line under one-step sliders (TOK (e)) shows hole supports are always disjoint intervals.
  - Side note for that worker: HP-CLASS over-counts by these 6 orbits. That is harmless, because a superset of patterns only weakens their conclusions.

## Objections (none load-bearing; textual only, each with its repair)

1. claim_w14.json's label cites TOK (e),(g). The Lemma M part also needs TOK (c),(e). Repair: state "(c),(e),(g)" in the label. The dependency list is already right.
2. C14X.md s6 cites TOK (d) for Lemma M. It is not needed; (c) and (e) suffice.
3. C14X.md s2 typing proof: "a full band lies in X4 (checked for every structure)" has a one-line proof. All four column-k cores have p in [ks, ks+d], so each covers C_k.
4. B3 proof: the lower counterpart of "[4s, V]" is G_0 = [0, d]. It has length d < f, so the argument is symmetric.

## Verdicts

- W14: SOUND, CONDITIONAL on TOK (c),(e),(g).
- CONST: SOUND, COMPUTED_RIGOROUS, CONDITIONAL on TOK (e),(g).
- MOVE: SOUND, COMPUTED_RIGOROUS, CONDITIONAL on TOK (c),(e) and Lemma M; I re-proved Lemma M.

## Reproduction (from this directory, /opt/homebrew/bin/python3, standard library)

| command | expected output |
|---|---|
| `xa_math.py` | `XA_MATH PASS` (constants, W14 closed forms and tables, G_2 iff, typing/B3, 190 patterns, E1, row tests; about 10 s) |
| `xa_replay.py singles 6`, then `msingles`, `pairs`, `mpairs` | `failures 0` at each level (about 3 min in total; resumable; delete `xa_out/` for a fresh run) |
| `xa_closure.py` | `XA_CLOSURE PASS` |
| `xa_controls.py` | `XA_CONTROLS PASS` |
| `xa_mutate.py` | `XA_MUTATE PASS` |
| `xa_lemmaM.py` | `XA_LEMMAM PASS` |

## Coverage and remaining gap

- Confirmed, conditional on TOK:
  - 13 of 21 constant orbits (78 of 120 hole pairs), including the corner-diagonal central-G_2 orbit;
  - 95 of 190 moving patterns.
- Open:
  - 8 constant orbits: {(0,0),(1,1)}, {(0,1),(1,0)}, {(0,1),(1,2)}, {(0,1),(1,3)}, {(0,1),(2,2)}, {(0,1),(3,2)}, {(1,1),(1,2)}, {(1,1),(2,2)};
  - 95 moving patterns;
  - master acceptance of TEAM-A-R02-C14-TOK.
- Nothing here proves G, changes 73/16, or touches E1.

### TEAM-A-R03-C14X-W14 — SOUND

SOUND as a CONDITIONAL statement, on TEAM-A-R02-C14-TOK (c),(e),(g), which is a candidate audited SOUND but not master-accepted. My own re-derivation:
- TOK (g),(e) give fixed tokens and 14 distinct cells.
- Core lemma: l(1/64) - s = 451/196608000 > 0.
- W1; W2 by the separating axis theorem, where the near-vertical normal is impossible because 64(1-d) > V-1.
- Longest-path chains, with the closed forms checked for every cell of all 21 orbits.
- X14 through open cores and the gap lemma.
- Typing: a full column k puts C_k in X4, and gaps have length d < sqrt2 - gamma.
- B3 and 'e j j'' labels are exhaustive, and every row is necessary.
- The G_2 'iff' holds per axis.
- Lemma M rules (i)-(iii) and the count 14 + #chains <= 16. My own enumeration gives 190 orbits (80 + 110) in the producer's order.
- Prop G14's end-cover table and the W14 bounds table equal my own values exactly.
- On six actual exact configurations, W14 holds and typing finds the cells.
- Cross-check with the independent HP-CLASS: every Lemma M orbit occurs there. HP-CLASS's 6 extra orbits are impossible (proved by a line-level token simulation).

Repair / counterexample: No counterexample found. Textual repairs, none load-bearing:
- the claim_w14 label should cite TOK (c),(e),(g);
- TOK (d) is not needed for Lemma M;
- 'full band in X4' has a one-line proof;
- the lower B3 wall piece is G_0 = [0,d].

### TEAM-A-R03-C14X-CONST — SOUND

COMPUTED_RIGOROUS and CONDITIONAL on TOK (e),(g).
- Independent replay with my own Fraction code: 204 singles (171,089 leaves) and 140 complete pairs (6,634,445 leaves), 0 failures.
- Tiling checks:
  - singles: exact 1-D partition;
  - pairs: initial boxes equal the product of my own F-domains, and the leaves tile them (disjointness sweep plus exact area).
- My own closure excludes exactly the 13 claimed orbits: 78 of 120 pairs, including {(0,0),(3,3)}. The open counts of the 8 open orbits match the producer's.
- No coupled rows are used.
- Mutation tests show the checker is sensitive.
- The worked leaf is reproduced exactly (margins 0.171 to 0.285).
- Positive controls, including the producer's witness: the relaxation accepts real configurations, and no certified leaf contains one.
- E1 has 10 near-axis squares, so it lies outside the class.

Repair / counterexample: None needed. Six exact actual configurations (structures 8, 0, 16 and 3) were tested: no certified leaf contains any of them.

### TEAM-A-R03-C14X-MOVE — SOUND

COMPUTED_RIGOROUS and CONDITIONAL on TOK (c),(e) and Lemma M, which I re-proved.
- Independent replay: 3,132 moving singles (1,040,135 leaves) and 189 complete moving pairs (3,383,650 leaves), 0 failures.
- My own pattern enumeration and structures: ranges are band closures, and chains run only between tokens with the same fixed index, strictly ordered.
- The generalised labels are exhaustive.
- My closure gives 95 excluded pattern orbits (25 one-chain, 70 two-chain), 54 of them by singles alone. The set is identical to closure_moving.
- Two full replay runs are identical.

Repair / counterexample: None needed. Side note: the parallel HP-CLASS (TEAM-A-R03-C14P-PAT) over-counts by 6 impossible same-line overlapping orbits. This is harmless, since it is a superset.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_lib.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_replay.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_closure.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_math.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_controls.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_mutate.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_lemmaM.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_audit.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_math.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_closure.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_controls.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_mutate.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_lemmaM.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_out/singles.jsonl
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_out/pairs.jsonl
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_out/msingles.jsonl
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_out/mpairs.jsonl
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_logs/
