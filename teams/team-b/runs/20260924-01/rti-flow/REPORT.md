# REPORT — TEAM-B-R02-RTIFLOW (strip/flow coupling on the RTI (B2) families)

Provenance: transcribed by the Team B spawner from the final reply of `rti (continued as rti-flow)` (wave-8 workflow `wf_d3ec02fa-87e` (queue revision 8, 2026-09-24)); report `.md` writes are blocked for subagents.

**Final reply (rti-flow, B-20260924-006 rev 1 part 2 with the rev-8 notes; TEAM-B-R02-RTIFLOW is a candidate awaiting a non-author audit)**

I resumed from the checkpoint and reran everything with the final code. No git mutations. `RTI_FLOW.tex` has no placeholders left and compiles to 8 pages in `%TEMP%\tb_tex_rtiflow`.

**Proved exclusion (exact).** Take any of the six (B2) families of RTI at commit 2781838 (rays H1–H4 and family A at E1/E1p), with C(τ) = BASE + τv and L(τ) = U − τ. For every τ in (0, τ0] and every L' ≤ L(τ):
- **(S0)** At most 7 axis-parallel unit squares fit beside the seven squares of C(τ).
- **(S1)** No packing of 17 exists that consists of C(τ) plus ten squares of tilt ≤ 2τ. The max flow is 8 on H3, H4 and A, and 9 on H1 and H2.
- **(S2)** No such packing exists if the seven squares are within ρ = τ/4 of C(τ) and the other ten have tilt ≤ τ. The flow is again 8 or 9.
- **How it is certified:** exact affine jets over K, split at exact roots. There are 1 to 17 pieces per family and mode, both open intervals and exact points. Each is certified with a min cut equal to the max flow. The partition of (0, τ0] is checked when the pieces are produced and again from the serialised end points.

**Rev-8 point (i) versus (ii).** The whole gain comes from centre erosion plus strip capacity (i). The flow coupling (ii) adds nothing:
- In every piece of every family and mode, the flow equals the smaller strip sum, which is the vertical one: 7 (S0) or 8/9 (S1, S2).
- A float scan of 24×24 phase pairs (18 runs, discovery only) found no phase pair with a coupling gain.
- The whole-container line counts stay ≥ 10 in every mode at τ0; for S0 they equal RTI's certified values.

**Exact survivors (the tilt/radius loss).**
- **C4:** for every family and every τ, ten cores fit at side 64/65, and also at side 1 against ER6's 15/16 inner squares. ER6-scale bounds cannot see these families.
- **C8:** wall-anchored E1-centred cores of side 1 − kτ fit on the whole interval for k = 6 (H2), 12 (H1, A), 32 (H3) and 48 (H4).
- So the tolerated tilt lies between 2τ (proved exclusion) and 6τ–48τ (proved survivors). It is of order U − L; the exact threshold is not determined.

**Controls.** All pass:
- E1 and E1p at τ = 0 give flow 10 at 16 phases, as E1R and E1V at V do. E1 is not excluded, since every domain needs L' < U.
- Deleting one obstacle, enlarging the container, or checking nine phases at τ0 never lowers the flow.
- Disabling the relevance filter (H4, S0) gives the same values with different piece boundaries.
- The self-tests pass.

**Where the squares are lost.** E1's axis squares 1, 10, 14 and 15 sit at isolated centre points, and 2/6 and 11/16 sit on unit intervals. In every family the right column loses two squares. The rays also lose square 10; H1 and A lose square 15.

**Remaining gap.** (a) The tilt/radius loss above: tilted near-axis squares would have to be treated exactly at scale U − L, not through cores. (b) The free-pose complement: the 22-parameter seven-square neighbourhood of E1 with free axis tilts is not covered. (c) The global obligation G is unchanged. No neighbourhood of E1 is excluded.

**Attack first.**
1. `Lemma sweep`: is the critical-height set complete, and is the relevance filter sound?
2. The jet and subdivision logic: `Jet.sign`, the handling of open right ends, and the `ksign` bracket truncation.
3. The octagon half-widths for the shrunk obstacles in S2.
4. Whether `families.py` reproduces RTI's family A and E1p exactly.

**Changes to earlier files.** I moved my own interrupted logs to `logs/earlier/`, and removed a dead function from `controls.py` before its final run.

Files are in teams/team-b/runs/20260924-01/rti-flow/:
- RTI_FLOW.tex
- claim.json
- checkpoint.json
- flowgeo.py
- families.py
- flow_cert.py
- summarize.py
- controls.py
- linecount.py
- selftest.py
- discover.py
- logs/ (flow_cert_*.json/.txt, summary, controls, linecount, selftest, discover_*)

---

# REPORT (full text; I did not write REPORT.md)

## Claim or experiment
- **Claim ID / family:** TEAM-B-R02-RTIFLOW. It applies the master's centre-region strip and flow bound (NEW_ROUTES.tex) to the (B2) survivors of TEAM-B-R02-RTI.
- **Producer and base:** Team B worker rti (continued as rti-flow), branch codex/team-b. The inputs are RTI at 2781838 (kfield.py sha256 00b51ed9…, fo_rays.json sha256 f8f997d6…) and NEW_ROUTES.tex at origin/main 14a1856. The ER6 audit (SOUND) is at WIP snapshot b80738a.
- **Status:** candidate. The exact computation is replayed; the non-author audit is pending.
- **Domain:** six one-parameter families of seven-square configurations with L(τ) = U − τ and τ in (0, τ0].
  - τ0 is 2⁻¹² for H1 and H2, 2⁻¹³ for H3 and H4, and 2⁻¹⁰ for A@E1 and A@E1p.
  - The families are completed by axis-parallel squares (S0) or by squares of tilt ≤ 2τ (S1).
  - S2 is a tube: the seven squares are within τ/4 of C(τ), rotations included, and the ten others have tilt ≤ τ.
  - Squares are closed, interiors are pairwise disjoint, and contact is allowed.
  - This is not all packings and not a neighbourhood of E1.
- **Statement:** as (S0)–(S2) above, with the values of Table 1 of the tex.

## Proof or certified construction
- **Lemmas used:**
  - Lemma core: tilt ≤ t and b ≤ 1/(1+t) imply the core is contained in the square.
  - Lemma inner (ER6): with a = 1 − 8ρ the inner square is contained.
  - Lemma centres: the centre set is E_b = [b/2, L − b/2]² minus the open octagons. The octagon half-widths are (aw+b)/2 in the axis directions and (a+bw)/2 in the frame directions.
  - Theorem flow: strip capacities ν_b(Y_k) with greedy optimality, cell edges of capacity one, and N ≤ maxflow ≤ min of the two strip sums.
- **Lemma sweep:** the projection is exact. It is constant between critical heights: vertex heights, boundary points on the strip lines, and common boundary points of two octagons.
- **Jets:** every decision is the sign of an affine function of σ. That sign is taken at 0⁺ and asserted at the right end; on a sign change the piece is split at the exact root in K, with the point piece evaluated exactly.
- **How the flow excludes packings:**
  - S0: the placed squares are their own cores, so N ≤ 7.
  - S1: the ten cores of side 1 − 2τ inherit disjointness and give 10 ≤ flow ≤ 9, a contradiction.
  - S2: the inner obstacles of side 1 − 2τ with cores of side 1 − τ give the same contradiction.

## Reproduction
- **Certificates:**
  - `python flow_cert.py F` for F in H4, H3, H2, H1, A@E1, A@E1p prints `FLOW CERT: PASS` (588, 470, 26, 23, 618 and 753 s).
  - `--modes=S0 --allrel` on H4 prints PASS (273 s).
- **Checks:**
  - `summarize.py` prints `SUMMARY: PASS`.
  - `controls.py` prints `CONTROLS: PASS` (167 s).
  - `linecount.py` prints `LINECOUNT: DONE` (11 s).
  - `selftest.py` prints `SELFTEST: PASS` (126 s).
- **Arithmetic:** exact over K and Q. The `ksign` fast path uses a mean-value enclosure on a bracket inside [3/8, 1/2]; otherwise kfield's own routine decides.
- **Float runs (discovery only, not certificates):** `discover.py phases` and `discover.py grid`.

## Adversarial checks
- **Negative controls:** C1–C3 give 10 on E1, E1p, E1R and E1V.
- **Mutations:** C5 (deleting an obstacle gives 7 to 10; enlarging L by 1/100 gives 10) and C6 (seven at nine phases).
- **Survivors:** C4 at 64/65 and 15/16. C8 at k = 6, 12, 32, 48. C7 at the single point τ0: the flow reaches 10 at k = 3, 4, 12, 16.
- **Relevance cross-check:** H4 without the filter gives 11 pieces and the same values.
- **Self-tests:**
  - T1 has no mismatch on 3000 K elements.
  - T2: 75329 free grid centres all inside Y, and 287 witnesses all free.
  - T3: the flow is never below greedy placements.
  - T4 compares 12 jet families exactly against direct computation.
- **Float sanity grid:** at τ0, 0 of 34466 (H4) and 34374 (A@E1) free centres lie outside the exact Y.
- **Vulnerable steps:** the same as "Attack first" above.

## Coverage gained and exact remaining gap
- **Gained:** the RTI (B2) witnesses, which block TI/RTI levels H0–H4, are excluded for every τ by a necessary condition that needs no hypothesis (7, 8 or 9 is less than 10). The mechanism is erosion plus strip capacity; the flow coupling adds nothing.
- **Not gained:**
  - No neighbourhood of E1 is excluded, because the tolerated tilt is only of order U − L.
  - The free-pose complement is open.
  - Obligation G is unchanged.
- **Reopening criterion:** exact treatment of tilted near-axis squares at scale U − L, or persistence of E1's degenerate centre components combined with H6's first-order certificate plus a remainder bound. Both are unclaimed.
