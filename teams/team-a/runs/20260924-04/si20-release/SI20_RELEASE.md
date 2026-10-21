# Team A release `team-a-si20-20260924`: C14 structure si 20 closed (candidate)

A compact frozen release of the SI20 closure (queue A-20260923-007 revision 3).
GitHub pre-release tag `team-a-si20-20260924`, which points at the commit that
adds this file.

**Statement (candidate, not master-accepted):** no admissible packing of 17
closed unit squares in [0,L]^2 with L <= V = 11689/2500 has exactly three
unsigned tilts in (1/64, pi/4] with constant hole set in the orbit
si 20 = {{(1,1),(2,2)},{(1,2),(2,1)}}.

**Dependencies:** the master-accepted C14-FOUND (MASTER_LEMMAS.tex at f2ed548:
TOK (a-e, g)/Fix, W14, X14 typing and B1-B3, the pk/tt/tc/ch/lc/hc rows, S1,
W+), plus **Lemma S2** (T square versus full A square, 12 options), a
candidate re-proved SOUND by si20-closure-audit and the si20-kernel-check
derivation.

**Evidence** (all Team A; the certificates are also committed in Git):
- Producer: `teams/team-a/runs/20260923-04/c14-orbit20-2/`. 4854 records
  (7,732,624 exact leaves): 14 closed single types and 6 closed same-cell
  pair types, so all 1140 multisets are closed.
- Non-author adversary: `xaudit-c14-orbit20-2/`, all seven statements SOUND.
- Non-author kernel: `teams/team-a/runs/20260924-04/si20-kernel-check/` (a copy of
  c14r2-kernelA-coupled plus its own wl/aa/ta rows): 4854/4854 PASS, 0 fail;
  the closure is recomputed independently (CLOSURE.json: 0 of 1140 open).
- Non-author closure audit: `teams/team-a/runs/20260924-04/si20-closure-audit/`
  (S2, typing, ordering under D/H/DH/DS/HDS, exact domain union, closure: SOUND),
  with the cosmetic reconciliation repair in `resolve/si20-closure-audit-f0/`.

**Asset:** `team-a-si20-closure-20260924.tar.gz`, sha256
`0652e0f6ff7512cace939dcab288549be9f27628512eccb7654d5729236593cf` (20,134,141
bytes), with repo-relative paths. It contains the directories above and the
pinned non-author kernel files (xa_lib.py, kc_coupled.py, DERIVATION_STRONG.md).

**Replay** (from the repository root; standard-library Python):
- producer verifier: see `c14-orbit20-2/REPORT.txt` (o20_verify.py commands);
- non-author kernel: see `si20-kernel-check/REPORT.txt` (sk_verify.py and
  sk_closure.py; the input hashes are in INPUTS_SHA256.txt and the code hashes
  in CODE_SHA256.txt).

Scope: this is ONE constant-hole orbit of the exactly-three class C14.
si 12, si 111/120 (partial) and the moving orbits {30,138}, {4,136} remain
open. It is not a bound for s_17.
