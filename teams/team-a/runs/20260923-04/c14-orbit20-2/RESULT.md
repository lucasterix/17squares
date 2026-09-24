<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — c14-orbit20-2

## Summary

# c14-orbit20-2: si 20 (holes {(1,1),(2,2)}) is closed for the strengthened relaxation R14 ^ X14 + W+ + S1 + S2 (CONDITIONAL)
The harness refused a REPORT.md write, so REPORT.txt is the report. Early interim notes are in out/REPORT_interim_backup.txt.

## Header
- **Claim IDs:** TEAM-A-R04-C14O20-SINGLES, -TILE2, -SI20, -PT0101x0202 (claim_*.json).
- **Family:** A-14, typed relaxation, constant orbit si 20.
- **Producer:** c14-orbit20-2, run 20260923-04, task A-20260923-007.
- **Base commit:** e07cb9d. The c14-orbit20 code is copied byte-identically (sha256 in COPIED_FROM_c14-orbit20_SHA256.txt).
- **Status:** candidate. Certificate checks are exact; every exclusion is CONDITIONAL.
- **Domain:**
  - 17 closed unit squares with disjoint interiors in [0,L]^2, L <= V = 11689/2500, viewed in [0,V]^2.
  - Boundary contact allowed; chords open; generic phases as in FOURTEEN.
  - Class C14^c(H), H = {(1,1),(2,2)}: exactly three unsigned tilts lie in (1/64, pi/4] (the T squares), the other fourteen are <= 1/64 (the A squares), and the hole set is constant.
  - Tilt domain: m = tan(t/2) in [1/128, 41422/100000], both signs, all positions.
- **Statement (SI20):** no admissible packing with L <= V lies in C14^c for the orbit si 20.
- **Dependencies:**
  - TEAM-A-R02-C14-TOK (e),(g) (candidate; Fix);
  - C14X sections 1-4;
  - the coupled rows (tc coupled, ch, pk:lc/hc) from xaudit-c14-orbit20 1.3 and c14r2-kernelA-coupled (candidate; O2);
  - Lemmas W+, S1 and S2 (xaudit SOUND). S2 is re-derived in S2_REDERIVATION.txt.
- **Not used:** WP147, CM9, F15, RC1, RP3/4, MP6/7, C13-TOK, RD-EXT, H16-R3, the const-0 certificates, and any float result.
- G, the interval 147/32 <= s_17 <= U and E1 are untouched.

## 1. Results
- **SINGLES (CONDITIONAL).** 14 single types are closed: 0102+-, 0201+-, 010B+-, 0B01+-, 020B+-, 0B02+-, 0B0B+-. Every T square therefore lies in cell 0101 or 0202.
- **TILE2 (CONDITIONAL).** The pair types (0101,0101) and (0202,0202) are closed for pp, pm and mm over [1/128, 41422/100000]^2.
- **SI20 (CONDITIONAL).** closure20.py finds 0 open multisets out of 1140.
- **PT0101x0202 (COMPUTED_RIGOROUS).** There is an exact point of the strengthened pair relaxation for (0101+,0202+) at m = (1/128, 1/128), with the best option of every disjunction at slack >= 0.137. That pair type is not closable, so pm is needed.
- **S2-NEEDED (COMPUTED_RIGOROUS).** There is an exact point of the wl+aa relaxation without S2 for (0101-,0102-) at m = (2/5, 2/5), with slack 9.2e-4. The S2 point certificate certs_point/pt_0101-0102_mm_m2-5_ta.json kills it.
- **Discovery (COMPUTED/HEURISTIC).** Under wl+aa, the cross pairs are float-feasible at (2/5, 2/5). The triple probes were inconclusive and were abandoned.

**Totals** (all verified by o20_verify.py, sha256 72f6a598...):
- 4854 boxes and 7,732,624 exact leaves.
- 1233 boxes and 1,933,609 leaves were computed; the rest are checked renamings.
- The smallest margin is 1.331e-7.

**Computed jobs** (strong = wl + aa on 11 diagonal pairs, plus ta where listed):

| Job | Strong | Boxes | Leaves | Min margin | Note |
|---|---|---|---|---|---|
| S_0102_p | wl,aa,ta | 44 | 1535 | 1.344e-4 | |
| S_010B_p | wl,aa,ta | 55 | 1334 | 3.488e-4 | |
| S_010B_m | wl,aa,ta | 50 | 1587 | 1.010e-4 | |
| S_0B0B_p | wl,aa,ta | 39 | 906 | 5.579e-4 | |
| H1H1_pp | wl,aa | 192 | 181,688 | | 163 are the e07cb9d records |
| H1H1_pp_ta | wl,aa,ta | 309 | 932,458 | | |
| H1H1_pm | wl,aa | 93 | 72,528 | | |
| H1H1_pm_ta | wl,aa,ta | 425 | 576,783 | | |
| H1H1_pm_tb | wl,aa,ta | 26 | 164,790 | | |

**Checked renamings** (every image re-verified from scratch):
- D (giving mm), H and DH of pp;
- DS, H and HDS of pm;
- D, H and DH of the singles.

## 2. Proof
1. **Types.** There are 18 types: a sign together with a cell label in {1,2,B}^2 in the live component J.
2. **Relaxation.** For one or two T squares of a packing, their centres, the A centres and the true tilts give a point of the coupled relaxation. Its rows are B1-B3, W+, pk, tt, tc, ch, aa (S1) and ta (S2).
3. **Certificates.** o20_verify re-derives every row exactly and checks every Farkas leaf, every option list and every spatial split.
4. **Symmetry.** Symmetries are used only through checked renamings. Label exchange is used only for same-type pairs.
5. **Coverage.** A type is closed when the union of its verified boxes covers the domain (exact dyadic test).
6. **Pigeonhole.** Singles leave only cells 0101 and 0202. Any three T squares in two cells put two in one cell, and all same-cell sign pairs are closed. The other hole set of the orbit is reached by applying the isometry to the packing.

## 3. Reproduction
- **Clean no-cache replay:** done, 4854 records, all PASS, 20 types COMPLETE, 0 of 1140 open. The commands are in REPORT.txt section 3.
- **Other checks:** exact_point.py --check, neg_controls.py (6 tampered certificates rejected) and e1_control2.py all PASS.
- **Derived certificates:** certs_derived (18 MB) can be regenerated deterministically by final_rename.sh.

## 4. Controls
- **E1:** E1 and B's exact E1 at V have 7 tilts > 1/64, so they are outside C14.
- **Kernel:** no non-author coupled kernel has checked these yet; it needs the wl, aa and ta families.
- **Row families:**
  - Singles use tc, ta and pk.
  - Pairs use tt, tc, ta, aa, pk and ch.
  - Everything is coupled.

## 5. Brief tasks
1. The tiling is complete. The cross pairs are not needed because the singles close.
2. Every certificate is verified.
3. si 20 is CLOSED (conditional).

## 6. Code changes
Producer changes only: float linearisation, lazy dead-option test and incremental child problems in o20_bnb, plus new o20_tile options. Diffs are in CHANGES.txt. The verifier is unchanged.

## 7. Gap
Candidate dependencies, a non-author audit and kernel, si 12, the moving orbits, and G.

## Status: theorem

### TEAM-A-R04-C14O20-SINGLES — CONDITIONAL

No admissible packing of C14^c({(1,1),(2,2)}) has a T square of cell 0102, 0201, 010B, 0B01, 020B, 0B02 or 0B0B (either sign): the strengthened coupled single relaxations (wl + aa(11) + ta) are infeasible for every m in [1/128, 41422/100000].

Domain: L <= V = 11689/2500 in [0,V]^2, boundary contact allowed, open chords, generic phases; exactly three tilts in (1/64,pi/4], constant holes {(1,1),(2,2)}; both signs.

Replay: `cd teams/team-a/runs/20260923-04/c14-orbit20-2 && O20_NOCACHE=1 /opt/homebrew/bin/python3 verify_jobs.py out/r.json certs_tile/S_0102_p certs_tile/S_010B_p certs_tile/S_010B_m certs_tile/S_0B0B_p $(ls certs_derived/S_*.jsonl.gz | sed 's/.jsonl.gz//')`

### TEAM-A-R04-C14O20-TILE2 — CONDITIONAL

The pair types (0101+,0101+), (0101+,0101-), (0101-,0101-) and their half-turn images (0202,0202) are closed: the union of verified certified boxes covers [1/128,41422/100000]^2 (label exchange for same-type pairs; DS, D, H, DH, HDS images verified from scratch).

Domain: C14^c({(1,1),(2,2)}), two T squares in the same hole cell, all positions.

Replay: `cd teams/team-a/runs/20260923-04/c14-orbit20-2 && /opt/homebrew/bin/python3 cover_union.py out/cover_replay.json out/replay_main.json out/replay_derived.json out/replay_derived2.json`

### TEAM-A-R04-C14O20-SI20 — CONDITIONAL

No admissible packing with L <= V has exactly three unsigned tilts in (1/64, pi/4] and constant hole set in the orbit si 20 = {{(1,1),(2,2)},{(1,2),(2,1)}}: all 1140 multisets of three (cell, sign) types contain a closed single or pair type.

Domain: C14^c(H), H in orbit si 20; conventions as above.

Replay: `cd teams/team-a/runs/20260923-04/c14-orbit20-2 && /opt/homebrew/bin/python3 closure20.py out/cover_replay.json`

### TEAM-A-R04-C14O20-PT0101x0202 — COMPUTED_RIGOROUS

Exact rational point of the strengthened pair relaxation (wl + aa(11) + ta) for cells (0101,0202), signs (+,+), m = (1/128,1/128); so this pair type cannot be closed by pair certificates.

Domain: One relaxation point (not a packing).

Replay: `cd teams/team-a/runs/20260923-04/c14-orbit20-2 && /opt/homebrew/bin/python3 exact_point.py --check out/exact_0101-0202_pp_m1-128.json`

### S2-NEEDED — COMPUTED_RIGOROUS

Exact point of the wl + aa(11) relaxation without S2 for (0101-,0102-) at m = (2/5,2/5) (min slack 9.2e-4); with S2 the point is infeasible (certificate with one disjunction ta:1:12).

Domain: Relaxation at one tilt point.

Replay: `cd teams/team-a/runs/20260923-04/c14-orbit20-2 && /opt/homebrew/bin/python3 exact_point.py --check out/exact_x0102mm_wlaa.json && /opt/homebrew/bin/python3 o20_verify.py certs_point/pt_0101-0102_mm_m2-5_ta.json`

### Lemma S2 re-derivation — PROVED

A T square (tilt box, sign) and an A square (tilt <= 1/64) with disjoint interiors satisfy one of 12 linear options with K=(1+W)/2, W = w_lo(1-eps^2/2) - |c-a|_hi eps.

Domain: All T/A pairs; SAT.

### E1 and negative controls — COMPUTED_RIGOROUS

E1 and Team B's exact E1 at V have 7 tilts > 1/64 (outside C14); six tampered certificates are rejected by o20_verify.

Domain: Controls.

Replay: `cd teams/team-a/runs/20260923-04/c14-orbit20-2 && /opt/homebrew/bin/python3 e1_control2.py && /opt/homebrew/bin/python3 neg_controls.py`

### Cross-pair discovery — COMPUTED

Under wl + aa (no S2), (0101,0102) mm/mp, (0101,0201) mm/mp and (0101,020B) mm are float-feasible at m=(2/5,2/5); triple probes with a wide third tilt box were feasible/open.

Domain: Float discovery at tilt points.

Replay: `cd teams/team-a/runs/20260923-04/c14-orbit20-2 && /opt/homebrew/bin/python3 disc_cross.py 60`

## Remaining gap

si 20 is closed only CONDITIONALLY on the following:
- C14-TOK (e),(g), a candidate;
- C14X sections 1-4;
- the coupled rows (tc coupled, ch, pk:lc/hc), whose derivation is still candidate (c14r2-kernelA-coupled);
- Lemmas W+, S1 and S2.

No non-author adversary has audited this run. No non-author coupled kernel implementing wl, aa and ta has checked the 4854 records. The verifier used is o20_verify.py, which was inherited from c14-orbit20 and not written by me.

Still open elsewhere: C14 si 12, the moving-hole orbits, all other classes of G, and the Lean objective.
