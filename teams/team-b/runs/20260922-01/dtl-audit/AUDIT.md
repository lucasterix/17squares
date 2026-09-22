# Audit of DTL-DRAFT (inherited r4 family-E2) — Team B round 20260922-01

Provenance: audit performed by Team B worker `dtl-audit` (not the author of
DTL-DRAFT). The worker's writes of `AUDIT.md`/`REPORT.md` were blocked by the
tool harness; the spawner transcribed these verdicts from the worker's final
report and replayed both checkers (see `REPORT.md`). Proofs are in
`DTL_REPAIRED.tex` (compiles with pdflatex; build products not committed).

Audited object: `archive/packing17_proof_7pc6f5x7/responses/r4_20260922/family-E2/`
(`lemma.md`, `REPORT.md`, `dtl_lib.py`, `cert_e1_univ.py`, `scan_e1.py`) at
immutable commit `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6`.

## Verdicts

| Item | Verdict | Notes |
|---|---|---|
| Fact 1 chord profile (a in (0, pi/4]; a = 0; a = pi/4) | SOUND | exact brute-force polygon chords agree; interior chords vanish on supporting lines |
| Window W_i(h), length w - h sin 2a | SOUND-WITH-REPAIR | must be translated by the square's lowest support value m_i: W_i(h) = m_i + [h sin a cos a, w - h sin a cos a] (closed, a > 0), m_i + (0,1) (open, a = 0). ">= h" cannot be replaced by "> h" (strict window empty at h = 1/cos a) |
| Monotonicity for h >= 1/2 | SOUND | extends to 0 < h <= 1: min over angles of the window length is min(1, sqrt2 - h) |
| Fact 2 (strict rho < lambda) | SOUND | counterexample C1 (one square, rho = lambda = 1, N = 0 < 1): strictness is needed, only for a = 0 |
| Fact 3 (disjoint OPEN chords) | SOUND | counterexample C2: with closed chords, four squares tiling [0,2]^2 give 4 chords on x = 1 vs cap 2 |
| Container profile S(c), rotated beta > 0 | SOUND | exact check in all quadrants |
| Theorem n <= sum_k floor(S(c0 + k rho)/h); c0 free | SOUND | |
| Phi corollary; "admissibility depends on T only" | SOUND-WITH-REPAIR | T must be the set of SIGNED angles mod pi/2. The unsigned reading is FALSE (counterexample C3; on real E1 the draft's Part A parameters leave square 5 uncovered for 380/400 offsets). Multiplicities irrelevant; Phi(T) <= min over theta in T of Phi({theta}) |
| Universal admissibility; common-tilt special case | SOUND | "common tilt" must mean a common signed angle |
| Delivered `cert_e1_univ.py` (replayed; hashes match) | exact, no float in decisions; SCOPE MISSTATED | Part A certifies L > 3.89 for the one-sign set {0, +36.62, +39.80} deg, which is NOT E1's set ({0, 36.62, -39.80} up to reflection); its "sanity at L_0" is not a negative control. Part B (universal L > 3.535) SOUND. Latent: line index capped at 200 (harmless in delivered runs) |
| `cert_e1.py`, `cert_45.py`, `cert_univ.py`, `witness.md` | UNDELIVERED | not promoted |

## Reach of single-direction DTL (exact unless marked float)

- Universal: certified L > 3.5355 (supremum along axis-parallel lines exactly
  5/sqrt2). No-go (certified): with universally admissible parameters N >= 17
  for every L >= 41/10, so universal DTL cannot exceed 4.1 < sqrt17 < 4.5625.
  Tilt-dependent: for 17 spread angles k pi/34, Phi <= 4.1 (float ~3.50).
- E1 signed tilt set: certified Phi >= 3.57 on tiny brackets around E1's
  angles (float ~3.573 < U, as required). On E1's actual geometry 60 random
  admissible parameter sets satisfy the covering/capacity steps (consistency
  test, not a certificate).
- Common tilt: exact common-tilt threshold b* in (7.849, 7.861) deg. Aligned
  diagonal obstruction: common 45 deg tilt, aligned lines, N(V) >= 17 for all
  h <= 1, rho < 1, all c0 (certified); float Phi({45 deg}) ~ 4.596 < V.
  Float evidence: nothing outside near-common tilts with fold <= b* is excluded at V.

## Consequence for the family

DTL-DRAFT's lemma is correct after the stated repairs, but single-direction
DTL is certified too weak for any global contribution (<= 4.1 universally).
The only new exclusion is TEAM-B-R01-DTLCOMMON (see `claim.json`), tiny in
measure. Further progress in this family requires coupled multi-direction or
non-lattice information (worker `dtl-coupled`).
