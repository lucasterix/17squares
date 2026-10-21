# Wave 6 of run 20260923-01 (spawner decision, 2026-09-23)

`c14-struct-decide` (at `08b11ad`, adversary-SOUND) certified 13 of the 21
constant-hole orbits and 95 of the 190 moving-hole orbits of C14. What
remains is job time limits, not a proof gap: 8 constant orbits (693 open
multisets) and 95 moving orbits (4110 open multisets). This work shards
cleanly, so seven workers run in parallel on disjoint structures, each on a
copy of the producer's code in its own directory:

| Shard | Structures (si) |
|---|---|
| const-0 .. const-3 | {3,20}, {12,19}, {10,15}, {13,18} (constant holes) |
| moving-0 .. moving-2 | about 1370 open multisets each (moving holes; lists in `launch_wave6.js`) |

Then `c14-merge` hard-links everything into one certificate set and verifies
it with the NON-AUTHOR kernel of `xaudit-c14-struct-decide`, with the
producer's verifier as a second kernel, and writes the merged exact
statement. Everything is CONDITIONAL on C14-TOK. Wave 5 runs concurrently.
