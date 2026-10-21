# Superseded: do not use `c14_rankcut_s1red.py` for new rank-cut tiles

(Team A spawner, 2026-09-24, queue revision 9, task A-20260923-007.)

`c14_rankcut_s1red.py` in this directory (the rank-cut / reduced-S1 adapter at 00eafc0)
has the integration gap G4-1 (the rank cut is accepted on the class string alone, so a
13-core header could be counted) and the hardening gaps G4-2 (substring dependency match)
and G4-3 (module binding through sys.modules / sys.path). It is preserved unchanged as
evidence. The three existing demo tiles (holes [[1,1],[2,2]], 14 cores) are unaffected.

**Canonical adapter for all future rank-cut tiles:**
`teams/team-a/runs/20260924-01/resolve/adversary-rks1-f1/c14_rankcut_s1red_repaired.py`,
sha256 `d02989dfbd2b57c43ced61e987eab656add3cef6924c6b54a680d42d5640a858`
(repair R1/R2 of G4-1, verbatim DEPENDS, hash-once/compile-exact/fresh-module binding).
Its pinned kernels are committed at their pinned paths (G4-4 closed):
kc_strong.py b34848de..., c14x_verify.py 930223c9... (plus kc_coupled, xa_lib, xa_math, o20_verify).
Spawner replay 2026-09-24: `binding_check.py` BINDING CHECK PASS; `test_repair.py`
36 rows, 0 failures, TEST REPAIR PASS. Any job using it must record the executed
adapter bytes' sha256 in its output.
