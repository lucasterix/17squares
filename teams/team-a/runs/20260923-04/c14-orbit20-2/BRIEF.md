# Brief — c14-orbit20-2 (A-20260923-007: certified tiling of si 20 with the new separation lemma)

Continue from `teams/team-a/runs/20260923-03/c14-orbit20/` (commit `e07cb9d`:
ORBIT20.md, the o20_* code, certs_point/, certs_tile/, and RESULT.md) and its
adversary `xaudit-c14-orbit20/` (S1, S2, W+, KILL and TILE-PARTIAL are SOUND;
LOST has a GAP, which a separate resolver handles). Lemma S1 (A-A separation)
plus coupled R14 ∧ X14 kills all ten witnesses. The certified tilings so far
cover pp 0.41 and pm 0.21 of the tilt domain, and mm has not started.
1. Complete the certified tiling of R14 ∧ X14 + S1 (+ W+ where useful) for
   si 20 = holes {(1,1),(2,2)}: the same-cell pairs (0101,0101) and
   (0202,0202) for all four sign pairs over the WHOLE tilt domain, then the
   cross pairs and triples needed to close the orbit by the sign-wise
   pigeonhole. Use the symmetries D and H only through checked renamings.
2. Every certificate must be verified by your independent verifier
   (`o20_verify.py` or an extension of it). Keep decoupled and coupled
   (S1-augmented) certificates separate, and name exactly which rows
   each one uses (so the non-author coupled kernel `c14r2-kernelA-coupled`
   can check them).
3. Report the exact status of si 20: closed, or the exact open multisets and
   the obstacle (any exact feasible point of the strengthened relaxation is a
   result; test its realizability, as c14-orbit20 did).
Work in THIS directory (`teams/team-a/runs/20260923-04/c14-orbit20-2/`),
copying code from c14-orbit20 byte-identically (record sha256) and disclosing
changes. At most 2 processes; long jobs in the background with checkpoints.
