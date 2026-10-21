# Team A family registry: DRAFT for run 20260924-02 (queue revision 6)

Drafted by worker `registry-draft` for the spawner to install in place of the stale
round-01 `teams/team-a/registry.json`. The machine-readable twin is `registry.json`
in this directory, checked by `check_registry.py`. This is bookkeeping only. States
and verdicts are copied from the producers' and auditors' files and from master's
canonical `control/claims.json` at `14a1856`. No mathematical judgement is added.

- Team head: `origin/codex/team-a` = `ae0e233`. The working tree also holds
  uncommitted output from running workers: run 20260923-04, the c14r2 kernel and
  shards, rd-zone-2 and c13-residual-2. That output is listed as running, never as
  evidence.
- Master-accepted: WP147, CM9, F15, RC1, H16-R3, C14-FOUND (the scoped C14
  foundations) and C14-O20-POINT.
- Interval: 147/32 <= s_17 <= U, with V = 11689/2500 > U.
- E1 is an actual packing at U < V and is never excluded.
- OPT and G are unresolved.
- Team-A-audited, master review pending: RP3, RP4, MP6, MP7.
- Candidates (CONDITIONAL when used): C14X coverage, C13-TOK, RD-EXT, S1-based
  closures, TEAM-A-R01-STRUCT, RP4O1, and the fifteen-core routes other than I-X.

State classes: **accepted** (by master) / **candidate** / **blocked** / **running** /
**interrupted** / **delivered** (audit handed over).

| Family | State | Current objects (commit) | Adversary verdicts | Next falsifiable test | Gap |
|---|---|---|---|---|---|
| **A-JX**: F15 fifteen-core closure, Route I-X | **ACCEPTED by master** (F15: at L <= V at least three tilts > 1/64). Master used I-X; W1-W5 discharged directly; disputed STRUCT claims and SC1 not used | F15 (`14a1856`); TEAM-A-R02-JX X mode, 36 classes, 755,924 Farkas leaves (`c6f8e6f`); STRUCT W1-W5 (`70ac1e4`); closure v1 (`7bac6d4`), v2 (`f18dba0`); cert release `team-a-certs-20260923` (`92c4878`) | xaudit-joint-x-decide SOUND. xaudit-closure-writeup SOUND, with GAPs repaired (fw5f0; pin-route2/3). closure-v2-check faithful. Team B xaudit-a-fifteen (`9bb200c`): Route I SOUND. Master fresh 36-class replay | none mathematical; keep the release round trip verifiable | C14 partly open; four or more large tilts (incl. E1) outside. Do not reassign F <= D |
| **A-FIFTEEN-ALT**: Route I-R, Route II (A-JOINT, Theorem J), Route III (A-CORE, B0/B1), full STRUCT, SC1U/SC1UB | candidate (master: no blanket acceptance of alternative routes) | JX-R, JOINT-TILE, CORE-* (`c6f8e6f`); pinned replays (`061367e`); STRUCT (`70ac1e4`); SC1U (`8a8f82d`) | all adversary-SOUND (xaudit-joint-x/joint-lp/core-plus-x, adversary-struct + verify-x5-repair, adversary-sc1u). SC1UB has no adversary | none scheduled (preserve) | promotion only on master request |
| **A-14**: C14, exactly three tilts > 1/64 | **foundations ACCEPTED** (C14-FOUND, C14-O20-POINT). **Coverage live / running**; full continuum NOT closed | C14-TOK/FOOT/M1PLUS/RED15 (`f505750`); C14P-BGA/PAT/WIT (`7bac6d4`); C14X W14/CONST/MOVE (`08b11ad`); **C14X-MERGED**: two-kernel decoupled closure of 19/21 constant (110/120 hole pairs) and 175/190 moving orbits, CONDITIONAL on C14-TOK/C14X (`cbdaffe`; bytes in release `92c4878`); S1/S2/W+ and C14O20-KILL (`e07cb9d`); round-2 mov-b (si 166, 168) and mov-c (si 182 decoupled; si 185 coupled only), producer kernel only (`e07cb9d`); C14RKS1: rank cut + reduced S1 (`00eafc0`); XH16-MAP (`ef27daf`) | xaudit-fourteen-core SOUND after repairs R2-21..23. xaudit-c14-hole-placement: 8 SOUND, HP-CLASS/PAT gaps repaired (fw5f1/fw5f2). xaudit-c14-struct-decide: W14, CONST, MOVE SOUND. Merge kernels agree on 6461 decoupled jobs. xaudit-c14-orbit20: S1/S2/W+/KILL SOUND; LOST GAP, resolver running. c14-rev5-lemmas: master rank cut and reduced S1 SOUND; its own new statements await adversary-rks1 (running). mov-b/mov-c await the non-author kernel. VBC14 has no adversary | c14-orbit20-2: certified full-angle si-20 tiling (same-cell, cross, triple) with S1/W+/S2 plus the rank cut. The exact test is the cross pair (0101,0202), which the rank cut alone provably does not close. Round-2 two-kernel merge of const12 (si 12), mov-a {30,138}, mov-d {4,136} and mov-coupled {8,111,112,120,123,155,186}, with byte release and exact coverage audit | open: si 12; si 20 (partial tiling); moving residual (15 orbits / 1223 multisets at `cbdaffe`, less the pending round-2 closures). Coverage is conditional on candidates beyond the C14-FOUND scope. Not a lower bound |
| **A-13**: C13 (R-C, exactly four tilts > 1/64) | candidates; **c13-residual-2 interrupted** (partial `e07cb9d`), resumed in run 04; working tree uncommitted | C13-TOK/AREA/AREA-RC/T15NU/NUFF1/NURP/FOOT (`7bac6d4`); C13R-RS/AREA/T12/WIT (`061367e`) | xaudit-thirteen-core SOUND (NURP conditional on RP4 argument). xaudit-c13-residual: 10 statements and 2 witnesses SOUND, 4 CONDITIONAL on C13-AREA-RC/C14P. AREA-EXT-XA has no adversary | c13-residual-2: hard RS profiles 0111, 1110, 0120, 0210 (exact witnesses, slack > 0.1013), three-hole patterns; outside the CM9 cube | R-C profiles with t1 > 11.18 deg that obey both budgets remain |
| **A-RD**: area/zone (RD-EXT; rd-zone-2) | RD-EXT candidate; **rd-zone-2 running** (interrupted, partial `e07cb9d`, resumed; uncommitted) | RD-ZONE/EMPTY/EXT/MAP (`061367e`): no packing at L <= V with all tilts <= 9 deg. This is a second, independent proof of the CM9 conclusion | xaudit-rd-area: ZONE, EMPTY, EXT SOUND (re-certified at 9 deg). MAP SOUND as conditional on BGA | rd-zone-2: exact zone/weight certificate on a domain OUTSIDE the CM9 cube, or an explicit obstruction | nothing beyond 9 deg certified; count-only decimals inside the CM9 cube are not coverage |
| **A-MOM**: full-square polynomial moments (master MOM, `1184c11`) | **core-only continuation BLOCKED** (revision 6; no degree-only escalation when exact S1/TC/TT already make the pieces disjoint). **Full-square continuation CONTINGENT** on a concrete useful certificate. mom-audit running | MOM (master-proof-audit-pending); briefs `mom-audit/`, `mom-fullsquare/` (`ae0e233`) | pending: mom-audit (non-author). Master's two arithmetic formulations are not independent authorship | mom-audit items 1-2 (inequality, normalisation, rational integrals, rounding, radius 1/65536, E1 control, no coverage beyond S1, core-only implication). If recommended: one full-square shared-angle or interval-consistency experiment | no new coverage; no global ceiling from a failed finite-degree search |
| **A-SANITY**: falsification / class threshold | delivered | FCUB PROVED (class threshold <= 4 + 1/sqrt2), FCS-EXACT-RATIONAL, FCS-SEARCH HEURISTIC (`7bac6d4`); E1 exact at U (`8a8f82d`) | xaudit-fifteen-core-sanity SOUND; e1-exact-at-U SOUND | none (si-20 actual-packing search lives in A-14: C14O20-SEARCH, 320 runs, none <= V) | searches certify nothing |
| **A-ADMIT**: admission | RC1 **ACCEPTED**; release v1 and its check **running** (run 04, uncommitted) | rc1-audit, admission-audit + f0..f3 (`8cff644`); admit_indep_R2, CANDIDATE_CHECK_TOOL (`dad9678`) | RC1 SOUND. Geometry/Sturm SOUND, guards repaired. adversary-admit exit-0 SOUND (~23k decisions). RC1REPAIR SOUND. admission-release-check pending | v1 acceptance-path/regression check, including replaced-reference rejection; exact checks on any immutable B candidate | tooling only; no packing below U known |
| **A-RP**: RP3/RP4 audit; RP4O1, O1R | delivered; master review pending; no repeat | RP4_AUDIT_VERDICT (`1f4f661`); RP4O1 (`dc6dba0`); O1R (`f505750`) | three adversaries SOUND; adversary-rp4o1 SOUND conditional; adversary-o1r SOUND | master review only | domains inside CM9 |
| **A-MP**: MP6/MP7 audit | delivered; master review pending | mp-audit-analytic/replay (`8a8f82d`) | SOUND / SOUND; MPREPLAY has no dedicated adversary | master review only | domains inside CM9 |
| **A-COVMAP**: coverage map | v2 delivered; **v3 running** (uncommitted) | coverage-map-v2, 7866 exact checks (`061367e`); COVMAP3 (run 04) | v3 audit not yet assigned | v3 checker + mutation controls, then a non-author audit; E1 must stay unexcluded | profile-level over-approximation only |
| **A-CHAIN**: fresh audits of inherited results | delivered | TKPG, TA1, SC1, FF1, SOLUTION.tex repairs, shared route inputs (`8a8f82d`) | all SOUND; repairs R2-04..17 in APPROVED_EDITS.md. FC1TWO has no adversary | master integration of APPROVED_EDITS.md | thin margins (~1.36e-5, ~2.3e-6) must not be perturbed |
| **A-XB**: cross-audits of Team B | delivered, except WP-2 waiting | HALFVOID/FRAME/MINRED/VOIDBUDGET, LPSUPPORT, DTL family (`8a8f82d`); WP147 analytic/replay/kernel audit (`931d296`); WP-1 vs B `65d74da` (`8cff644`); WP147 v2 vs `5849d32` (`86881f7`); H16-R3 vs `370fcae` (`ef27daf`) | all SOUND, with the wording/scope repairs on file. WP-1 RESOLVED. WP147 v2 REPAIRABLE (cosmetic). H16-R3 SOUND (then master-accepted) | WP-2 (A-20260923-008): per-path verdict + forged-cache control after B's pinned repair | waiting on Team B. ER6 is audited by B, not A |
| **A-CM9-AUDIT** | **ACCEPTED by master** | cm9-audit-analytic/replay (`31385c8`) | SOUND / SOUND | none | widths > 2289/2000 outside CM9 |

## Blocked / refuted routes (do not reassign)

- Inherited: the endpoint-phase lemma and phase-only barriers (PAIR-WITNESS);
  "both exceptional tilts large"; the uniform 0.0115 slack; `4 eps` atom excess as
  a lemma; the frozen-rotation MILP; the Hessian-trace prohibition; the 4.64 cap
  (the 4.65625 cap is not accepted either); single-frame boxes beyond 7.46 deg.
- "Kill by cores" in general; `R_core` without vertical positions; family C's C2
  as literally stated.
- TKPG's one-constant-missing-index step for fourteen cores. For thirteen cores:
  the C13-TOK negatives and the K-part of C14-TOK(h).
- VOIDBUDGET Corollary 5 as a C14 mechanism (VBC14).
- **MOM core-only continuation by degree escalation** (revision 6).
- No repeat assignments: F <= D; the RP3/RP4/MP6/MP7/CM9/RC1/WP147 audits;
  count-only decimals inside the CM9 cube.

Recorded exact obstructions (relaxation level, not packings):
- the rank cut does not close si-20 (0101,0202);
- the coupled si-20 R14 ∧ X14 witnesses (killed by S1/W+);
- the C13 hard RS profiles.

## Pending audits

These are listed in `registry.json`:
- MOM (mom-audit);
- C14RKS1 (adversary-rks1);
- the round-2 closures (kernelA-coupled, then the merge);
- the LOST resolver;
- c14-orbit20-2 and its adversary;
- the c14-dep-audit handoff;
- ADMIT-V1 (release check);
- COVMAP3;
- WP-2 (waiting on B);
- RP/MP master review;
- candidates with no dedicated adversary: SC1UB, FC1TWO, AREA-EXT-XA, VBC14,
  MPREPLAY.
