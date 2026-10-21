# Brief — c14-merge (merge the shards and verify them with the NON-AUTHOR kernel)

Inputs: `c14-struct-decide/certs/` at `08b11ad` and the seven shard directories
`c14-shards/*/` (their SHARD reports and `certs/`), plus the non-author
adversary's own verifier in `xaudit-c14-struct-decide/` (read its RESULT.md to
learn how to run it).
1. Build `c14-merge/certs/` from HARD LINKS: the producer's verified
   certificates plus every shard certificate its shard reports as verified.
   On a name conflict, keep the shard version only if its sha256 differs and
   the shard verified it; list every conflict.
2. Run the ADVERSARY's verifier on the merged set. If it only takes a fixed
   directory, run a COPY of it inside `c14-merge/` pointed at the merged certs
   (disclose it). Also run the producer's `c14x_verify.py` (copy) as a second
   kernel. Record exit codes, counts and the recomputed closure: excluded
   constant orbits (out of 21), excluded moving pattern orbits (out of 190),
   and the exact open multisets that remain.
3. Write `MERGED_STATEMENT.md` (or `.txt`): the exact exclusion now certified
   (CONDITIONAL on C14-TOK), where the two kernels disagree (any
   disagreement is a finding), and the exact remaining open set. Also the
   sha256 manifest of the merged certificate set (a JSON file).
