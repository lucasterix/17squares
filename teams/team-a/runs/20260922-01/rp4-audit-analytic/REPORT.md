# Claim or experiment

- Claim ID / approach family: TEAM-A-R01-RP4AUDIT-ANALYTIC / A-RP adversary (independent analytic audit of RP3 = `thm:main` and RP4 = `thm:four`)
- Producer and immutable base commit: master, `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex` at c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6 (file sha256 0bb38b66d42f28b9d2129b76dd46820f8cd141c38849f674a14bc0bca3266c02, identical in `git show c91f22d4:...` and at worktree HEAD d4e75045)
- Status: independently-audited (this worker's vote): **thm:main SOUND, thm:four SOUND**; item 8 REPAIRABLE (one-line text insertion, statement unaffected). Not yet master-accepted; two further A-RP votes pending.
- Exact domain and quantifiers, including angles, counts, L and boundaries: admissible packings per `PROBLEM.tex` (closed unit squares, interiors disjoint, boundary contact allowed, unrestricted rotations reduced modulo quarter turns to unsigned tilts in `[0, pi/4]`), `L <= V = 11689/2500`; thm:main: all tilts `<= beta`, at most three tilts `> delta`, rows C1-C12; thm:four: at most four tilts `> delta`, rows F1-F13 (rows listed in `VERDICTS.md`). Chords are open interior segments; "generic phase" = `c` in the open window `W` avoiding the finitely many phases at which an interval endpoint lies on `c + SZ` or `V - c + SZ`.
- Exact statement: verdict per BRIEF item 1-14 in `VERDICTS.md`; own derivation in `DERIVATION.md` (D1-D10).
- Accepted and candidate dependencies; source paths and hashes: FC1 `archive/packing17_proof_7pc6f5x7/responses/r2_20260922/family-D/FIVE_CHAIN.tex` (+ `xaudit-family-D/REPORT.md`, repair D1 `w = |cos|+|sin|`); FF1 `.../r3_20260922/family-F/F1_THEOREM.md` (+ `xaudit-family-F/REPORT.md`, the `sigma >= bmin` gap pattern). lem:chain in the target re-proves FC1 self-containedly; my D1 agrees. RP3/RP4 are the audited objects, not dependencies.

## Proof or certified construction

Re-derived independently (before reading the producer proofs in detail):
inscribed box side `1/w`; chain inequality with end costs `(w+1/w)/2 >= 1`;
chord profile of a line at offset `u` in a square of tilt `t`: plateau `1/cos t`
for `|u| <= (cos t - sin t)/2`, tail `(w/2-|u|)/(sin t cos t)`; superlevel
`{chord >= H}` is `|u| <= (w - H(w^2-1))/2` because `2 sin t cos t = w^2-1` and
the threshold lies in the tail (`sin t (1 - H cos t) >= 0`); strict `> R`
version; left endpoint `<= V - 1 + e_H(w)`; `ell_H, ell_R` decreasing for
`H, R > 1/2`; `e_H, e_R` convex; `e_R <= e_H` pointwise because `R < H`;
lattice coverage by four probes (only left-endpoint genericity needed);
pins `P_k^±` without any endpoint-type assumption; capacities 4 / 3 / 2 with
multiplicities; reflection of the same packing and reversal of the same chain
gives the same `Q*` two chords at `q_3 > V-1+E` and `V-q_3 < 1-E`, separated by
`> V-2 > sqrt2`. Direction of every implication: all steps are necessary
conditions on an actual packing (packing => box relaxation => chord counts);
no relaxation witness is turned into a packing anywhere. Details: `DERIVATION.md`.

Result of the attack on the producer text: every step is justified; the only
thin spot is the unwritten comparison `e_R(w(delta)) <= e_H(w(delta))` (item 8),
supplied in `VERDICTS.md`. Hypotheses `a >= b` and `S <= 1` are listed but
never used (harmless). No used-but-unlisted hypothesis (contrast FF1).

## Reproduction

All commands from this directory, `/opt/homebrew/bin/python3` (3.14, stdlib, Fraction only; never `-O`):

- `/opt/homebrew/bin/python3 own_kernel_check.py` -> `checks: 433 pass, 0 fail` / `ALL PASS`; writes `own_kernel_check.json`. Own Machin pi and alternating Taylor enclosures rounded outward to 1e-60; constants parsed from the TeX tables (text). Verifies for all 25 rows: `a <= 1/w_hi(delta)`, `b <= 1/w_hi(beta)`, `H <= 1`, `5H > V`, `2+a+2b > V`, `S`/`S_A^-` `<=` concave-minimum of `ell_H(w(delta))`, `S <= ell_R(w(beta))` (F rows), `Z`/`Z_H`/`Z_R` `<=` half chord-window lengths at `beta`, `E >=` convex-maximum of `e_H(w(delta))`, `e_R(w(beta))` and also `e_R(w(delta))`, all rational side conditions, the FULL windows (eq:phase3 with the all-k form, eq:phase4) and exact equality with every displayed width. Controls: (1/64 rad, 8.29°, H=1) fails the S-independent zone condition `2+5b/2+Z_R > V+E`; (4.4°, 8.20°, H=1) has an empty S-interval; F1 with `S = S_A^-` violates `S <= ell_R(w(beta))`; E1 has max tilt 39.805° (7 squares above 8.28°; float, labelled) so it lies in no excluded domain. Continuum coverage: the checks bound the transcendental quantities over whole enclosures, so every row certifies a whole orientation domain, not samples.
- `/opt/homebrew/bin/python3 chain_example_F1.py` -> `21 pass, 0 fail`; writes `chain_example_F1.json`. Exact rational chain `A T T T T` (T tilt `atan(1400/9951) = 8.0083°`), row F1, `c = 0.8719652` in `W`; polygon-clip chords equal the derived formula at 40 pairs; original grid puts `Q*` on `q_3`, reflected grid puts `Q*` on `q_0` (count 12 < 13); `Q*`'s x-projection misses `V - q_3`. Pointwise illustration (COMPUTED), not a proof.
- `/opt/homebrew/bin/python3 tex_structure_check.py` -> `STRUCTURE OK`. No TeX engine installed; structural check only (balanced environments, braces, `$`, 15 refs all defined, 4 arrays shape-consistent). Unreferenced labels: `cor:four, eq:bounds2, eq:chaincond, eq:fourzones, thm:four` (harmless).

Enclosure directions: lower bounds for `1/w`, `ell_H`, `ell_R` (concave: endpoint minimum), upper bound for `e` (convex: endpoint maximum); `w` enclosed by `[cos_lo(x_hi)+sin_lo(x_lo), cos_hi(x_lo)+sin_hi(x_hi)]`; angles in degrees converted with the pi enclosure. Producer scripts were neither imported nor run.

## Adversarial checks

- Independent of the producer: own derivation first, own kernel, own polygon clipping, constants read from the TeX text.
- Attacks tried and survived: T endpoint of the chain (pins need only end cost `>= 1`); both signs of rotation and tilt 0 (profile even in `u`; open `K` avoids supporting edge lines, Correction 9); lattice-endpoint coincidences (genericity over two lattices, finite exclusion in an open window); multiple hits of one A square (sum counted upward); pinned chord only `> R` on `q_1,q_2` would break the cap-2 step, but `W` uses `Z_H` there (load-bearing, correctly placed); `q_3` alone never contradicts (`3H+2R = 2V-5H <= V`), so the reflection is essential and is applied to the same packing/chain/`Q*`; `Q*` on two lines at once only strengthens the contradiction; enlarging `L` to `V` is monotone in every inequality; FF1-type hidden hypothesis hunt (none found).
- Negative controls: E1 lies outside every excluded domain (max tilt 39.8°); two parameter controls fail the criterion for the stated reasons; oversized spacing fails visibility.
- Vulnerable steps for the other votes: the nine-digit constants' enclosures (third kernel by `rp4-audit-replay`); the reflection identity wording (item 6) — I found it correct.

## Coverage gained and exact remaining gap

If the other votes concur: the orientation domains of rows C1-C12 (`m <= 3`) and F1-F13 (`m <= 4`) are excluded at `L <= V` (exact list in `VERDICTS.md`); corollaries: at most four tilts `> 1/64` rad forces a tilt `> 8.28°`; all `<= 8.20°` forces five tilts `> 4°`; all `<= 8.01°` forces five `> 4.5°`. Mechanism new relative to FF1: adjustable chord length `H` with true wall insets, spacing `S` short enough that every T is visible, and reflected saturation forcing the same `Q*` onto two far-apart lines.

Unchanged: the unrestricted lower bound `4.5625`; G. The theorems say nothing about packings with a tilt `> 8.28°` or with five or more tilts above `delta` (the unique-`Q*` step fails at five T's, as the producer states). The fifteen-core class (`F <= D`) is untouched. Reopening/next: `m >= 5` needs a new mechanism (Team B, conditional); larger `beta` needs a different chord accounting (the S-independent zone condition `2 + 5b/2 + Z_R > V + E` is what fails at 8.29°).

Files: `REPORT.md`, `VERDICTS.md`, `verdicts.json`, `DERIVATION.md`, `own_kernel_check.py` (+ `.json`), `chain_example_F1.py` (+ `.json`), `tex_structure_check.py`.
