# Brief — c14-shard-* (finishing the certified R14 ∧ X14 tiling, one shard each)

Producer: `c14-struct-decide/` at `08b11ad`. Read its `C14X.md`, `RESULT.md`,
`REPORT.txt` (the "Replay" and "Remaining" sections) and the code
`c14x_*.py`, `w14_*.py/json`. Its non-author adversary is
`xaudit-c14-struct-decide/` (W14, CONST and MOVE: SOUND). Certificates:
`c14-struct-decide/certs/`. They are kept local; hashes are in
`LARGE_CERT_MANIFEST.json`, and `certs/verify.json` lists the verified
closure with `open_multisets` per structure. Everything is CONDITIONAL on
C14-TOK (candidate, audited SOUND).

Your shard is a disjoint set of open structures `si`, given in your
assignment. The goal: close as many of your open multisets as possible with
exact certificates, or show exactly which remain open and why.
1. Setup, in YOUR directory `c14-shards/<shard>/` only: copy the producer's
   code byte-identically and record the sha256 of every copied file. Make
   your `certs/` directory and HARD-LINK (`ln`, not copy) the existing singles
   and pairs certificate files and summaries your structures need from
   `../../c14-struct-decide/certs/`. Never write into `c14-struct-decide/`.
2. Run the producer's driver from your copy on your structures only,
   targeting the open multisets. Use the verifier's closure as the work list
   (`--todo ../../c14-struct-decide/certs/verify.json --only <si,...>`). Use
   `--fdomain` and `--same-first` as the producer did, then
   `cpairs --labels` (coupled mode) where the decoupled mode is feasible, and
   `triples` / `ctriples` only where pairs cannot close. Raise the per-job
   limit (`C14X_JOB_SECONDS`, up to 7200) and run long jobs in the
   BACKGROUND (Bash `run_in_background`), polling the logs. Use at most 2
   processes (`--procs 2`), because other shards share the 10 CPUs.
3. You may speed things up only inside your copy (for example better initial
   splits with `--init`, or ordering). Disclose every code change with a
   diff. Any changed producer code means its certificates must still pass
   the producer's verifier `c14x_verify.py` (your byte-identical copy,
   pointed at your certs), and the certificate format must not change.
4. Verify your certificates with your copy of `c14x_verify.py`
   (`C14X_VERIFY_PROCS=2`). Unverified jobs are not evidence.
5. Report per structure: closed, or open with the remaining multisets, the
   job names, and the obstacle (timeout, feasible LP point with its values,
   and so on). A feasible exact point of R14 ∧ X14 counts as a major
   result, a relaxation witness; record it exactly.
Deliverables in your shard directory: `SHARD.md` (or `.txt`), the logs
(moderate size), `certs/` (hard links plus new files), and the verifier
output. Stop cleanly when your structures are finished or after about 5
hours of total wall time, with a precise resume command.
