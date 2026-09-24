<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — ext461-code (inspection before execution)

## Summary

I read every file that runs in the EXT461 replay before anything executed. None of the external code was run: I executed only my own stdlib scripts, `node --version` and a one-line check of the venv's module search path.

- **Pins hold.** The external repo is at a499e2c7 with a clean tree and no caches. All 81 files match their manifest hashes and MANIFEST.json matches `git show` of the pin. I rebuilt the adapted JS checker myself from the pinned upstream file plus the 122 byte edits; it matches the expected hash b145b1eb and I read all of it.
- **Network.** There is exactly one download, at prepare_secondary.py:33-35. Both `verify.py` and `replay_secondary_parallel.py` would trigger it unless `prepare_secondary.py --source <local file>` has already run against the same copy. The plan runs it first and adds two tested barriers: a sandbox that blocks outbound connections and a proxy setting that points every download at a closed local port.
- **Code-level soundness.** Both engines are exact: the largest weight sum is below 2^35, so 64-bit and floating integer arithmetic cannot round or overflow. Event ordering, the closed/open conventions (boundary points are covered by an upper-semicontinuity argument), the range-minimum structure, index bounds and the PASS logic are all correct. A PASS needs all 7853 intervals to finish in both engines, and a cached or partial result cannot be reported as success.
- **Not independent everywhere.** The JS engine checks none of the certificate's premises; only the Python side does. My own `cert_facts.py` reproduces the structural premises and the strict-containment margin of exactly 1/10^12.

**Approved = true**, with these conditions: use `ext461_replay_plan.sh` in a new directory under `runs/ext461-replay/`, keep `--jobs 1`, never use Python's `-O`, and count the replay only if every step exits 0 and the postflight check passes. With `--jobs 1` the run should take about 16 minutes or more.

## Report

# ext461-code: pre-execution code inspection of EXT461 (task A-20260924-010, run 20260924-03)

- Claim ID / approach family: EXT461 = external claim s_17 > 461300/99853 = 4.61979109..., from
  Kleddamag/17-squares-certified-bound v1.0.0 (weighted point / two-of-three covering with strict cores,
  Mira / Guzhou R038 / J. Levy lineage). This worker did code inspection and wrote the replay plan only.
- Producer and immutable base commit: external commit a499e2c739ce7853fa04c8bcdc85caf1c2b01b37 (tag v1.0.0, MIT);
  certificate global-certificate.json sha256 0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec;
  upstream JS Guzhou0806/n17-square-packing@32edfd3da78bf80a309398f552b3b602b9c45d6c
  certificates/R038/src/exact_parent_side_scan.js sha256 63e858e28c4dee40f5763a832e1cfdf1f1fce3a1e5c632d087525bf1ee20ed14 (5594 B);
  reconstructed secondary checker sha256 b145b1ebbb2d3a0dccba62ee7b5ed64403bf0542ce5e8ee87113977df917faa4 (6505 B).
  Our worktree base: c5e9ba0 (queue revision 7).
- Status: CODE INSPECTION COMPLETE. Offline replay plan: approved = true, under the conditions in section 4.
  This worker executed NO EXT461 code. It ran only its own stdlib scripts, `node --version`, and a sys.path probe
  of the venv interpreter.
- Reading depth (SOURCE_POLICY c5e9ba0): every executable file on the replay path was read in full, and so were
  PROOF.md, README.md and VERIFICATION.md. Evidence JSON was read selectively. Evidence level reached: "our partial
  checks" (code-level derivations plus our own stdlib checks). This is NOT a replay and NOT an acceptance.
- Scope: exactly the pinned bytes above, run with the acquired venv (CPython 3.12.13 from uv; numpy 2.3.5,
  numba 0.67.0, llvmlite 0.49.0) and the local Node v26.0.0 (Cellar binary sha256 08dad0581f00a0cab...c164).
  The release recorded Python 3.12.14 and Node 25.6.1.
- Dependencies: none of our project's claims. EXT461's analytic chain (PROOF.md) belongs to ext461-analytic.
- The harness refused REPORT.md, so this REPORT.txt is the report.

## 0. Integrity of what was inspected (own checks)

- External HEAD = a499e2c7 (git log). The working tree is clean, including ignored files: no .cache/,
  __pycache__/ or .replay-runs/ exist.
- MANIFEST.json sha256 0b200b9ea5ae55cb4be66e06868919e650179c528911f414213959c22d719eb7 equals
  `git show a499e2c7:MANIFEST.json`. All 81 manifest entries match in size and sha256 (own code, not
  check_integrity.py), and nothing on disk is missing from the manifest except MANIFEST.json itself.
- audits/audit_controls.py is byte-identical to independent_controls.py.
- Venv: include-system-site-packages = false. Its site-packages contain exactly numpy, numba, llvmlite and pip,
  with no .pth or sitecustomize. The base uv interpreter has 99 packages, including PyYAML; the probe confirms
  they are NOT on the venv's sys.path and yaml is not importable.
- The secondary checker was reconstructed from the upstream file plus secondary-adaptation.json (122 ordered byte
  edits) with OUR code. Its sha256 equals RESULT_SHA, and all 35 lines were read.

## 1. Safety inventory (brief item 1)

NETWORK. There is exactly one call site: prepare_secondary.py:33-35 `urllib.request.urlopen(SOURCE_URL, timeout=60)`.
- It runs only inside `ensure_secondary(source=None)`, and only when ROOT/.cache/secondary_mixed_scan.js is absent.
- If the file exists, :24-27 either returns it (sha == RESULT_SHA) or raises (mismatch). Neither branch downloads.
- Callers without a source: verify.py:29 and replay_secondary_parallel.py:8. Caller with a source:
  prepare_secondary.py:68, via --source.
- No other file opens a URL or socket. The Python files import only stdlib, numpy or numba; the JS requires only
  fs and crypto.
- CONFIRMED: if `prepare_secondary.py --source <pinned local file>` runs first against the SAME ROOT, the later
  calls return at :27 and no path reaches :34.
- The plan adds two independent barriers, both tested on harmless commands only:
  (a) sandbox-exec with `(deny network-outbound (remote ip "*:*"))` (connect gives EPERM, even to localhost);
  (b) a proxy tripwire: every proxy variable points to the closed port 127.0.0.1:9, and urllib fails with
      "Connection refused".

SUBPROCESSES (none use a shell).
- verify.py:34-45 runs `[sys.executable, replay_parallel.py ...]` and `[sys.executable, replay_secondary_parallel.py ...]`
  in 2 threads, with env = os.environ plus OPENBLAS_NUM_THREADS=OMP_NUM_THREADS=1 (:32).
- replay_parallel.py:15 starts a multiprocessing 'spawn' Pool. Its children start with `python -c` and CWD first on
  the bootstrap sys.path.
- replay_secondary_parallel.py:11 runs `['node', scanner, ...]`, with `node` resolved through PATH.

FILE WRITES.
- verify.py:30,40,67: the --output directory, which must not exist (:19; mkdir without exist_ok).
- replay_parallel.py:21: --output. replay_secondary_parallel.py:8,11,16: --output-dir (exist_ok=False).
- independent_controls.py:138: --output.
- These write INSIDE THE RELEASE TREE:
  - prepare_secondary.py:52-57 writes ROOT/.cache (mkstemp plus os.replace);
  - audits/audit_candidate_schema.py:41 overwrites the manifest-tracked audits/average4-global-schema-independent-audit.json;
  - CPython writes ROOT/__pycache__ unless PYTHONDONTWRITEBYTECODE is set.
- numba @njit has no cache=True, so it writes nothing to disk. check_integrity.py and verify_upper.py write nothing.

ENVIRONMENT DEPENDENCIES.
- sys.executable, and `node` through PATH.
- The whole environment is inherited by every child (PYTHONPATH, PYTHONOPTIMIZE, NODE_OPTIONS, NUMBA_*, proxies).
- The CWD is sys.path[0] during spawn bootstrap.
- numba would read ./.numba_config.yaml only if PyYAML were importable; it is not in the venv.
- Locale does not matter: all JSON inputs are pure ASCII.

DYNAMIC CODE.
- There is no eval, exec or Function() in either language.
- Imports resolve through the script directory: `from exact_mixed import *`, `from integer_sweep import ...`,
  `from prepare_secondary import ensure_secondary`, `from audit_controls import orbit, expand`.
- numba JIT-compiles integer_sweep.add/query/accumulate in memory.
- The JS checker is generated at run time by byte edits. The source hash is checked before and the result hash
  after; I reproduced and read the result.

## 2. Code-level soundness (brief item 2)

2.1 What is computed.
- Each row (a,b,t,B) fixes a closed core: side B, orientation 2 arctan t, concentric with the parent.
- Parent centres lie in [r, L-r]^2 with r = A*min(c+s at a, b)/2.
- A site is captured by the core exactly when the centre lies in a closed axis-parallel rectangle of half-width B/2
  in the core frame.
- The two-of-three indicator is expanded as ij+ik+jk-2ijk, which is exact on Booleans. Pair and triple sets are
  intersections of rectangles.
- Python: exact_mixed.py:47-57. JS: reconstructed lines 22-27.
- Units and rotation sense agree for sites and for the domain polygon. Python uses uv = R*scale*rot_{-theta}(p - centre)
  with half = (B/2)*scale*R; the JS uses a R^2*G scale with half = (B/2)*G*R^2.

2.2 Exactness.
- All geometry uses Python ints or JS BigInt. Only integer indices and weights reach numba int64 and the JS Float64
  tree.
- Own bound: sum |signed weights| <= sum of point weights + 5 * sum of triple weights = 26,431,672,460 < 2^35.
  The code enforces < 2^50 at exact_mixed.py:39-40 and JS line 18.
- Every tree value is a subset sum of active weights, so int64 and Float64 (integers below 2^53) are exact.
- The sentinels 2^60 and 2^53-1 cannot overflow, and min() discards them at partially covered nodes.

2.3 Event ordering.
- Python (integer_sweep.py:28-33) processes every event at index k (adds at left edge xe[k], removals at right edge
  xe[k]) before querying the open slab (xe[k], xe[k+1]). A rectangle is active iff x0 <= xe[k] < x1, which holds
  iff it covers the open slab.
- The JS (line 32) processes each group of equal U before the slab to the next distinct U.
- Both use the same correct half-open convention.

2.4 Equality conventions.
- Capture sets are closed (<=). An intersection is inserted only if it is nondegenerate in both axes
  (exact_mixed.py:53; JS line 25). A degenerate intersection lies on a capture line, so it contains no generic point.
- Therefore the signed sum equals the logical charge at every generic point (off all capture lines), and it is
  constant on open cells.
- Boundary and event points (own derivation, agreeing with PROOF.md): the LOGICAL charge is a nonnegative sum of
  indicators of closed sets, hence upper semicontinuous. Every point z of the closed centre square is a limit of
  generic interior points z_n. So C(z) >= limsup C(z_n) >= Gamma.

2.5 How reachable open cells are enumerated.
- Python adds the four vertex x-coordinates of the rotated domain square to xe (:59). Edges are linear on each slab,
  so the slab's y_min and y_max are attained at the slab ends. The code takes first = max{j: ye[j] <= floor y_min}
  and last = min{j: ye[j] >= ceil y_max} (:70-80).
- The JS adds only +-edge as events and uses exact clamped extrema (own derivation). The lower boundary
  max((CU-K)/S, (-K-SU)/C) is convex with its minimum at U = vertex = H(C-S). The upper boundary is concave with its
  maximum at U = -vertex. Evaluating at clamp(+-vertex, slab) gives the exact slab extremes.
- Both engines query a SUPERSET of the open cells that meet the domain interior. Extra cells can only lower the
  minimum, which is the safe direction. Every generic interior point lies in a queried cell.
- The 1,641,130,192,125 "cells" figure is the sum of (last - first). It is a statistic, not load-bearing.
- Consistency check: Python has exactly 2 extra breakpoints per row (+-vertex). The shipped slab counts differ by
  124,557,987 - 124,542,281 = 15,706 = 2*7853, as expected because no row has t = 0 (cert_facts).

2.6 Range-minimum queries.
- Both engines use additive lazy tags without push-down, with the invariant mn[k] = lazy[k] + min(children). A leaf's
  value is the sum of the lazy tags on its root path.
- A query returns mn[k] only on fully covered nodes, so padding leaves beyond nv (value 0) never enter a result.
- The implementation is correct. The JS Seg class uses the same design.

2.7 Numba index bounds (no boundscheck).
- Node ids are < 2n. ylo, yhi <= nv <= n. first/last are checked at exact_mixed.py:80. Weight indices are < len(ww).
- No out-of-bounds access can occur.

2.8 Premises, checked only by exact_mixed.validate/expand (:13-41, :85-96).
- Checks: D4 orbits about the container centre; no duplicate sites; triples distinct, D4-closed and equally
  weighted; nonnegative integer weights; exact budget; rows contiguous from 0 with last b > sqrt2-1;
  |delta| <= pi/4 at both endpoints; A - B*max(cos d + |sin d|) > 0; 0 < r < L/2; 17*Gamma > M.
- Why endpoints suffice: delta is monotone in u; cos d + |sin d| increases with |d| on [0, pi/4]; c+s is concave in
  theta on [0, pi/2).
- Our cert_facts.py reproduces: minimum margin exactly 1/10^12, all angles in range, contiguous rows, budget
  16,998,427,356, 8988 sites (6744 positive), 2008 triples, surplus 1,921,433. It also shows that no row has t = 0
  and that every core angle is < pi/4 (C > S). So the JS `S===0n` branch and the Python vertical-edge skip are never
  exercised.

2.9 How verify.py decides PASS (:46-67).
- RESULT.json is written only if all of the following hold:
  - both subprocesses exit 0 (check=True);
  - the Python engine reports PASS_FULL_EXACT_PYTHON_REPLAY with intervals == 7853. Every row passed
    need(z >= minimum_units) (replay_parallel.py:11), and row completeness is asserted at :19;
  - the JS engine reports PASS_FULL_EXACT_BIGINT_REPLAY with range [0,7853] and no escape rows. The JS exits 1 on
    any row below minimum_units (lines 34-35), and every range must exit 0;
  - sha, parent side, budget, minimum and the FULL histograms are identical;
  - the histogram sums to 7853;
  - 17*min - budget > 0.
- So PASS requires all 7853 intervals to complete in BOTH engines.

2.10 Could a cached or partial result be reported as success?
- No, through verify.py.
- The output directories must be new.
- python.json and secondary/RESULT.json are written only at the end of complete runs.
- No computation result is cached. The only cache is the checker JS, which is hash-checked at every use.
- The PASS files shipped in the release tree (RESULT.json, evidence/*) are never read by verify.py.
- Our postflight also rejects output whose run times equal the shipped runs.

Non-vacuity (shipped evidence; own consistency check, NOT a replay):
- Gamma = 1,000,020,517 is attained exactly, and only at row 6237.
- There are 509 distinct row minima.
- The Python and JS histograms are identical.

## 3. Objections (file:line; derivation; repair; status)

- OBJ-1 (safety): hidden download.
  - Where: prepare_secondary.py:33-35, reached from verify.py:29 and replay_secondary_parallel.py:8.
  - Derivation: `ensure_secondary(None)` with no cache calls urlopen, so a bare `verify.py` would fetch from GitHub.
  - Repair: plan step 03 runs `--source` in the same ROOT before step 04, and the run gate requires the cache sha;
    the sandbox and proxy tripwire add further barriers.
  - Status: RESOLVED for the plan (code-path proof above).
- OBJ-2 (hygiene): writes into the release tree.
  - Where: prepare_secondary.py:23,52-57; audits/audit_candidate_schema.py:41; implicit __pycache__.
  - Repair: run from a fresh, byte-verified copy under runs/ext461-replay/<attempt>/src with PYTHONDONTWRITEBYTECODE=1.
    The postflight rejects any file in src other than .cache/secondary_mixed_scan.js, and requires all 81 manifest
    files unchanged afterwards.
  - Status: RESOLVED for the plan.
- OBJ-3 (environment trust).
  - Where: verify.py:32 forwards the full os.environ; replay_secondary_parallel.py:11 resolves `node` via PATH.
  - Derivation: NODE_OPTIONS or PYTHONPATH could inject code. A fake `node` could print the shipped
    evidence/*/secondary/range-*.json, which contain the exact histograms, and satisfy the agreement check at
    verify.py:52-54.
  - Repair: whitelisted environment; PATH = <dir holding only a node symlink to the Cellar binary>:/usr/bin:/bin;
    the node sha256 and version are recorded.
  - Status: RESOLVED for the plan. Residual trust remains in the local CPython, numba/llvmlite JIT and Node binaries.
- OBJ-4 (robustness): assertion-based checks.
  - Where: replay_parallel.py:19; replay_secondary_parallel.py:8,11,16; independent_controls.py; audits/*.py;
    verify_upper.py.
  - Derivation: under -O these checks vanish. verify.py:17 guards only its own process; children would inherit
    PYTHONOPTIMIZE, which would already trip :17, but the standalone scripts are unguarded.
  - Repair: never use -O; the whitelisted environment has no PYTHONOPTIMIZE; preflight records optimize=0; the
    postflight re-derives coverage without asserts. Upstream fix: explicit if/raise.
  - Status: RESOLVED for the plan.
- OBJ-5 (sentinel).
  - Where: integer_sweep.py:27,38 (best=2^60); JS lines 31 and 34 (MAX_SAFE_INTEGER).
  - Derivation: a row with zero evaluated slabs would report the sentinel and pass.
  - Proof it cannot happen here: exact_mixed.py:94 enforces r < L/2, so H > 0. The polygon's extreme x-coordinates
    are in xe (:59), and +-edge are JS events (line 29), so there is at least one slab per row. :80 and JS line 32
    force a nonempty query.
  - The postflight also requires per-row slabs > 0 and every minimum below 2^53 and different from the sentinels.
    Upstream fix: assert slabs > 0.
  - Status: RESOLVED (proof plus check).
- OBJ-6 (scope of "two independent implementations").
  - Where: JS lines 13-18 versus exact_mixed.py:13-41,85-96.
  - Derivation: the JS validates no premise (catalogue, angles, containment, triple closure, index range,
    nonnegativity, integrality). Both engines share the rectangle expansion, the RMQ design and the r formula.
    Duplication therefore covers only the all-centre sweep geometry (partition and polygon clipping).
  - Repair: our own premise checks (cert_facts.py: structure plus strict containment, min margin 1/10^12). The
    analytic chain goes to ext461-analytic and an own-algorithm check to ext461-indep.
  - Status: OPEN as an evidence-level note, not a defect.
- OBJ-7 (version drift): local Python 3.12.13 and Node 26.0.0 versus the recorded 3.12.14 and 25.6.1.
  - Derivation: every pass/fail decision uses Python int/Fraction, int64 on values below 2^35 (+2^60), JS BigInt and
    Float64 on integers below 2^35. These semantics are exact by language specification.
  - Status: RESOLVED as low risk; the versions are recorded.
- OBJ-8 (runtime integrity): verify.py does not hash the checker modules it imports.
  - Repair: own preflight, check_integrity.py before (02) and after (08), and a postflight re-hash.
  - Status: RESOLVED for the plan.
- OBJ-9 (resources): --jobs N gives 2N compute processes, because verify.py:44 runs both engines at once.
  - The two-process rule means --jobs 1. The recorded run took 233 s (Python) and 122 s (JS) with 4 workers, so
    expect about 16 min of wall time or more.
  - Hard timeout 3600 s with process-group kill. Status: informational.

## 4. APPROVED OFFLINE COMMAND PLAN (brief item 3); approved = true

Conditions:
- Use exactly the plan script below, with bash.
- Use a NEW RUN_DIR under $E/runs/ext461-replay/ (r1, then r2, and so on; never reuse one).
- Keep --jobs 1. Never use python -O.
- Never run verify.py or replay_secondary_parallel.py before step 03 has succeeded in the same src.
- Count the replay only if every step exits 0 AND `POSTFLIGHT PASS` is printed.
- A failure is a result to report, never a success. If step 04 fails at start-up because of the sandbox itself
  ("Operation not permitted" before any checker output), rerun ALL phases in a NEW RUN_DIR with the third argument
  `nosandbox`. The tripwire and the code-path proof remain.

Variables:
  E=/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461
  H=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260924-03/ext461-code
  RUN=$E/runs/ext461-replay/r1

Commands (the `run` phase is long, so run it in the background):
  /bin/bash $H/ext461_replay_plan.sh $RUN print   # review; executes nothing
  /bin/bash $H/ext461_replay_plan.sh $RUN setup   # expect: PREFLIGHT PASS / PHASE setup DONE
  /bin/bash $H/ext461_replay_plan.sh $RUN run     # expect: every guard line rc=0 / PHASE run DONE
  /bin/bash $H/ext461_replay_plan.sh $RUN post    # expect: POSTFLIGHT PASS + output hashes

What these run (G = `/opt/homebrew/bin/python3 $H/ext461_guard.py --cwd $RUN/cwd --home $RUN/home --tmp $RUN/tmp
--bin $RUN/bin --timeout T --log $RUN/logs/NN-name.log --`, where `$RUN/bin` holds only `node ->
/opt/homebrew/Cellar/node/26.0.0/bin/node`; the environment is whitelisted to PATH, HOME, TMPDIR, LANG/LC_ALL,
PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, PYTHONHASHSEED=0 and proxy=127.0.0.1:9; the sandbox denies outbound IP):
  setup: mkdir -p $RUN/{cwd,home,tmp,bin,logs,out}; /bin/cp -Rp $E/repo $RUN/src; ln -s <node> $RUN/bin/node;
         python3 $H/ext461_preflight.py ... --record $RUN/logs/01-preflight.json
  02  G(300)  $E/.venv/bin/python $RUN/src/check_integrity.py         -> "PASS: 81 release files match their SHA-256 manifest."
  03  G(300)  $E/.venv/bin/python $RUN/src/prepare_secondary.py --source $E/exact_parent_side_scan.js
                                                                      -> "PASS: reconstructed checker ... b145b1eb..."
      then: sha256($RUN/src/.cache/secondary_mixed_scan.js) == b145b1eb..., and cmp against $E/runs/ext461-code/secondary_mixed_scan.reconstructed.js
  04  G(3600) $E/.venv/bin/python $RUN/src/verify.py --jobs 1 --output $RUN/out/verify
      -> status PASS_TWO_COMPLETE_EXACT_REPLAYS, strict_lower_bound 461300/99853, intervals 7853,
         minimum_charge_units 1000020517, budget_units 16998427356, counting_surplus_units 1921433,
         minimum_containment_margin 1/1000000000000, histograms_identical true
  05  G(1800) $E/.venv/bin/python $RUN/src/independent_controls.py $RUN/src/global-certificate.json --output $RUN/out/controls.json
      -> PASS_INDEPENDENT_EXACT_CONTROLS, 31412 quadratic inequalities, 3403 sampled centres (release values)
  06  G(300)  $E/.venv/bin/python $RUN/src/verify_upper.py $RUN/src/upper-packing-certificate.json   -> "PASS: 17 exact unit squares; ..."
  07  G(600)  $E/.venv/bin/python $RUN/src/audits/audit_candidate_schema.py $RUN/src/global-certificate.json
      then: cmp with $E/repo/audits/average4-global-schema-independent-audit.json (must be byte-identical)
  08  G(300)  $E/.venv/bin/python $RUN/src/check_integrity.py         -> PASS again
  post: python3 $H/ext461_postflight.py --verify-out $RUN/out/verify --src $RUN/src --source-js $E/exact_parent_side_scan.js
        --controls $RUN/out/controls.json --logs $RUN/logs --shipped $E/repo/evidence/release-replay --record $RUN/logs/09-postflight.json
        then: shasum -a 256 of RESULT.json, python.json, secondary/RESULT.json and controls.json > $RUN/logs/10-output-hashes.txt
Informational postflight expectations: slab difference 15706; histograms equal to the shipped ones; run times different
from the shipped ones. With --jobs 1 the JS writes a single range, range-0-7853.json.
Copy only small summaries and hashes into the repository.

## 5. Reproduction of this inspection (own code, stdlib; hashes of the inspected versions)

- cert_facts.py (d7cb7c10b570318f8300878c0fad1ac39060f1c1342c3a29f2de1595bd50bb26):
  `/opt/homebrew/bin/python3 $H/cert_facts.py $E/repo/global-certificate.json`
  runs in about 2 s; its output is saved as $E/runs/ext461-code/cert_facts.out.json (sha256 12c89ea5...2286).
  Key lines: rows_t_zero 0, rows_core_angle_above_pi_over_4 0, absolute_signed_bound 26431672460,
  containment_min_margin "1/1000000000000", counting_surplus 1921433.
- ext461_guard.py c9f4dcd21e14e301dc1a985cadbd6f89d37a76038b0e0f1a4a5145f069c6091f
- ext461_preflight.py 9a0cf419b951b614417c113db456355cdf43ed1b907cd928078b20ac0eadd722
- ext461_postflight.py 763c25790fed9245b8766c8832a6b3ae97a10afcfb9b72c74a42fc25086e9a51
- ext461_replay_plan.sh a96de264a4d1fb4a0500b359d0ef43b852c54abfc3f549586ffedc025f2ad390
- Reconstructed JS: $E/runs/ext461-code/secondary_mixed_scan.reconstructed.js, sha256 b145b1eb...faa4. It is kept
  outside the repository because the upstream code is under its own terms.
- Postflight self-test on shipped evidence (internal consistency only, NOT a replay):
  `/opt/homebrew/bin/python3 $H/ext461_postflight.py --verify-out $E/repo/evidence/release-replay --evidence-only --shipped $E/repo/evidence/release-replay --record <file>`
  gives POSTFLIGHT PASS. It also passes for evidence/packaged-replay.

## 6. Adversarial checks and negative controls

- Tested negative cases:
  - preflight FAILS on a planted __pycache__;
  - postflight FAILS on a dropped row and on a sentinel-valued histogram key;
  - the plan refuses a reused RUN_DIR, and refuses the run phase when .cache pre-exists (nothing executed);
  - guard: whitelisted environment verified; sandbox gives EPERM; tripwire gives "refused"; a timeout kills a
    grandchild (exit 124).
- Project negative control:
  - EXT461 excludes only L <= 461300/99853 = 4.61979, which is below U = 4.67553 and V = 4.67560. So E1 (an actual
    packing at U) is not excluded, and nothing at V is claimed.
  - It is compatible with WP147 (147/32 = 4.59375 < 4.61979).
- Not done here, suggested for ext461-indep: an own-algorithm evaluation of the logical charge on row 6237 (the unique
  tight row) and a mutation test showing that the engine can fail.

## 7. Coverage gained and exact remaining gap

- Gained:
  - The complete replay path has been inspected.
  - Every network, subprocess, write, environment and dynamic-code surface is enumerated.
  - The one hidden download is neutralised by ordering, sandbox and tripwire.
  - Code-level soundness of both sweeps (exactness, event order, closed/open conventions, cell superset, RMQ,
    bounds, PASS logic, no cached or partial success) has been derived.
  - A guarded, exact, tested offline plan with preflight and postflight is ready.
- NOT established:
  - the replay itself (ext461-replay);
  - the analytic chain of PROOF.md: counting inequality, D4 folding, u.s.c. boundary argument and attainment
    (ext461-analytic);
  - an own-algorithm check (ext461-indep);
  - master acceptance.
- EXT461 stays an external CONDITIONAL candidate for our ledger. Even if accepted, it does not close G: it would raise
  the lower bound from 147/32 to > 461300/99853, leaving (4.6198, U] open.


## Approved: True

## Commands

- `E=/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461; H=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260924-03/ext461-code; RUN=$E/runs/ext461-replay/r1   # bash; RUN must be new`
- `/bin/bash $H/ext461_replay_plan.sh $RUN print   # dry run: prints every command, executes nothing`
- `/bin/bash $H/ext461_replay_plan.sh $RUN setup   # mkdir; /bin/cp -Rp $E/repo $RUN/src; ln -s /opt/homebrew/Cellar/node/26.0.0/bin/node $RUN/bin/node; own preflight -> PREFLIGHT PASS`
- `/bin/bash $H/ext461_replay_plan.sh $RUN run     # run in background; about 16-40 min; steps 02-08 below, each via ext461_guard.py (clean env, cwd=$RUN/cwd, sandbox deny outbound IP, proxy tripwire)`
- `[02] $E/.venv/bin/python $RUN/src/check_integrity.py   (timeout 300)`
- `[03] $E/.venv/bin/python $RUN/src/prepare_secondary.py --source $E/exact_parent_side_scan.js   (timeout 300; then require sha256 .cache/secondary_mixed_scan.js == b145b1ebbb2d3a0dccba62ee7b5ed64403bf0542ce5e8ee87113977df917faa4 and cmp with $E/runs/ext461-code/secondary_mixed_scan.reconstructed.js)`
- `[04] $E/.venv/bin/python $RUN/src/verify.py --jobs 1 --output $RUN/out/verify   (timeout 3600; expect PASS_TWO_COMPLETE_EXACT_REPLAYS, 461300/99853, 7853, 1000020517, 16998427356, 1921433, 1/1000000000000, true)`
- `[05] $E/.venv/bin/python $RUN/src/independent_controls.py $RUN/src/global-certificate.json --output $RUN/out/controls.json   (timeout 1800)`
- `[06] $E/.venv/bin/python $RUN/src/verify_upper.py $RUN/src/upper-packing-certificate.json   (timeout 300)`
- `[07] $E/.venv/bin/python $RUN/src/audits/audit_candidate_schema.py $RUN/src/global-certificate.json   (timeout 600); cmp $RUN/src/audits/average4-global-schema-independent-audit.json $E/repo/audits/average4-global-schema-independent-audit.json`
- `[08] $E/.venv/bin/python $RUN/src/check_integrity.py   (timeout 300)`
- `/bin/bash $H/ext461_replay_plan.sh $RUN post    # own postflight -> POSTFLIGHT PASS; sha256 of outputs to $RUN/logs/10-output-hashes.txt`
- `Fallback only if step 04 fails at sandbox start-up: redo setup/run/post in a NEW dir, e.g. /bin/bash $H/ext461_replay_plan.sh $E/runs/ext461-replay/r2 <phase> nosandbox`

## Concerns

- OBJ-1: prepare_secondary.py:33-35 downloads the checker source from GitHub whenever ensure_secondary() runs with no source and no cache. verify.py:29 and replay_secondary_parallel.py:8 both call it that way. Resolved for the plan by running step 03 with --source first in the same copy, plus the sandbox and proxy tripwire.
- OBJ-2: prepare_secondary.py:52-57, audits/audit_candidate_schema.py:41 and __pycache__ write into the release tree. Resolved by running from a fresh, byte-verified copy with PYTHONDONTWRITEBYTECODE=1; the postflight rejects any extra files.
- OBJ-3: verify.py:32 passes the full environment to every child, and replay_secondary_parallel.py:11 finds `node` through PATH. A fake node could replay the shipped histograms and pass the agreement check. Resolved by a whitelisted environment and a bin directory holding only a pinned node symlink. Trust in the local CPython/numba/Node binaries remains.
- OBJ-4: several scripts rely on assert and have no -O guard (replay_parallel.py:19, replay_secondary_parallel.py, independent_controls.py, audits, verify_upper.py). Resolved for the plan: never use -O, clean environment, and the postflight re-checks coverage without asserts.
- OBJ-5: a row with zero evaluated slabs would return the sentinel value (2^60 or MAX_SAFE_INTEGER) and pass. Proved impossible here because H>0 and the domain extremes are breakpoints; the postflight also requires per-row slabs>0 and non-sentinel minima.
- OBJ-6 (open, not a defect): the JS engine validates none of the certificate's premises (catalogue, angles, containment, triple orbits, nonnegativity), and both engines share the rectangle expansion and the segment-tree design. Independence covers only the sweep geometry. My own cert_facts.py rechecks structure and strict containment (margin 1/10^12). The analytic chain is for ext461-analytic.
- OBJ-7: local Python 3.12.13 and Node 26.0.0 differ from the recorded 3.12.14 and 25.6.1. Low risk: all pass/fail arithmetic is exact integer or BigInt, and values stay below 2^35.
- OBJ-9: --jobs N means 2N compute processes. The two-process rule forces --jobs 1, so expect about 16 min or more of wall time. The plan sets a 3600 s hard timeout with a process-group kill.
- Scope: this is code inspection plus partial own checks, not a replay and not acceptance. The replay, the analytic audit, the own-algorithm check and master acceptance are all still pending. Even if accepted, EXT461 does not close G.
