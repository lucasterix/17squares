# Brief — si20-closure-audit (A-20260923-007 r3: non-author audit of the load-bearing SI20 logic)

Object: `teams/team-a/runs/20260923-04/c14-orbit20-2/` (claims TEAM-A-R04-C14O20-SINGLES,
-TILE2, -SI20, -PT0101x0202, S2-NEEDED) and its adversary `xaudit-c14-orbit20-2/`.
Master (revision 8) requires a non-author audit of: **S2** (T square versus
full A square, 12 options), **typing** (cells 0101/0202 and so on), **coordinate
ordering under DS and the other images** (D, H, DH, HDS; label exchange for
same-type pairs), **the exact domain union** (the union of certified boxes
equals [1/128, 41422/100000]^2 for each pair type and sign, with closed-box
boundaries), and **the closure** (all 1140 multisets of three (cell, sign)
types contain a closed single or pair). Reconcile the dependencies with the
master-accepted C14-FOUND (MASTER_LEMMAS.tex at f2ed548): do NOT re-audit
accepted foundations, but state exactly which statements are accepted and
which remain candidates (C14X sections 1-4, the coupled rows, W+, S1, S2).
Check whether the rank-cut structural/header/module-pin repair
(`teams/team-a/runs/20260924-01/resolve/adversary-rks1-f1/`) is integrated
where the collection relies on it. Independently re-derive S2 and the
symmetry maps; write your own exact domain-union and closure checkers (do
not import producer code). Verdict per item: SOUND / REPAIRABLE (proved
repair) / FAILED (exact counterexample).
