<!-- Materialized by the Team A spawner from the worker's structured final output (wf_7947573d-526). -->

# Objection resolution: resolve/corebar-audit-f0

- resolution: **repair**
- severity_if_defect: cosmetic

## Derivation

corebar-audit-f0: resolution of corebar-audit finding V14 (D1 registry dependencies, D4 review bookkeeping). Team A run 20260924-17. Object: COREBAR-CEILING, research/master/coreline-ceiling-20260924/ at 10e8a54. The harness refused a .md write, so the report is REPORT.txt.

RESOLUTION: REPAIR, for both parts. Both objections are confirmed. The proposed repairs are sufficient once refinements R1-R3 are added. Neither part is load-bearing.

0. PINS AND CONVENTIONS
- Status comes only from control/claims.json at 10e8a54:
  - COREBAR-CEILING: master-proof-audit-pending, with dependencies [E1, S2, FC1-RANK].
  - E1: inherited-exact.
  - ATC, C14-FOUND (the source of S1), S2, CM9, H16-R3, H16W105, FC1-RANK: accepted-master-audited.
  - ROTATION-ARC: master-proof-audit-pending.
- Bounds: 461300/99853 < s_17 <= U.
- Squares are closed and interiors are disjoint. g >= 0 iff the interiors are disjoint; g > 0 iff the closed sets are disjoint.
- check_v14.py is my own Fraction code and reads inputs with git show only. Nothing is imported from the producer or from the worker's audit_check.py.

1. D1 FACTS (COMPUTED_RIGOROUS, part A)
Each model row has one source:
- M1 (containment) and M3 (T-T disjointness): the definition of a packing.
- M2 (bars): ATC. It uses open chords, needs no count hypothesis and excludes lines through core edges.
- M4 (S1): C14-FOUND. The MASTER_LEMMAS lemma is a two-body statement with no count or container hypothesis.
- M5: S2. K = (1+W)/2 with W = w(1-eps^2/2) - b eps, w_lo = w and b = ||c|-|s||.
- M6 (widths and rank): CM9 (2289/2000), H16-R3 (5479/5000), H16W105 (21/20) and FC1-RANK. These need L <= V, and 2337/500 < 11689/2500.
- L < U: E1, since L < 4.6755 < U.

The five omitted sources (ATC, C14-FOUND, CM9, H16-R3, H16W105) are all accepted-master-audited.
- Precedent: ATC-CROSS lists [ATC, SHARED-ANGLE], and C14-SI20-FULL lists [C14-FOUND, S2].
- No criterion singles out {S2, FC1-RANK} from the other five. The current list is inconsistent: CONFIRMED.

2. SUFFICIENCY PROOF
Typing T: ten squares with |tau| <= 1/64, six with frame F and one with frame H. N(L') is the set of configurations satisfying:
- N1: closed containment in [0,L']^2.
- N2: the ATC open-chord rows on lines through the open core.
- N3: disjoint T-T interiors.
- N4: S1 on the 45 near pairs.
- N5: S2 on the 70 near-tilted pairs.
- N6: the CM9, H16-R3 and H16W105 width conditions and FC1-RANK.

Claim 1 (PROVED). Every admissible packing with typing T at L' <= V lies in N(L'). The sources, in order, are: the definition, ATC at the actual tau, the definition, S1, S2, and the four width theorems.

Claim 2 (PROVED). The witness W, with tau = 0, lies in N(L') for every L' in [2337/500, V].
- I recomputed items 1-6 in closed strict form:
  - wall minimum 337/250000000;
  - bar minimum 337/125000000 over 320 tests;
  - T-T, S1 and S2 minima positive (S2 minimum 9690073188110319/3001342794656000000000);
  - the same ten overlaps as the author.
- At tau = 0 each open chord lies in its closed bar, which is strictly disjoint from Q_j.
- Items 4-6 are literally N4-N6.
- For larger L', N1 only relaxes and FC1-RANK is monotone.

Claim 3 (PROVED). No argument using only N1-N6 can exclude L = 4.674 < U.

Dependency roles:
- Truth: E1 only.
- Relevance: {ATC, C14-FOUND, S2, CM9, H16-R3, H16W105, FC1-RANK}.
- The repaired list [E1, ATC, C14-FOUND, S2, CM9, H16-R3, H16W105, FC1-RANK] is complete. All entries are accepted, so the status is unchanged.

3. R1 (NEEDED): E1V-CONTACT (COMPUTED_RIGOROUS, part C)
Setup:
- Start from E1V (49d4f23) at L = V. It has the witness typing index by index.
- Move square 6 down by 299/20000000 to (12500187/25000000, 37500187/25000000).

Admissibility (exact):
- All 136 pair gaps are >= 0. The only contact is (2,6).
- The wall minimum is 187/25000000.

Failure of the closed reading:
- Closed V_2 and closed Q_6 share the point (12500187/25000000, 25000187/25000000).
- The closed bar margin is exactly 0, attained only at (2,V,6) and (6,V,2).
- S1, S2, T-T and the widths all hold.
- Sign control: a further 1/10^9 shift gives g = -1/10^9.

Consequences:
- TeX item 2 read with closed sets is NOT a necessary condition.
- The rows must be cited as necessary in their open or interior forms N1-N6, which the closed strict witness satisfies.

4. R2
- The registry domain sentence "exact contained-pair models fail" rests on check_scope.py, which imports exact_rotation.py (ROTATION-ARC package, pending). It is not part of the ceiling's truth.
- Handle it under D2: cite Lemma PW (a candidate) or mark the tooling as pending.
- Option (b), "explicit hypotheses", is sufficient for truth only. It must then list [E1] alone. I recommend option (a).

5. D4 (COMPUTED_RIGOROUS, part D)
- RR-20260924-033 has validity 'reported', contribution method_obstruction and potential_category null. Its German card says "Konkrete Grenze ..." and does not say "Kandidat".
- RESULT_REVIEW.md requires a conditional potential category. RR-20260924-019 complies, so the objection is CONFIRMED.
- R3: RESULT_REVIEWS.json is append-only, so the fix is a new superseding record, not an edit. It sets:
  - potential_category = method_obstruction;
  - a German card starting "Kandidat für eine nachgewiesene Grenze eines Ansatzes; Prüfung offen";
  - validity 'reported', or 'independently_audited_candidate' once this audit is consumed.
- RR-019 has the same shape and is compliant, so this is sufficient.

6. REPLAY
- Command: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-17/resolve/corebar-audit-f0/check_v14.py
- Expected output: "V14 RESOLVER PASS: 100 exact checks; registry omits ['ATC', 'C14-FOUND', 'CM9', 'H16-R3', 'H16W105']; E1V-contact closed-bar margin 0 with pair min 0; RR-033 potential null"
- CHECK_RESULT.json sha256: 1803933f6e7c990c40f84a5605beda129ac0627c6b5aaae43121767b4dce2d13.
- The run is deterministic and refuses -O.

7. RELEVANCE
- Validity stage: non-author resolution. This is verification and bookkeeping.
- E1 control: the E1V-contact packing is admissible, and nothing here claims an exclusion.
- Exact gain against ACCEPTED scopes: none. The bounds 461300/99853 < s_17 <= U are unchanged.
- New exact fact: the closed-set reading of the bar rows is not a necessary condition.
- Remaining gap: master admission of COREBAR-CEILING; D2; G and OPT.
- Proposed decision (master owns control/):
  - set dependencies [E1, ATC, C14-FOUND, S2, CM9, H16-R3, H16W105, FC1-RANK], with E1 as truth and the rest as row necessity;
  - add the open-form qualifier to the TeX and the registry statement;
  - handle the pair sentence under D2;
  - append a superseding RR record for D4.
- None of this blocks admission.
