# audit46198: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's own REPORT.txt is the primary report. This file is the spawner's verbatim materialization of the worker's structured output from the workflow journal (run wf_67903bd6-e63).

## Summary

audit46198: non-author analytic audit of the 4.6198 candidate (EXT46198, RR-081)
(Text fallback: the harness refused the REPORT.md write. The same content is in REPORT.txt.)

Worker: audit46198, Team A run 20260925-08, queue A-20260925-023 rev 1. I am a NON-AUTHOR.
Object: research/master/global-geometry-20260925/ at main a0672b0, read with git show.
Certificate: candidate_46198.json, sha256 55bd4599...0056. The local copy in ../replay46198/inputs/ is byte-identical to the blob; sha verified.

DEPENDENCIES (status from control/claims.json at a0672b0)
- EXT46198: master-proof-audit-pending. This is the object of the audit.
- EXT461: accepted-master-audited. Background only, not rerun. It supplies:
  - the charge framework, weights and triples;
  - the 7853-row catalogue;
  - the admitted scanner body (b145b1eb);
  - the admitted independent kernel indep_sweep.py (46da3547).
- WP147: accepted-master-audited. Weaker, not used.
- CLEARANCE-TRANSFER: master-proof-audit-pending. Not a dependency of EXT46198, not used.

SOURCES
- Master files at a0672b0, including the frozen global_gate outputs.
- EXT461 base certificate (sha 0288aaac) and the audited reconstructed scanner (b145b1eb). Both read-only, from the EXT461 acquisition scratch directory that WORKER_RULES authorises (run 20260924-03 amendment).
- EXT461 per-row records: progress-review-20260924/records/ext461-full{A,B}.jsonl.gz.
- I imported no producer code. My checkers are audit_checks.py and monotone_check.py.
- Disclosure: I ran the frozen JS scanner and the audited JS scanner on scratch copies, single rows only. These were interface probes, not evidence.

CLAIM UNDER AUDIT
For all L <= 23099/5000, no admissible packing of 17 unit squares exists in [0,L]^2. Hence s_17 > 23099/5000.
Conventions: closed containment, disjoint interiors, boundary contact allowed, arbitrary rotations.
Proof route:
1. Scale by A = 99853/100000: 17 side-A parents in the closed container of side L' = A*23099/5000.
2. D4-reduce each parent's orientation to [0, pi/4]; it lies in some row interval I_j, with the centre in [-H_j, H_j]^2.
3. A closed core K_j lies strictly inside the parent and has charge >= Gamma.
4. The cores are disjoint, so 17*Gamma <= M, contradicting 17*Gamma > M.

ITEM VERDICTS

1. Translation: SOUND (exact).
   - All 1134 orbits map to (10x+4447, 10y+4447, w).
   - threshold_orbits (253 orbits / 2008 triples), the 7853 entries, A, weight_denominator and budget are identical to EXT461.
   - N_new = 4613008894 = 10*461300000 + 8894. The shift 4447/10^9 = (L' - 4613/1000)/2.
   - With the scanner's expansion convention (line 16, per-orbit D4 images sorted by (X,Y)), new site i = 10*old site i + 4447 for all 8988 indices. The map is increasing and commutes with the reflections, so index order and triple indices are preserved.
   - Checked directly: site set, weights and weighted triple multiset are invariant under all 8 D4 elements about the NEW centre.
   - Triples have distinct in-range indices; all weights are nonnegative integers.

2. Scaling: SOUND.
   - L' = 2306504447/500000000 = A*23099/5000, and L'/A equals the bound field.
   - s <= 23099/5000 implies [0,As]^2 lies inside [0,L']^2.
   - Gain over EXT461: 4447/499265000.
   - Frozen outputs record parent_side = 99853/100000 = c.A.

3. Orientation coverage: SOUND (exact).
   - a_0 = 0 and a_k = b_{k-1} exactly.
   - Last b = 207107/500000 with (b+1)^2 - 2 = 309449/250000000000 > 0, so the irrational end pi/4 lies strictly inside the last row.
   - Every row has width < pi/4.
   - D4 maps any orientation mod pi/2 into [0, pi/4].

4. Strict containment: SOUND (exact, all rows).
   - Core and parent are concentric, so the test does not depend on L.
   - Using the TeX f_t lemma with endpoint maxima: B*max f < A for every row.
   - Minimum half-clearance is exactly 1/(2*10^12), at row 7843.

5. Legal-centre domain: SOUND.
   - A parent is contained iff |p| <= L'/2 - (A/2)w(phi), with w = cos + sin.
   - w'' = -w < 0 on [0, pi/2] and every b < 1, so the minimum is attained at an endpoint.
   - H_j is therefore >= every legal half-width: the scanned square is a superset of the legal centres (safe direction). Line 14 takes the minimum of both endpoints.
   - Exact: H_new = H_old + 4447/10^9 > 0 for every row.
   - Monotone check: the centred charge is unchanged and the domain only grows, so new row minimum <= old row minimum is necessary. Zero violations over 7853 rows. 154 rows decreased, so the scan genuinely visited the new strip. The global minimum is 1000020517 at row 6237.

6. Generic cell to closed domain: SOUND.
   - The charge is a nonnegative combination of indicators of closed boxes and closed unions of pair boxes. It is therefore upper semicontinuous and constant on open cells.
   - ab+ad+bd-2abd equals [>=2 of 3] pointwise, and skipping degenerate boxes changes no open cell.
   - The primary scanner queries every open cell meeting the bounding box of D cut by each closed slab (V_lo convex with kink at vertex, V_hi concave with kink at -vertex).
   - Every point of closed D, including event lines and the boundary of D, is in the closure of a queried cell. So the charge there is >= the row minimum.
   - Documentation gap (non-blocking): the TeX certificate section lacks this lemma and the concavity lemma.

7. Mass count: SOUND.
   - The cores are closed subsets of interior-disjoint open parents, so they are disjoint.
   - Each site is charged at most once. A triple charged by two disjoint cores would need 4 <= 3.
   - All weights are >= 0.
   - M recomputed = 16998427356.
   - 17*1000020517 - M = 1921433; 17*999907492 - M = 8.

8. Endpoint and compactness: SOUND.
   - The exclusion holds at L' itself.
   - Compactness (limits of separating lines) gives attainment, so s_17 > 23099/5000 strictly.
   - E1 at U = 4.67553 is not excluded.

9. Scanner interface: REPAIRABLE.
   The diff against the audited b145b1eb:
   - Only line 1 (comment), line 10 (L from c.L) and lines 35-36 (row records, progress, break, complete) change.
   - Lines 11-34 are identical. LONG = 4613008894 is exact.
   - PASS implies every requested row was evaluated and is >= c.minimum_units.
   Defects:
   - 9a: --A is not cross-checked with c.A.
     - Its default 99974999999/10^11 > A gives a smaller domain, which is unsafe. Demonstrated: row 2474 without --A returns PASS 1002070341, but the correct value is 1000029055.
     - check_global_candidate.py lines 36-42 never assert parent_side == c.A.
     - Repair: add the assert, or read A from the certificate.
     - Verified directly: both frozen outputs have parent_side 99853/100000, and the run.json commands pass --A 99853/100000.
   - 9b: the L parser ignores extra '/' components and does not reject LN <= 0.
   - 9c: complete can be true on a REFUSED run.
   - 9d: 17*Gamma > M and bound = L/A are checked only externally.
   - Interface probe (informative only): both scanners agree on the old certificate.

10. Independent kernel on the NEW domain: SOUND.
    - load_cert: D l.66, L l.67, A l.68, N = L*D l.70-72, D4 about N l.77 and 92-94, 17*Gamma > M l.99, bound = L/A l.100.
    - row_params: H = L/2 - r, l.105-113.
    - check_row: l.210; centring 2x-N l.236; domain G = H*M*R l.219.
    - direct_charge: l.472-473.
    - No hard-coded constants.
    - Row 1948 gives 1000287556 on the new domain versus 1002030209 on the old.
    - Caveat: check_row does not compare against Gamma, so reconcile46198 must require each row >= 999907492, or equality with the primary minima. Output files must be fresh.

REPLAY
- Command: `/opt/homebrew/bin/python3 teams/team-a/runs/20260925-08/audit46198/audit_checks.py <scratch>/ext461/repo/global-certificate.json`. Expected output: AUDIT_CHECKS_PASS.
- `monotone_check.py <dir>` prints MONOTONE_PASS.
- Total CPU is well under 1 minute.

REMAINING GAP
- The full independent replay (replay46198) and its reconciliation are pending.
- I did not re-audit the geometric body of the scanner; it is inherited from the admitted EXT461 audit.
- The frozen outputs do not hash the scanner.

RELEVANCE
- Validity stage: EXT46198 is master-proof-audit-pending. This audit finds no blocking analytic defect: items 1-8 and 10 are SOUND, item 9 is REPAIRABLE.
- Gain against ACCEPTED scopes: if admitted, the bound moves from 461300/99853 to 23099/5000, a gain of 4447/499265000 (about 8.9e-6). Before admission the gain is 0.
- Remaining gap: (23099/5000, U], about 0.0557. This says nothing about G.
- Proposed decision: admit after
  - a complete replay46198;
  - reconcile46198 finds every row >= 999907492 and matching the primary minima;
  - the 9a assert is added, or this manual check is recorded;
  - the TeX lemmas are added.
- Category: conditional Schrankenfortschritt (small), not a Durchbruch.

## Verdicts

### 1 integer point translation, D4 index invariance, triple indices: **SOUND**

Exact: every orbit maps to (10x+4447,10y+4447,w). Triples, rows, A and budget are identical to EXT461. With the scanner's expansion convention, new site i = 10*old site i + 4447 for all 8988 indices. The weighted site and triple system is D4-invariant about the new centre (all 8 elements checked).

Evidence: audit46198/audit_checks.py, audit46198/audit_checks.out.json

### 2 A and L scaling: **SOUND**

L' = 2306504447/500000000 = A*23099/5000, and L'/A equals the bound field. A unit packing with s <= 23099/5000 scales into [0,L']^2. Gain is 4447/499265000. The frozen outputs record parent_side 99853/100000.

Evidence: audit46198/audit_checks.out.json

### 3 closed orientation coverage: **SOUND**

a_0 = 0 and a_k = b_{k-1} exactly. Last b = 207107/500000 with (b+1)^2 - 2 = 309449/2.5e11 > 0, so pi/4 lies strictly inside. All widths are < pi/4, and the D4 reduction maps into [0, pi/4].

Evidence: audit46198/audit_checks.out.json

### 4 strict core containment: **SOUND**

Core and parent are concentric, so the test does not depend on L. B*max(f_t(a), f_t(b)) < A for all 7853 rows. The minimum half-clearance is exactly 1/(2e12), at row 7843.

Evidence: audit46198/audit_checks.out.json

### 5 legal-centre domain direction: **SOUND**

w = cos + sin is concave on [0, pi/2], so the endpoint minimum gives H_j >= every legal half-width: a superset, the safe direction. Exactly, H_new = H_old + 4447/1e9 for every row. Monotone check: 0 rows with new min > old min, and 154 rows decreased.

Evidence: audit46198/monotone_check.py, audit46198/monotone_check.out.txt

### 6 generic cell to closed domain: **SOUND**

The logical charge is USC (nonnegative indicators of closed sets). The signed form equals it pointwise. Every point of closed D lies in the closure of a queried open cell (primary: bounding box per closed slab; kernel: outward floor/ceil).

Repair or gap: Documentation only: add the USC and concavity lemmas to RESEARCH_THEOREMS.tex.

### 7 two-of-three mass count: **SOUND**

Disjoint closed cores charge each site and each triple at most once, and all weights are >= 0. M = 16998427356 recomputed. 17*1000020517 - M = 1921433 and 17*999907492 - M = 8.

Evidence: audit46198/audit_checks.out.json

### 8 endpoint exclusion and compactness: **SOUND**

The exclusion holds at L' (everything is closed). Compactness with limits of separating lines gives attainment, so s_17 > 23099/5000 strictly. E1 at U is not excluded.

### 9 scanner container-constant interface: **REPAIRABLE**

The diff against the audited b145b1eb changes only line 1, line 10 (L from c.L, exact) and lines 35-36 (reporting, break). The geometric body (lines 11-34) is identical. Defect 9a: --A is not cross-checked with c.A, and its default is larger, which shrinks the domain unsafely. Demonstrated on row 2474: PASS 1002070341 against the correct 1000029055. check_global_candidate.py never asserts parent_side. 9b: the L parser is lax. 9c: complete can be true on REFUSED. 9d: external checks only.

Repair or gap: Assert r['parent_side'] == c['A'], or read A from the certificate. Require L = p/q with p, q > 0. The frozen outputs were verified manually: parent_side 99853/100000 in both ranges.

Evidence: audit46198/REPORT.txt

### 10 indep_sweep.py accepts new L and D: **SOUND**

L, D and A are read from the certificate (l.66-72). H = L/2 - r (l.111-112). Sites are centred by 2x-N (l.236); the domain is G = H*M*R (l.219). There are no hard-coded constants. Row 1948 gives the new-domain value.

Repair or gap: check_row does not compare against Gamma. reconcile46198 must require each row >= 999907492, or equality with the primary minima, using fresh output.

## Overall

No blocking analytic defect. Items 1-8 and 10 are SOUND and item 9 is REPAIRABLE (interface hardening, with the load-bearing instance verified). Admission of EXT46198 remains conditional on the complete independent replay and its reconciliation.

## Excluded domains if sound

If admitted, every admissible packing of 17 unit squares with container side L <= 23099/5000 is excluded, with arbitrary rotations and boundary contact allowed. That gives s_17 > 23099/5000.

## Adversary should attack

Three things. First, the inherited geometric body of the scanner (b145b1eb lines 11-34): the Float64 segment tree and the slab/bounding-box query. Second, the missing parent_side assertion in check_global_candidate.py (9a). Third, the per-row Gamma comparison, which reconcile46198 must perform itself.

## Files written

- audit46198/REPORT.txt
- audit46198/audit_checks.py
- audit46198/audit_checks.out.json
- audit46198/monotone_check.py
- audit46198/monotone_check.out.txt
- audit46198/verdicts.json
