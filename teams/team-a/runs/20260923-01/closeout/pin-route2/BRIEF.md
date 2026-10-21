# Brief — closeout/pin-route2 (non-author, hash-pinned replay of Route II certificates)

Finding CERT-PROVENANCE (`xaudit-closure-writeup/RESULT.md` at `7bac6d4`): the
Route II (joint-lp-decide, Theorem J) certificate sets `joint-lp-decide/certs/`,
`certs_full/` and `certs_patch/` (kept local, listed in `LARGE_CERT_MANIFEST.json`)
were never fully pinned by a non-author. Their adversary pinned only two short
hash prefixes.
1. Compute the full sha256 of every file in those three directories and compare
   it with `LARGE_CERT_MANIFEST.json`.
2. Run the NON-AUTHOR verifier of `xaudit-joint-lp-decide/` (its own
   `xv_verify.py`, or whatever its RESULT.md names; never the producer's
   `verify_certs.py` as evidence) over EVERY certificate file those
   directories contain that the Theorem-J statement and JB-COR rely on.
   Record, per file: the full sha256, the verifier's command, exit code,
   counts (leaves certified, boxes), and wall time. Use checkpointed runs of
   1500 s or less (`perl -e 'alarm shift; exec @ARGV' 1500 ...`), sharded by
   file.
3. If the adversary's verifier cannot read a file format, say so exactly; do
   not substitute the producer's verifier.
Write `PINNED_REPLAY.md` (or `.txt`) plus a JSON table in this directory. This
is reproducibility and provenance only; it makes no mathematical judgement.
