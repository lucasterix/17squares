# Brief — closeout/pin-route3 (non-author, hash-pinned replay of Route III certificates)

Finding CERT-PROVENANCE (`xaudit-closure-writeup/RESULT.md` at `7bac6d4`): none
of the 41 Route III certificate files (`core-plus-x/cert2/`) carries an
adversary pin, and the non-author replays so far covered r = 1 but not r = 0
(Theorem B0).
1. Compute the full sha256 of every file in `core-plus-x/cert2/`.
2. Using the NON-AUTHOR kernel of `xaudit-core-plus-x/` (its own checker, for
   example `xk.py` with its driver as named in its RESULT.md), replay EVERY
   certificate for r = 0 and r = 1 (r = 2 and 3 follow by the stated
   reflection; check that the reflection argument is written). Record, per
   file: the full sha256, the command, exit code, the per-task kill counts
   compared with those in the producer's files, and wall time. Keep each
   checkpointed run under 1500 s, sharded by file.
3. If the adversary kernel lacks support for r = 0, say so exactly. You may
   then extend a COPY of the adversary's kernel inside this directory
   (disclose it; never use the producer's code as evidence).
Write `PINNED_REPLAY.md` (or `.txt`) and a JSON table here. Provenance only.
