# Team B family registry — round 20260922-01

States: active / audit-pending / blocked / refuted / candidate. Families are
named for mathematical information, not for workers. Adversary = a worker who
did not author the object under audit.

| Family | Current lemma / object | Exact domain | New mechanism | Evidence / commit | State | Adversary | Next falsifiable test | Gap / reopening criterion |
|---|---|---|---|---|---|---|---|---|
| B-LP translation elimination | fixed-angle SAT disjunction -> LP -> Farkas dual on angle boxes | to be fixed by worker | pair-supported dual certificates with proved branch coverage | `lp-branch/` | BLOCKED by proved obstruction (LPSUPPORT, candidate) | `lp-branch-adv` done: SOUND with one repair (outside-G_S squares at (V/2,V/2)) | does a small pair subset give an infeasible branch set on a nonzero angle box at L <= V? | blocked if only an equivalent 17-angle problem results |
| B-DTL directional transversal | inherited DTL-DRAFT (r4 E2, unaudited) | angle-dependent direction, threshold, spacing | lattice transversal counting | `archive/.../r4_20260922/family-E2/` @ c91f22d; audit `dtl-audit/` | lemma SOUND-WITH-REPAIR; single-direction route BLOCKED (certified no-go <= 4.1); DTLCOMMON candidate | `dtl-audit` (done); `dtl-audit-adv` done: DTLCOMMON SOUND, no-go strengthened to 4.0822 | Facts 1-3, windows, strictness, container sections; reach on E1 tilts | promotion only after audit + replay of delivered files |
| B-DTL coupled incidence | multi-direction counting with shared identities | to be fixed by worker | coupled identities / Hall across directions / SAT on shared lines | `dtl-coupled/` | BLOCKED by own exact obstruction (DTLC): 4-direction chord relaxation feasible at 4.65 for E1-class tilts; reopening needs sign-aware concurrent probes or reduces to weighted points | `dtl-coupled-adv` done: witnesses SOUND; scope repaired; offset two-line rules identified as cheapest way past R_perp | exact abstract witness vs. certificate on a large-tilt domain | reopen single-direction bounds only with coupling |
| B-STRUCT decomposition / extremal | falsifiable minimal-packing lemma(s) | all packings / minimizers | contact/void invariants, compression, forced blocks | `struct-extremal/` | active: HALFVOID + MINRED candidates; 4 natural lemmas refuted by exact E1V variants | `struct-adv` done: HALFVOID and MINRED SOUND (no counterexample) | each lemma vs E1, FC1 20-box witness, PAIR-WITNESS | no renaming of G; no assumed contact graph |
| B-LARGE large/mixed tilts | large-band count/waste lemmas | tilts in a large band | second frame for tilted squares, wall-strip waste | `large-band/` | FRAME candidate (tilt < 37.8 deg forced in the frame); converged with B-STRUCT on wall-triangle waste; next ingredient = interface waste (owned by `struct-void`) | `large-band-adv` done: FRAME SOUND (margin 0.01383), cosmetic repairs R1-R4 | exclusion of a large-tilt domain passing E1 control | FC1 single-frame is exactly tight: new info required |
| B-M5 reflected probes, m >= 5 (conditional) | Hall/flow obstruction coupling two extras | <= 5 tilts > 1/64 rad, small max tilt | two-grid, two-direction capacity coupling | `m5-flow/`; source `research/master/reflected-probes-20260922/` @ c91f22d | active (conditional on RP4) | TBD | exact abstract incidence pattern vs conditional certificate | stays conditional until Team A + master accept RP4 |
| B-WP weighted unavoidable points (universal) | new certificate L' > 4.5625, or certified nu* ceiling | all packings (unrestricted) | continuum interval B&B; LP duality for the cap | `wpoint/` | active (opened mid-run: only unowned route that has produced an unrestricted bound) | TBD on first candidate | certificate at L' > 4.5625 vs exact fractional-packing cap | method ceiling <= ~4.64 if the premise holds, so cannot close G alone |
| B-STRUCT void budget | interface waste along flat edges of near-axis squares + frame waste | mixed configurations | charging scheme for forced void | `struct-void/` | VOIDBUDGET candidate (72.7% of E1V void certified); missing: inner-corner lemma, different-tilt interface lemma | `struct-void-adv` done: VOIDBUDGET SOUND (cosmetic R1-R3) | void lower bound vs exact E1V region voids | must stay below E1V's actual voids |

## Blocked / refuted routes inherited (do not reassign)

- All-seventeen-rotations-frozen MILP (retracted: big-M sign error, solver failures).
- Endpoint-phase lemma in pinned geometry (refuted by exact PAIR-WITNESS).
- Positive ambient Hessian trace as a universal prohibition (overclaim).
- 4.64 weighted-point cap as a universal closure (unreplayed premise).
- Single-frame box relaxation beyond 7.46 deg (exact 20-box witness).
