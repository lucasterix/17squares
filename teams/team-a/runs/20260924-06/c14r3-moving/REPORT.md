# c14r3-moving (Team A run 20260924-06; task A-20260923-007 rev 5)

Status: IN PROGRESS (report created at start; updated after each result).

- Claim ID / approach family: TEAM-A-R06-C14R3-MOVING (candidate), family C14 moving residual (si 4, si 138).
- Scope: C14 as in c14-residual-ledger/LEDGER.txt. Bounds unchanged: 461300/99853 < s_17 <= U. G unresolved. No theorem promotion.

## Progress log
- started: reading rules, ledger, mov-d / mov-a shard reports.
- 16:05 work4/ set up: byte-identical copies of the mov-d producer code (15 files, COPIED_SHA256.txt of mov-d: all OK),
  c14x_cont.py / c14x_msymm.py / c14x_symm.py (sha256 equal to the committed blobs at bcb6bdc2), mov-a rt_run.py
  (R4_NEW_FILES_SHA256.txt: OK). Job state COPIED (new inodes, never hard links) from c14r2-merge/certs, each file's
  sha256 equal to MERGED_R2_CERT_MANIFEST.json: mtriples_04 ahh_mpm (31 T), chh_ppp (19 T), chh_ppm (22 T).
  New 12-line launcher cont_rt.py = c14x_cont.py with the rt_run guard applied (disclosed).
- 16:06 si 4 run started: `python3 cont_rt.py run mtriples sel_r3_si4.json --procs 3 --slice 1200 --depth 12 --symm`
  (work4/run_si4.log); parameters identical to mov-d's run (depth 12, 1200 s slices, symmetry derivation).
- kernels/ set up: kernelA (xa_replay, xa_lib, xa_math), kernelB (c14x_verify.py 930223c9..., w14_patterns.json),
  kc (kc_replay, kc_coupled, xa_lib, xa_math), kA_run.py: all sha256 equal to c14r2-merge/CODE_SHA256.txt.
- work138/ set up with the mov-a code (pinned) and copied partial si-138 jobs (sha256 = manifest).
