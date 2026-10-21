# Claim or experiment — xaudit-rd-zone-2 (non-author adversary of rd-zone-2, run 20260923-04)

- Claim ID / approach family: audit of TEAM-A-R04-RDZ2-ZB (area/zone route, profile form): ZB-THM,
  ZB-1EXC-9, ZB-2EXC-9, ZB-1EXC-9.5, ZB-KTABLE, KERNEL-REPLAYS.
- Producer: worker rd-zone-2, files under `teams/team-a/runs/20260923-03/rd-zone-2/` (read-only).
- Status: IN PROGRESS (this file is updated after every result).

## Plan
1. Re-derive Theorem ZB and the orthant lemma from the definitions (Lemmas P0, CH, Z/Z', C, WB-A).
2. Own exact kernel (Fraction): Green's-theorem band integral (not polygon clipping, not chord
   integration), own pi/atan enclosures, own half-angle parametrisation of tilt bins.
3. Own branch-and-bound certification of EVERY bin used by spec_curves.json (WA, WB), in particular
   WA [8,9] (primary kernel only in the producer's replay).
4. Own orthant checker; E1 control; witnesses ([18,19] rejection, R45).
