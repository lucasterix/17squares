# Team B family registry — run 20260923-02 (queue revision 4)

Supersedes `../20260923-01/FAMILIES.md` (kept as history). States: active /
delivered / accepted / blocked / finished. Families are named for mathematical
information. Adversary = a worker who did not author the object. Paths are
relative to `teams/team-b/runs/`. Master-accepted at revision 4: WP147
(147/32), CM9, F15 (route I-X), RC1's analytic lemma.

| Family | State | Current object | Blocked scope (precise) | Reopening mechanism | Workers this wave |
|---|---|---|---|---|---|
| B-WP weighted unavoidable points | WP147 ACCEPTED (s_17 >= 147/32); WP-2 repair active | WP-2: `wp_adv_check.py --resume` trusts unsupported DONE records (forged-cache acceptance of a false empty certificate); fresh runs unaffected | pure point-weight certificates: neither the 4.64 cap nor the reported 4.65625 ceiling is accepted (no audited continuum premise) — the family is NOT declared closed; no decimal chasing | hybrid certificates adding line capacities / structural facts to the weights | `20260923-01/wp147-adv` (WP-2 producer, versioned files), `20260923-02/wp2-audit` |
| B-CM9X / grid structure and free disks | ACTIVE | H16-R3 (Corollary M: >= 2 squares of width > 5479/5000; ACCEPTED by master at queue revision 5; no repeat work); H16W WIP (15 narrow + 1 arbitrary square + free disk; exact candidate at narrow width 1029/1000 only) | the chord-grid labelling for widths >= 1.0958768 (tight sets T_k empty) — an obstruction to this mechanism, not a global impossibility; inscribed-disk-only arguments for >= 3 wide squares (15 axis squares leave two free unit disks at 467/100; 14 leave three at 23/5) | actual geometry of the extra square(s) inside the labelling (H16W); a structure lemma other than chord grids for tilts in (5.79, 9.03] deg | `20260923-01/h16w` (resumed), `20260923-01/h16w-adv` |
| B-STRUCT void budget / transversal integrality | ACTIVE | FRAME, HALFVOID, MINRED, VOIDBUDGET (both teams SOUND); VOID2 (internal SOUND-WITH-REPAIR); TRANSINT (internal SOUND); RTI WIP (first-order rays H0-H4) | TI/RTI relaxation levels H0-H4: exact first-order feasible rays (obstruct those levels only, not a smaller packing); local single-contact void lemmas (85.0% of E1V's void) | a new NECESSARY geometric constraint (finer actual-position / window rules); shared-square-identity coupling with proved non-double-counting (independent global/void route kept ACTIVE, no worker this wave) | `20260923-01/rti` (resumed), `20260923-01/rti-adv` |
| B-CONTACT E1 active set (reconciliation) | ACTIVE (new, bounded) | 22 (cons-e1local) vs 24 (rti) contact pairs | no active set may be shared between proofs before reconciliation; neither count alone supports a rigidity claim | — | `20260923-02/e1-contacts`, `20260923-02/e1-contacts-check` |
| B-CONS actual-packing construction | ACTIVE (persistent) | none below U; master replayed all 49 exact exports (feasible, > U) | none: failed searches exclude nothing; no identical-seed repeats | new mechanisms only; rules v2 (`20260923-02/CONSTRUCTION_RULES_v2.md`: no tolerance gate, near-U retention, pinned provenance) | `20260923-01/cons-class`, `20260923-01/cons-lpx` (resumed; labelled restricted), `20260923-02/cons-pt` (free route, new mechanism), non-author checks |
| B-LP translation elimination | BLOCKED (LPSUPPORT; both teams SOUND) | — | pair-supported angle-only certificates on boxes (hosting obstruction); an equivalent 17-angle problem alone is not progress | new positional domains from proved lemmas (e.g. R3/H16W labellings), a proved branch reduction, or a genuinely new exact certificate | none (cons-lpx uses fixed-angle LPs for CONSTRUCTION only) |
| B-DTL single-direction transversal | BLOCKED (no-go <= 4.0822) | DTLCOMMON (thin) | any single-direction count | coupled versions only | none |
| B-DTLC coupled probe rules | BLOCKED for container-free two-line rules; OPEN for container-aware rules | DTLWALL (internal SOUND-WITH-REPAIR) | R_perp at 93/20, R_off at 93417/20000 (anchored 46731/10000) | container-aware rules R_wall: exact witness below U or domain certificate | none this wave |
| B-M5 reflected probes (conditional) | FINISHED; domains inside accepted CM9 | M5..M12 | no count-only refinements inside the CM9/F15 excluded sets | only with a concrete use outside them | none |
| B-XA cross-audits of Team A | ACTIVE on request | fifteen-core Route I SOUND (delivered) | — | — | none pending |

Inherited retracted/refuted routes (do not reassign): the all-rotations-frozen
claim/MILP; the Hessian-trace prohibition; the endpoint-phase lemma; the 4.64
weighted-point cap as a closure; the single-frame box relaxation beyond 7.46
deg; CM9's pinned lower profile applied to unpinned squares.
