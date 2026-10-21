# Brief — c14r2-kernelA-coupled (non-author verification of COUPLED C14 certificates)

The non-author kernel of `teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/`
checks decoupled R14 ∧ X14 certificates but rejects coupled rows by design. In
the merge (`c14-merge/`, `cbdaffe`), si 20 has 8 coupled cpairs
(`cpairs_20_0102-0102_*`, `cpairs_20_0201-0201_*`) that only the producer
verifier accepts, and round 2 will produce more coupled certificates.
1. From `teams/team-a/runs/20260923-01/c14-struct-decide/C14X.md` (the coupled
   mode: chain rows, linked-window rows `lc`/`hc`, covering cores), write
   your OWN derivation of every coupled row, and prove packing ⇒ row. Do
   NOT copy the producer's row code. You may extend a COPY of the
   xaudit-c14-struct-decide kernel in your directory (disclose it); every
   coupled row must be rebuilt from your derivation.
2. Validate your rows: positive controls (actual C14-like configurations
   with the coupled rows satisfied), the exact coupled witnesses in
   `teams/team-a/runs/20260923-01/c14-shards/const-0/witness/` (which must
   satisfy your rows; they are relaxation points), and mutation tests.
3. Verify the 8 si-20 cpairs in `c14-merge/certs/` and every coupled
   certificate that the round-2 shards produce (their directories are
   `c14r2-shards/*/certs/`; read them when they finish, or verify what exists
   at your end). Report per job: pass, fail with the exact failing leaf,
   or unsupported.
Deliverables: derivation (`.md`/`.txt`), extended kernel copy, validation
logs, and a per-job verdict JSON.
