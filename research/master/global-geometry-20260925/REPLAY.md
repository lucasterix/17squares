# Offline reproduction and status

The certificate is a candidate. The frozen primary scan completed all rows;
the seven independent controls are not a second full independent scan.

From the repository root, use any installed compatible Node runtime:

```sh
node research/master/global-geometry-20260925/scan_bounded_L.js \
  --certificate research/master/global-geometry-20260925/candidate_46198.json \
  --expected-sha 55bd4599a2b343456f375b977f82bac71fa1800d5803b4139f33e7036b610056 \
  --A 99853/100000 --measure combined --start 0 --stop 7853
```

This recomputes every row. A failed row stops early and the JSON reports the
actual checked range and complete=false; never interpret a prefix as a proof.
Use a fresh output location and retain exit code and input/code hashes.
The host-specific run_global_gate.py records the exact bounded two-process
invocation actually used by the master; the JS checker itself has no host path.

The small direct checks and the complete recorded-output reconciliation plus
seven selected independent replays use Python's standard library:

```sh
python3 research/master/global-geometry-20260925/check_new_geometry.py
python3 research/master/global-geometry-20260925/check_global_candidate.py
```

Copy the package to a scratch location with the same repository-relative
dependencies before rerunning output-writing scripts: do not rewrite the frozen
evidence. Do not use Python -O. The new independent full audit follows the
instructions in TEAM_A_NEXT.md and reads the new candidate data.

Files under discovery/ are retained research experiments with explicitly partial
scopes. The pilot_462 input is NOT a complete orientation catalogue. No discovery
PASS constitutes a global bound, and the 4.62 frozen-function test is a failure
certificate, not a packing. Some discovery scripts refer to the originally
cached base certificate; they are not required by either final new certificate
check and do not download it implicitly.
