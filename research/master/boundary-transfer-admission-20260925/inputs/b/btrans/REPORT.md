<!-- Transcribed by the Team B spawner on 2026-09-25 from the btrans worker's final reply
(task notification); the worker's REPORT.md write was blocked by the harness. -->

# btrans REPORT — B-20260925-013 rev 1 (queue rev 33), run 20260925-03

**Input and scope.** Worker `btrans` did not author `BOUNDARY_TRANSFER.tex`. The frozen input is `663c7194`, lines 655–719. Excluded, as required: no mesh, no E1 census, no ladder, no weight optimization, no construction scan, no solver call, no b ≤ 4 assumption. Team A's scope (`lem:clip`, `lem:del`, `prop:localq`) is used only as a dependency.

## AUDIT_STEP1

### (a) `thm:wallframe` — SOUND
The verdict depends on `thm:transfer`: its identity, E ≥ 0 and I ≥ 0.

- **K ⊆ C.** Each square has inradius 1/2, so every centre lies in C, and C is convex. The area |C| = (L−1)² because L ≥ 1 holds automatically.
- **Half-square.** Take any boundary centre p: an extreme vertex, or a centre inside a hull edge. A supporting line through p exists. Reflecting through p maps Q_p onto itself, so |Q_p∖H| = 1/2. After clipping to C, |(Q_p∖K)∩C| ≥ (1/2−f_p)₊.
- **Disjointness.** Each of these sets lies in its own square, and the squares are interior-disjoint. So pairwise overlaps have area zero. This holds for collinear boundary centres (same supporting line, different squares) and for any contacts. All the sets lie in C∖K.
- **Direction of each step.** From |K| = (L−1)² − |C∖K|, dropping −E ≤ 0 gives an upper bound on n. The b terms match b/2, and 1/2 − (1/2−f)₊ = min{1/2, f}. The "in particular" clause uses B = 0 and −I ≤ 0.
- No repair is needed.

### (b) Edge-penalty proposition — SOUND
- **Derivatives.** ∂/∂a of (a+b−c)/(2√(ab)) equals b(ab)^(−3/2)(a−b+c)/4, and symmetrically for b. Both numerators are positive on the region because b < c ≤ c+a.
- **Path.** The path (a,b) → (1,b) → (1,1) stays in the region a, b ≥ 1 and a+b < c.
- **Nondegeneracy remark.** The intermediate points do not need to be triangles for the argument. The author's claim H > 0 is still true: (c−a−b)² < 4 ≤ 4ab.
- **Endpoint and final step.** The endpoint has cos α₀ = (2−c)/2. Since cot is decreasing, cot α ≥ (2−c)/√(c(4−c)). Multiplying by (c−2)/4 > 0 gives the claim. The non-obtuse case is trivial.
- **The cap c < 4 is necessary.** Legal axis-square triples (0,0), (1,d), (2,0) give B_e = (d²−1)/(4d), which tends to −∞ (control C4).
- **No adverse term dropped.** Edges with c ≤ 2 contribute exactly 0. Every boundary edge with 2 < c < 4 gets its penalty. Only −E and −I are dropped, and both have a proved sign.
- **Sharpness.** The triangle with squared sides (1,1,c) is not realizable by packed squares, so the bound is valid but never attained.

### Comparison with the author's controls
The author's controls agree with my derivation wherever they overlap. They use axis-parallel squares only and have B = 0 in both examples. They do not test:
- the penalty proposition;
- any case with B ≠ 0;
- a boundary edge with c ≥ 2;
- rotated squares;
- the half-square inequality for each centre separately.

My controls add all of these except rotated squares (my controls are axis-parallel too). All 120 exact checks pass and no discrepancy was found. I did not replay the author's script.

## Step 2 (proofs in `STEP2.md`; my own proofs, not audited)

**Definitions.**
- **S** is the set of boundary edges longer than √2 whose incident triangle has both other edges at most √2. For these edges √2 < ℓ_e ≤ 2√2, with no cap at 2.
- **S′** is the subset of S whose apex q_e is an interior centre, with no two edges sharing an apex.
- **h_e** is the distance from the apex to the edge line.
- **m_e** = 1/max(|cos φ|, |sin φ|), where φ is the actual orientation of the apex square relative to the edge.

**S2-i (exact identity).** For every e in S, E_{T_e} + B_e = Δ(T_e) − 1/2. Distinct edges in S have distinct triangles. So each such edge costs at most 1/2 − Δ(T_e), which is less than 1/2 and never worse than the penalty. This holds for edges of length 2 to 2√2 as well, where B_e alone is unbounded below.

**S2-ii (joint inequality).**

n ≤ (L−1)² + 1 + Σ_{∂K} min{1/2, f_p} − I − Σ_{e∉S} B_e + Σ_S (1/2 − Δ(T_e)) − Σ_{S′} (1/2 − m_e h_e − f_{q_e})₊

The net cost of each edge in S′ is min{1/2 − Δ, f_q + h(m − ℓ/2)}. If the gap satisfies ℓ_e ≥ 2m_e, the net cost is at most f_q. The proof bisects Q_q by the line through q parallel to the edge, bounds chord length by m_e using the actual orientation, applies Fubini, and uses disjointness of distinct squares.

**Exact controls (axis squares, exact fractions).**
- **C1:** B = −5/32 < 0, so the adverse term really occurs.
- **C2:** an edge with c = 4, outside the penalty proposition. S2-ii holds with equality there: f_q = 1/2 − Δ = 1/4.
- **C3:** an exact counterexample to the proposed inequality P*, "1/2 − Δ(T_e) ≤ min{1/2, f_q}". Here 1/4 > 0. S2-ii still gives net cost 0.
- **C4:** the family at c = 4 whose boundary term is unbounded below.

**Answer to the step-2 question.** In this bounded situation the boundary data do carry joint information beyond area and perimeter. When an interior centre bridges a long hull edge, the cost is capped. The instability of the hull count, when a centre crosses the hull boundary, is absorbed exactly by S2-i. This does not address squares lying flush against a wall.

## Validity (separate from relevance)
- **Step 1:** independent non-author analytic audit, SOUND for both (a) and (b). Evidence stage: independently audited candidate, not master acceptance.
- **Step 2:** reported, my own proof only; it needs the non-author adversary `btrans-adv`.

## Relevance
- **Step 1:** Absicherung (verification).
- **Step 2:** "Kandidat für einen Fortschritt in Aufgabe B-013; Prüfung offen" (proof_ingredient). It is also a method_obstruction for the specific inequality P*.
- No bound or domain changes: the interval 23099/5000 < s₁₇ ≤ U is unchanged. No n = 17 exclusion, no scalar bound, no k = 7 claim, and E1 was not used.

## Precise remaining global boundary gap
1. **Flush wall squares.** Σ_{∂K} min{1/2, f_p} is 1/2 for each boundary square lying flush against a wall. Neither the wall-frame theorem nor S2 turns such wall rows into a loss. What is missing is a proved relation between wall rows and E/I that is not a uniform boundary sum.
2. **Edges beside a second long edge.** For a boundary edge longer than √2 whose triangle has another edge longer than √2, the signed B_e and the long-edge terms in E and I remain. For edges in S whose apex is a boundary centre or is shared, only S2-i applies.
3. **Edges of length at least 2 outside S.** No finite penalty exists (C4).
4. **Team A dependencies.** The results depend on Team A's audit of `lem:clip`, `lem:del` and `prop:localq`.

## Resources
- CPU under 0.2 CPU-seconds in total; the control script took 0.031 CPU-s and 0.032 s elapsed.
- At most one process at a time.
- Elapsed from 04:09:56Z to 04:18:42Z.
- Nothing is PENDING.

**Replay:** `python teams/team-b/runs/20260925-03/btrans/btrans_controls.py OUT.json` (standard library only; never run with `-O`).
