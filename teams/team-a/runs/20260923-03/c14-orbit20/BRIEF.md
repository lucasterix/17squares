# Brief — c14-orbit20 (family A-14: the exact R14 ∧ X14 witness in the constant orbit {(1,1),(2,2)})

Input (commit `0b065d6`): shard `teams/team-a/runs/20260923-01/c14-shards/const-0/`
(RESULT.md, `witness/*.json`, `witness_check.py`: 10 exact coupled/decoupled
R14 ∧ X14 witnesses; two T squares in hole cell (1,1) or (2,2) at
m = (8490713/25600000, 1828193/5120000), and similar). The relaxation and its
proofs are in `teams/team-a/runs/20260923-01/c14-struct-decide/C14X.md`
(adversary-SOUND), with the token theory in `fourteen-core/FOURTEEN.tex`.
Everything in C14 is CONDITIONAL on C14-TOK.

Class C14: exactly three unsigned tilts > 1/64 rad at L <= V = 11689/2500. The
orbit has constant holes {(1,1),(2,2)}.
1. Realizability, the decisive question. Search ACTUAL 17-square packings
   in this pattern (fourteen near-axis squares in the other grid cells, two T
   squares in hole (1,1) near the witness tilts, and the third T square)
   and minimise L with a float penalty method (the approach of
   `teams/team-a/runs/20260923-01/fifteen-core-sanity/`). Use structured starts
   from the witness plus random starts. Report the best L.
   - If some configuration reaches L <= V with penalty below 1e-9: rationalize
     it and check it EXACTLY with
     `teams/team-a/runs/20260923-03/resolve/adversary-admit-f0/repaired/admit_indep_R2.py`.
     An exact admissible C14 packing at L <= V would refute any C14 exclusion
     at V (not G). Report that at once.
   - If the best L > V, label it HEURISTIC.
2. Lost information: compare the witness with actual squares. Which true
   constraints does R14 ∧ X14 omit? For example, the full squares (not only
   cores) of the 14 near-axis squares; T-T separation beyond the typed rows;
   the third T square; wall-to-wall chains through the hole row. Name them
   exactly, and check which of them each witness violates, with exact
   arithmetic.
3. Strengthening: define one or more additional necessary conditions,
   prove the direction (packing ⇒ condition), and show exactly that they
   kill every witness in the const-0 `witness/` directory. If feasible, run a
   certified tiling of the strengthened relaxation for this orbit (reuse the
   c14x code in YOUR directory, as the shards did; disclose every change and
   verify with your own checker).
Deliverables: `ORBIT20.md` (or `.txt`), the search logs and best
configurations (JSON), exact checks, and `claim.json` per candidate
(`TEAM-A-R04-C14O20-...`).
