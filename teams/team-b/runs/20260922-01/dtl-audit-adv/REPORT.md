# Claim or experiment

(Replaces an early skeleton. Transcribed by the spawner verbatim from the
auditor's final reply because the harness blocked the auditor's final write of
this file. `AUDIT.md` and the checkers were written by the auditor. Spawner
replay: `python -B adv_check.py` -> `ADV CHECKS: ALL PASSED`, 1.5 s.)

- Claim ID / approach family: adversarial audit of `dtl-audit`
  (TEAM-B-R01-DTLCOMMON, Riemann no-go, axis supremum, diagonal obstruction),
  family B-DTL.
- Producer and immutable base commit: `dtl-audit`, files in Team B commit
  `532630f` (hashes in AUDIT.md). Auditor `dtl-audit-adv`, not an author.
- Status: complete. DTLCOMMON SOUND; Riemann lemma SOUND; universal no-go SOUND
  (strengthened to L >= 1 + sqrt(19/2) ~ 4.08221); T_spr no-go SOUND (4.091);
  axis supremum 5/sqrt2 SOUND; diagonal SOUND (exact min N(V) = 18). No FALSE item.
- Domain/quantifiers: restated in AUDIT.md (boundary contact allowed, interiors
  disjoint). Dependencies: elementary only; no RP3/RP4.

## Proof or certified construction

AUDIT.md: independent proofs of every step (common-tilt corollary; Riemann
lemma; closed form h(sqrt2 - h)(g - 16) = 17h^2 - 17 sqrt2 h + L^2 - 2L;
discriminant proof for T_spr; phi = 0 supremum; periodicity reduction; exact
cell sweep by upper semicontinuity and critical-rho decomposition in Q(sqrt2)).

## Reproduction

`python -B adv_check.py` -> `ADV CHECKS: ALL PASSED` (log `adv_check.log`).
P1a, P1d, P1e, P2a-c, P3 are exact certificates; P1b/P1c are brute-force
sampling tests of the analytic proof. Float only: `disc_rows_float.py`,
`disc_univ_float.py` (~3.5 min), `disc_diag_float.py`. Producer replays pass
(non-decisive).

## Adversarial checks

- DTLCOMMON: direction theta0, h = 1, spacing rho exists; t_{-1} < 0 since
  rho > V/5 > 1/2 >= sigma; edge lines with S < 1 count 0; F monotone; eps is
  the correct circular distance. All four (beta2, eps) instances pass exactly.
- E1 control exact on the 60-digit data (fold distance 39.805 deg > 2 eps_max).
- Non-vacuity: exact packings in the angle class at L = 126/25 and 51/10;
  sharp at beta2 = 0 (packing at L = 5). Common-tilt packings near V were not
  constructed (DTL bound at beta2 is 4.687, row packings need ~5.033 by float
  search) — an open range, not a soundness issue.
- Wording fixes: `claim.json` coverage_gain overstates the region ("(7.4516,
  7.849] deg with spread <= 0.1375 deg" — e.g. 7.8 deg with eps = 0.1 deg is
  not covered); true reach is F(fold theta0) < 5 lambda(eps, 1). The tex should
  state the rho-periodicity reduction; V/cos beta2 < 5 is redundant.
- Diagonal: the restriction to k >= 0 and offsets in [0,1] follows from
  rho-periodicity (proof in AUDIT.md); exhaustive exact sweep over rho in
  [1/4, 1] and all offsets gives exact min N(V) = 18; a count covers rho <= 1/4.
- Riemann no-go: unimodal covering and line count < E/rho + 1 verified;
  closed form gives N >= 17 once L^2 - 2L >= 17/2 (certified at 40823/10000);
  h > 1 never universally admissible; tilt-dependent h covered; every
  direction and offset. Float scan over directions 0-45 deg finds nothing better.
- Attack first (for a further reviewer): the cell-sweep argument and the exact
  sqrt2 sign test in P3 of `adv_check.py`.

## Coverage gained and exact remaining gap

No new coverage; confirms DTLCOMMON (negligible measure) with sharper
obstructions (4.0822 universal, 4.091 for T_spr, N >= 18 on the diagonal). The
float reach statements in DTL_REPAIRED.tex remain float. Part G of the
producer's certificate was replayed but not re-derived.
