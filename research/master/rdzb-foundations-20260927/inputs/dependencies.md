# ZB dependency list for master (TEAM-A-R04-RDZ2-ZB, registry id RDZB)

Worker zb-consolidate, Team A run 20260924-06 (A-20260924-012 rev 1, part 1). This file consolidates
existing evidence. It adds no geometry and no bin scan. Every hash below is recomputed by
`zb_consolidate.py` from `git show` of immutable commits (full values: `claim_zb_v2.json`, `zb_pins.json`).

- Release (producer + audit): `1822393e` (full `1822393ebf0bd9fa5365e570bb87e5dd5a0d91fb`). The files are
  byte-identical at `codex/team-a` `d52f4619` and at the master's source head `de617024`.
- Producer: `teams/team-a/runs/20260923-03/rd-zone-2/` (worker rd-zone-2, runs 03/04).
- Non-author audit: `teams/team-a/runs/20260923-04/xaudit-rd-zone-2/`. The report of record is `RESULT.md`
  (`6dea8fd7…`); the analytic re-derivation is `AUDIT_ZB.md` (`6a329f4e…`). Nine verdicts, all SOUND; no objection open.
- Master: `8425ba2`, `research/master/status-review-20260924-r10/REPORT.md`. Its inputs zb-claim.json,
  zb-spec.json and zb-audit.md are byte-identical to the producer and audit files (PROVENANCE sha256 equal).
  Canonical status: `candidate-master-integration-pending`.
- Bounds: **461300/99853 < s_17 <= U** (EXT461 accepted). ZB changes no scalar bound.
- Domain: every admissible packing with L <= V = 11689/2500. Squares are closed, interiors pairwise disjoint,
  boundary contact allowed. Unsigned tilts lie in [0,45] deg and every tilt condition is closed.
  `1/64rad` is exact. s = 3937/4000, T_z = 25/2.

## 1. Theorem ZB chain

| Step | Content | Source | Audit (AUDIT_ZB.md) |
|---|---|---|---|
| P0 | For every phase p, sum_i N_p(Q_i) <= 16, and E_W N_p(Q) = I_W(Q) (Fubini) | RD_ZONE2.md s.2 | A1 re-derived, SOUND |
| CH | Chord length >= H iff \|u\| <= l_H(w)/2 | RD_AREA.txt; RD_ZONE2 s.1 | A2 SOUND. At t = 0 the "iff" fails at two offsets, a null set; Z' and ZB are a.e. statements |
| Z / Z' | A centre coordinate outside the zone gives N_p >= 1 for a.e. p | RD_AREA.txt; RD_ZONE2 s.2 | A2 SOUND |
| C | Wall lemma, g(w) >= s on [1, w*] | RD_AREA.txt | A3 SOUND |
| WB-A | Tilt <= 1/64 rad implies I_W >= 1, since 1/w(1/64) > s (exact) | RD_AREA.txt | A4, checked exactly |
| WB | sum_i I_W(Q_i) <= 16 | RD_AREA.txt | via A1 |
| \|D\| <= 9 | Nine open zone cells of diameter sigma*sqrt2 < 1 | step of Theorem PC (RD_ZONE2 s.2) | A4 re-derived. PC as a whole is not a dependency |
| T_z = 25/2 | Admissible: w <= w*, l_s >= 2h, 2 sigma^2 < 1, all at w_hi >= w(T_z) | rdz4_profile.py | A4, own exact code, safe rounding; margin g - s = 0.0005 |
| ZB | sum_{m <= min(k, 9+j)} bound(tau_m) >= 1 | RD_ZONE2 s.12 | A4 SOUND, including the three flagged steps, the strict `a_b < y` in Lam, and drop_bins |
| Orthant lemma | sum_{m <= 9+j*} bound(y_m) < 1 empties O(y ; tail) | RD_ZONE2 s.12 | A4 SOUND |

## 2. Foundations and their status (none is master-accepted)

| Object | File @ commit (sha256 prefix) | Audit | Status |
|---|---|---|---|
| RD_AREA: CH, Z, C, WB-A, Theorem WB (claim TEAM-A-R03-RD-ZONE) | `teams/team-a/runs/20260923-01/rd-area/RD_AREA.txt` @ `061367e1` (`0eed1fad`); claim_rd_zone.json (`b45c27c8`) | xaudit-rd-area/RESULT.md @ `061367e1` (`37b67149`): RD-ZONE SOUND, RD-EXT SOUND. Re-derived again in AUDIT_ZB A2–A4 | Team-A candidate. Not in the master registry. The claim file still says "pending" (stale) |
| Phase form / Theorem PC (TEAM-A-R04-RDZ2-PC) | RD_ZONE2.md s.2; claim_pc.json @ `1822393e` (`5e8709a3`) | Only the pieces ZB uses (P0, Z', \|D\| <= 9) were re-derived in AUDIT_ZB | Candidate, audit pending as a whole. Not load-bearing beyond those pieces |
| Lemma IR (inner square) and the D4/rotation reduction | rdz_cert.py (`8884761e`, audit pin MATCH) | AUDIT_ZB A5: re-proved analytically. The auditor's certifier is its own code | Run-03 "unaudited" label is superseded by A5. Not master-accepted |
| Run-03 cubes Z95, K3–K8 | claim_z95/k3–k8.json | pending | NOT dependencies. Used only as the comparison for "38 new" |

Not used: CM9, WP147, F15, RC1, EXT461, RP3/RP4, MP6/MP7, STRUCT, RP4O1, FC1, BGA, C13/C14, H16-R3, S1/S2/W+.

## 3. Certifier, kernels: re-proved versus replayed

- **Re-proved by the auditor (own derivation):** P0, CH, Z/Z', C, WB-A, Theorem ZB, the orthant lemma,
  Lemma IR and the D4 reduction.
- **Independently re-computed (own Fraction code, nothing imported):**
  - All 41 used bins. The kernel is xa_kernel.py (Green's theorem), cross-checked exactly against clipping on
    40 polygons and for translation, reflection and quarter-turn invariance. The branch and bound is
    xa_cert.py/xa_run.py, with its own pi/atan brackets and its own half-angle tilt parametrisation.
  - All 60 orthants (xa_profile.py). The deficit sums equal the producer's.
  - The E1 control, T_z admissibility, WB-A, R45 (d^2 = 13638249/25000000 > 1/2), and the [18,19] true
    negative (I_WA = 0.3239711 < 81/250).
  - The producer's tangent enclosures, checked to be outward (xa_check_prod_tangents.py).
- **Replayed only (arithmetic, not independent):**
  - Producer kernels 2 (`rdz_kernel2.py`) and 3 (`r04/rdz4_kernel3.py`) replace only the area routine. They
    reuse rdz_cert's search tree, tangent bounds and IR code.
  - Kernel 3 gives AGREE for 40 of the 41 used run-04 bins; the exception is WA [8,9]. Kernel 2 gives AGREE
    for all 31 run-03 bins. These AGREE lines are in `*.log` files, and `*.log` is gitignored, so they are in
    no commit. The local, uncommitted and therefore not immutable kernel3_P1–P4 logs show 40 per-bin AGREE lines (6+6+16+12) and no disagreement.
  - The auditor ran kernel 3 on a copy for two bins, for information only.
- **Load-bearing for the 60 exclusions:** Theorem ZB, the pinned weights, spec_ZB.json, and either certificate
  chain. The producer chain is rdz_cert.py plus 6 certificate JSONs. Each JSON pins the weight sha and bin-list
  sha, and both were re-checked. The auditor chain is 41 jsonl.gz files. All 41 match SHA256SUMS, every record
  is PASS, and every record carries the pinned weight sha.

## 4. Certified bins used (spec_curves.json after drop_bins). Leaves: producer tree / auditor tree

WA (`e8d07a7b`), 23 bins, covering [0,22] contiguously:

| Range (deg) | theta | leaves (producer / auditor) |
|---|---|---|
| [0,6] | 451/500 | 2872 / 4509 |
| [6,8] | 451/500 | 16044 / 22910 |
| [8,9] | 451/500 | 201051 / 306744 (kernel-3 replay stopped; the auditor certified it) |
| [9,9.5] | 437/500 | 8159 / 13001 |
| [9.5,9.75] | 107/125 | 7459 / 13685 |
| [9.75,10] | 417/500 | 5844 / 10856 |
| [10,10.5] | 79/100 | 3426 / 9974 |
| [10.5,11] | 187/250 | 2072 / 4214 |
| [11,11.5] | 709/1000 | 991 / 2651 |
| [11.5,11.75] | 693/1000 | 677 / 2396 |
| [11.75,12] | 679/1000 | 669 / 2195 |
| [12,12.5] | 651/1000 | 555 / 1775 |
| [12.5,13] | 627/1000 | 410 / 1460 |
| [13,14] | 74/125 | 427 / 1385 |
| [14,15] | 563/1000 | 1057 / 2072 |
| [15,16] | 511/1000 | 2390 / 3448 |
| [16,16.5] | 233/500 | 1077 / 2459 |
| [16.5,17] | 423/1000 | 630 / 1832 |
| [17,18] | 9/25 | 528 / 1256 |
| [18,19] | 39/125 | 870 / 1598 (WA_tail3; the FAIL at 81/250 in WA_tail2 is dropped) |
| [19,20] | 63/250 | 880 / 1530 |
| [20,21] | 1/5 | 443 / 1101 |
| [21,22] | 21/125 | 238 / 818 |

WA totals: producer 258,769 leaves, auditor **413,869**.

WB (`3b9cc85e`), 18 bins, covering [0,20]:

| Range (deg) | theta | leaves (producer / auditor) |
|---|---|---|
| [0,6] | 447/500 | 2503 / 3943 |
| [6,8] | 447/500 | 3806 / 6218 |
| [8,9] | 447/500 | 11256 / 15410 |
| [9,9.5] | 447/500 | 50847 / 70800 |
| [9.5,9.75] | 869/1000 | 12466 / 20366 |
| [9.75,9.9] | 853/1000 | 5913 / 14753 |
| [9.9,10] | 843/1000 | 4957 / 14375 |
| [10,10.25] | 41/50 | 8237 / 12344 |
| [10.25,10.5] | 793/1000 | 4122 / 7376 |
| [10.5,11] | 149/200 | 3106 / 5468 |
| [11,11.5] | 7/10 | 1289 / 3320 |
| [11.5,12] | 333/500 | 707 / 1808 |
| [12,13] | 309/500 | 695 / 1845 |
| [13,14] | 72/125 | 340 / 1196 |
| [14,15] | 111/200 | 342 / 1196 |
| [15,16] | 53/100 | 1538 / 2700 |
| [16,18] | 383/1000 | 390 / 958 |
| [18,20] | 27/100 | 1700 / 2602 |

WB totals: producer 114,214 leaves, auditor **186,678**.

The leaf counts differ because the two trees differ (the auditor uses an 8x8x8 chunk grid with sub-chunks).
Every orthant's y_1 lies inside its weight's covered range. The largest y_1 is 21 for WA and 20 for WB.

## 5. Scope and E1 control

- Scope: exactly the 60 orthants of `r04/spec_ZB.json` (`8030db1b…`). 38 of them are in no single run-03
  candidate cube (list: `claim_zb_v2.json` scope). These 38 are **not** additions to an accepted cover.
  The smallest y_1 is 19/2, so every orthant reaches outside CM9.
- E1: the source is `49d4f23:…/lp-branch/e1_rational_at_V.json` (`80517f41…`), byte-identical to the producer
  and audit copies. It is an actual packing at V (the audit checked this exactly).
- E1 lies outside all 60 orthants. The consolidation check re-verifies this exactly:
  - E1 has a square with min(|c|,|s|)/max(|c|,|s|) > 4143/10000 > sqrt2 - 1, so its tilt exceeds 22.5 deg.
  - That exceeds every y_1 <= 21.
- S_WA(E1) = 15.0991 <= 16 and S_WB(E1) = 15.0995 <= 16. E1 is never excluded.
