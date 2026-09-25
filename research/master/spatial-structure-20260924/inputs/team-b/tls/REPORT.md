# REPORT — TEAM-B-R05-TLS (tight-line slot capacity, session 1; outcome inconclusive)

Provenance: transcribed by the Team B spawner from the final reply of `tls` (relaunch workflow `wf_825ee237-9f2` (queue revisions 13-16, 2026-09-24)); report `.md` writes are blocked for subagents.

**Worker tls (B-20260924-009, session 1): final reply**

**Outcome: inconclusive.** Several new lemmas are proved and a set of exact controls was built. No exact evader was found, so this session gives no obstruction and no new coverage. The stop rule (evaders with τ1 ≤ 14°) did not trigger. The absence of evaders is not evidence that TLS excludes C13, because the float search failed its positive control.

**(a) Gain versus accepted scopes.** No packing class is excluded. Of Team A's C13 results, only CM9, H16-R3, H16W105 and FC1-RANK are admitted. T12-RC (≤ 12°) is a candidate with a SOUND non-author audit, T14 is running, and PIN' only reaches 17.45°. New proved material (claim.json `TEAM-B-R05-TLS`, candidate):
- **Lemma TLS**, proved from H16 Lemmas C and I only, with an exact offset parametrisation of tight quadruples: y_b = A + (b−1)l − s_b with 0 < s1 < s2 < s3 < s4 < T.
- **Events lemma and exact DP.** The TLS test can be decided exactly for any rational or number-field obstacle configuration. Degenerate cases are all handled: touching chords, wall contact, horizontal edges, and two offsets sharing a cell only if the cell is open.
- **Deep-band lemma.** For tilt θ > 0, the chord is > δ exactly when |v| < λ/2, and it equals δ exactly at the endpoint.
- **Window lemma.** When √2 − δ > l − T, every square in any orientation forces a line of capacity ≤ 3 in each direction. The outer margin never binds.
- **One-body control, exact:** w*(V) ∈ (1.030143, 1.030145), w*(U₋) ∈ (1.030207, 1.030209), w*(461300/99853) ∈ (1.078153, 1.078155). This confirms the judges' ≈1.0301. It is not H16-R2, which uses a different mechanism.

**Controls (exact):**
- E1 in its number field and E1V both have minimum capacity exactly 10 in both directions, so TLS is tight on E1.
- All five of Team A's actual 14+2 packings give exactly 14, so TLS is tight on them too.
- Mutation tests pass, and the float and exact evaluators agree (the float side is never pessimistic).

**Evader search (the first main deliverable):**
- Exact family search (dominoes, perpendicular pairs, hole-placed, slivers; three values of L): best loss (4,4).
- All 35 four-square subsets of E1V's tilted squares lose at least 4 in both directions.
- 18 configurations built from E1V pairs plus their mirror images: best 12/12.
- Two float pilots of 1.04·10⁷ evaluations each, with the experiment gate written before any scan. Up to cap 24.5° every sampled quadruple loses ≥ 4 in both directions. Near-misses at 36–45° come out worse under exact checking.
- Exact local refinement (16 starts × 400 evaluations): best (4,4) at V, with the region of losing quadruples at about 1.7% of all offset quadruples.

**Positive controls:**
- **Seven obstacles at V, target loss ≤ 6 (the E1 level, which is known to exist): failed.** Best found was (7,7). E1V's cluster moves from loss (6,6) to (8,9) under a 1.001 scaling. Its sharing line carries two chords of total length 0.846 + 0.827 = 1.673, against the limit 1 + δ = 1.6756.
- **Four obstacles at L = 4.9: passed.** Four exact evaders were confirmed, so the float-to-exact pipeline works when evaders are not thin.

**k = 7:** TLS is tight on E1, so it gives no margin near E1. Among E1V's own subclusters, only the full seven-square cluster is sub-additive in both directions. Passing E1 with ten narrow squares is a control, not k = 7 coverage.

**B-DTL no-go does not transfer.** That no-go concerns universal counts over every tilt profile. TLS takes its unit slots only from the 13 squares of width ≤ w0\* (tight quadruples exist only for w0 < 1.0959), and the four wide squares enter through their actual bodies and chord positions.

**(b) Remaining gap.** The TLS-4 conjecture (four exceptional squares always admit a tight quadruple of capacity ≤ 12 at L ≤ V) would exclude C13. It is unproved, and the search behind it is uncalibrated. TLS uses no coupling between the horizontal and vertical line families.

**(c) Proposed decision.** Continue only with a new queue entry and Team A coordination. Session 2 would be an exact constructive evader search seeded with aligned sharing structures, first calibrated on the seven-obstacle control. It should also locate the evader onset in L, between 4.72 (none found) and 4.9 (exact evaders). If no queue entry is made, stop and classify the route as inconclusive.

**What an adversary should check first:**
1. The window-lemma containment argument.
2. The events lemma's constant-order claim and the implementation that extends gap functions affinely from two sample points (`window_events`).
3. The w_test superset argument (Lemma mono and the C13 corollary).
4. The t_eff reduction of orientations modulo 90°, and the rational tan bounds.

Files are in teams/team-b/runs/20260924-05/tls/:
- TLS.tex (compiles to 10 pages in %TEMP%)
- claim.json
- checkpoint.json
- tls_exact.py
- tls_controls.py
- tls_evader.py
- tls_onebody.py
- tls_families.py
- tls_refine.py
- tls_scan.js
- xcheck_scan.py
- kfield.py
- inputs/ (pinned inputs, checked byte-identical to the committed sources)
- controls/
- scan/
- families/
- nearmiss/

---

# REPORT (worker tls, B-20260924-009 rev 2, session 1)

- **Claim ID / family:** TEAM-B-R05-TLS. B-CM9X grid structure (H16 Lemma C/I/G lineage), the r=3, no-disk case of the line-deficit mechanism (cited, not used).
- **Producer / base:** worker tls, run 20260924-05, branch codex/team-b at 70ad794f (uncommitted; the spawner commits).
- **Status:** candidate (lemmas). Evader question inconclusive. Discovery results are heuristic.
- **Domain:** 4.5 < L < 5, used at L ∈ {461300/99853, U₋ = 4675530093/10⁹, V = 11689/2500}. Closed unit squares, contact allowed, disjoint interiors. Tight quadruples are defined by strict inequalities and windows are open. w0 ∈ [1, √2) with 0 < T = 2A + 3l − L < l. The test value is w_test = 2031/2000, which is < w0\* = cos(1/64) + sin(1/64) < w_design = 2539/2500, all exact.
- **Dependencies:** H16 Lemmas C and I at 370fcae. Inputs pinned: e1v.json (1184c11, sha256 80517f41…), kfield.py (2781838, 00b51ed9…), pack16/*.json (cbf9cf18, five files). All are byte-identical to the committed sources.
- **External sources:** none (no web research used).

## Proof

Full proofs are in TLS.tex sections 3–7.
- **Lemma param:** tight ⇔ offsets satisfy 0 < s1 < … < s4 < T. This uses T < l.
- **Lemma mono:** the tight sets shrink as w0 grows, because A(w) and l(w) decrease.
- **Lemma narrowhit** (H16 G): every square of width ≤ w0 has an open chord of length ≥ 1 on some y_b.
- **Theorem TLS:**
  1. For each square of F, take that chord on its line y_b. It lies in (0, L).
  2. The chord misses every closed obstacle, because R is the closure of its interior and interiors are disjoint.
  3. Chords of different F-squares on the same line are disjoint.
  4. A component σ can hold at most ⌊|σ|⌋ such chords.
- **Lemma events:**
  - On a height interval containing no vertex height, every nonempty chord has affine endpoints.
  - Two chords share at most one point; a longer common segment would have to lie on a horizontal edge, and horizontal edges sit at vertex heights.
  - The order of the chords is therefore constant, and the capacity equals Σ⌊g_i⌋ for affine gap functions g_i ≥ 0.
  - **Proposition DP:** the minimum over tight quadruples is exact and attained, as a DP over cells in which two offsets may share a cell only if it is open.
- **Deep band:** follows from the chord profile 1/c on |v| ≤ (c−s)/2 and (w/2 − |v|)/(sc) beyond. Also λ − (c − s) = 2s(1 − δc) > 0 and λ′ = (c − s)(1 − 2δw) < 0.
- **Lemma W:**
  1. The band B lies in (0, L) and has length ≥ √2 − δ > g.
  2. sup B ≥ φ(w) = w − δ(w² − 1)/2 ≥ 1 > m, and by symmetry inf B ≤ L − 1 < L − m.
  3. So B cannot sit in a margin or inside a gap, and it must meet a window.
- **Corollary onebody:** if O were empty, TLS would give 17 ≤ 16. So O is nonempty, Lemma W gives a quadruple with total ≤ 15, and hence |O| ≥ 2.
- **Direction of implication:** an evader is a relaxation witness, not a packing. An actual C13 packing forces its four wide squares to be an evader.

## Reproduction

The replay list is in TLS.tex section 12. Each command ends with its PASS/DONE line: TLS_EXACT SELFTEST PASS, TLS CONTROLS PASS (with --e1), TLS EVADER CHECK DONE (pack16 14/14), TLS ONEBODY DONE, XCHECK DONE, TLS FAMILIES DONE, TLS REFINE DONE. The Node scans are discovery only, with fixed seeds 20260924–27. The gate was written before each scan; its addenda (pilot 2, method control, positive control, exact refinement) are dated in TLS.tex section 1. A Node code change for N obstacles was checked to give identical output at N = 4. A bug in reducing orientations modulo 90° was fixed and the family search rerun; there was still no evader.

## Adversarial checks

Negative controls: E1 in K and E1V give exactly 10, and the pack16 packings give exactly 14. Vulnerable steps are listed above. The float grid is optimistic (it misses slivers); every evader claim must be exact, and none is made at the target L.

## Coverage and gap

- **Coverage:** none.
- **Obstruction:** none found.
- **Scan finding (discovery only):** at the target L, and up to cap 24.5°, every sampled quadruple of the best configurations loses ≥ 4 in both directions.
- **Evader requirements (structural analysis, not a lemma):** evaders require co-linear sharing with chord sums at 1 + δ and exact alignment, or offset ranges that no increasing offset sequence can hit together. The latter needs tilts ≳ 20° at V, a heuristic that ignores fragmentation losses.
- **Theorem-strength gap:** the TLS-4 conjecture and a coupling between the two directions.
- **Reopening condition:** a calibrated exact constructive search (passing the seven-obstacle E1-level control), or a proved pair-sharing lemma.
