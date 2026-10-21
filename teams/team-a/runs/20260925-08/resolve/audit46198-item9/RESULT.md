# Resolver audit46198-item9: materialized result (spawner)

Resolution: **repair**. Severity for admission: **cosmetic**.

This is the spawner's verbatim materialization of the resolver's structured output (workflow wf_9afc7ac7-b14).

```
RESOLUTION: audit46198 item 9 (scanner container-constant interface)
Resolver: Team A run 20260925-08, resolve/audit46198-item9. I am not audit46198 and not the master author.

REGISTRY STATUS (control/claims.json at a0672b0)
- EXT46198: master-proof-audit-pending. This is the object.
- EXT461: accepted-master-audited. It supplies scanner body b145b1eb and kernel 46da3547.
- WP147: accepted-master-audited. Not used.
- CLEARANCE-TRANSFER: master-proof-audit-pending. Not used.

INPUTS
- inputs/ holds byte copies made with git show a0672b0:research/master/global-geometry-20260925/<file>.
- Hashes: scanner 78b6322d, certificate 55bd4599.

RESOLUTION: repair (confirms REPAIRABLE). SEVERITY FOR ADMISSION: cosmetic. The load-bearing frozen evidence is unaffected.

1. Facts verified directly (check_item9.py, exact Fractions -> ITEM9_CHECKS_PASS)
(a) Diff against b145b1eb.
    - Only three things change: line 1 is added, line 10 now takes L from c.L exactly, and lines 35-36 change.
    - Line 7, with its --A default 99974999999/10^11, is byte-identical to the audited scanner.
    - So 9a is INHERITED, not introduced. Neither version reads c.A.
(b) Static data flow in the frozen scanner.
    - ASTR occurs 3 times: its definition, A=F(ASTR), and parent_side:ASTR.
    - A is used once, in rr=A.mul(m).div(TWO).
    - Hence parent_side is exactly the rational that fixed the scanned domain.
(c) Frozen instance.
    - Both range outputs have parent_side '99853/100000' = c.A.
    - Both .run.json commands and RUN.json pass --A 99853/100000 and --expected-sha 55bd4599.
    - Ranges are 0-3926 and 3926-7853. Exit codes are 0; no timeout.
    - Status PASS; complete; range = requested.
    - Rows run contiguously from 0 to 7852. Every row is >= 999907492, and escape_rows is empty.
    - Gamma = 1000020517 and 17*Gamma - M = 1921433.
(d) Certificate.
    - L = 2306504447/500000000, A = 99853/100000 and bound = 23099/5000 are strict p/q with p, q > 0.
    - L = A*bound exactly. LONG = 4613008894 < 2^53.
    - 17*999907492 - M = 8.
(e) Proof of domain monotonicity.
    - H_j(A') = L'/2 - (A'/2)*min(w(a), w(b)), with min w > 0, so H_j strictly decreases in A'.
    - A' > A is unsafe; A' <= A is safe.
    - Exact check, all 7853 rows: H_j(default) < H_j(c.A), and H_j(c.A) > 0.
    - The frozen runs used A' = A.
(f) Cross-guard. The 7 independent-kernel rows in GLOBAL_CANDIDATE_CHECKS use A from the certificate. All 7 equal the frozen rows, including row 2474.
(g) Probes (informative; about 5 CPU-s).
    - Frozen scanner, row 2474, no --A: PASS 1002070341. This reproduces the auditor's demonstration.
    - Same row with the correct A: 1000029055, equal to the frozen value.
    - L '2306504447/500000000/7' silently PASSes. This confirms 9b.

2. Sub-defects
- 9a: a real interface counterexample. It is not a counterexample to EXT46198 (see 1c).
- 9b: real, but the frozen L is well-formed.
- 9c: complete=true can occur only with status REFUSED and exit code 1.
  - The frozen outputs are PASS, and the gate (l.37) requires PASS.
  - PASS means no break, so every requested row was evaluated.
- 9d: enforced externally, by check_global_candidate.py l.23 and l.48, and again in 1d.

3. Repair (scratch copies only)
R1. scan_bounded_L.repaired.js (sha 424e156b), from make_repaired_scanner.py. It changes lines 7, 10 and 36 only:
    - there is no --A default, and A := c.A;
    - an optional --A must be strict p/q and equal to c.A;
    - L, A and bound must be strict p/q with p, q > 0;
    - it requires L = A*bound and 17*minimum_units > budget;
    - complete := (no bad rows) AND (full range evaluated).
R2. Gate addendum after check_global_candidate.py l.36:
    - assert F(r['parent_side']) == F(c['A']), plus the strict form;
    - check_item9.py implements this and passes on the frozen outputs.

Sufficiency of the repair.
- Under R1, every PASS uses H_j(c.A), with an exact L = A*bound and 17*threshold > M.
- The geometric body (lines 11-34) is byte-identical to the audited one.
- Under R2, any output with parent_side != c.A is refused. That includes every A' > A, the only unsafe direction.
- The repaired scanner reproduces the frozen rows 2474 (1000029055) and 6237 (1000020517).
- It refuses the default A and 4 malformed L strings.

4. Replay (in resolve/audit46198-item9)
    /opt/homebrew/bin/python3 check_item9.py -> ITEM9_CHECKS_PASS
    /opt/homebrew/bin/python3 make_repaired_scanner.py
    sh probe.sh > probe.out.txt 2>&1   (node v26.0.0)

5. Remaining gap
- The frozen outputs name the scanner by path, with no hash.
  - So "the file that ran = 78b6322d" is an execution-provenance assumption.
  - It is supported by the 7-row independent agreement, including row 2474.
  - It is removed only by the pending replay46198 and reconcile46198.
- Lines 11-34 are not re-audited here; they are inherited from the EXT461 audit.
- R1 and R2 are proposals for master.

RELEVANCE
- Validity stage: EXT46198 remains master-proof-audit-pending.
  - Item 9 is resolved by repair.
  - It does not affect the frozen load-bearing evidence: parent_side = c.A = 99853/100000 in both ranges and commands, verified exactly.
- Exact gain against ACCEPTED scopes: none from this resolution.
  - If EXT46198 is admitted, 461300/99853 (EXT461, accepted-master-audited) becomes 23099/5000, a gain of 4447/499265000.
- Remaining gap: replay46198 and reconcile46198 are pending. The interval (23099/5000, U] remains open, and E1 at U is untouched.
- Proposed decision:
  - Do not block admission on item 9; classify it as cosmetic interface hardening.
  - Adopt R2 in the gate and R1 in any reused scanner, or record check_item9.py as the gate addendum.
  - Admission still waits on replay46198 and reconcile46198.
```
