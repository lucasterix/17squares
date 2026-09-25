# SHORT-NEIGHBOUR: admitted with versioned editorial clarification

Original mathematical package: c67467717d79c259102178184770efb7c2117c77,
byte-identical at a47d209bbf36ea30b27c2e99ee991197b7c73937.
Non-author audit: A 34c56c2d6d8a518fc4a844a044e201fcbbdf80e1,
`teams/team-a/runs/20260924-19/sn-audit/REPORT.txt` and `sn_audit_check.py`.
Master review: RR-20260924-052 in `../centre-stars-20260924/REPORT.md`.

The master read the original proof, the complete independent analytic report
and exact checker, and freshly replayed that checker unmodified in an isolated
clone. Its committed output was reproduced byte for byte. The numerical stress
sample was not rerun or used as evidence of a universal claim.

The versioned TeX adopts the auditor's clarifications without rewriting the
frozen original:

- E1: the one-neighbour-per-port conclusion is explicit in the lemma statement.
- E2: the face-length argument and disconnected-component summation are written
  out; bridges and small components are included.
- E3: face boundaries refer to each component's own embedding.
- E4: the finite common-frame interval implication used in the author control
  is stated explicitly; the auditor independently checked it directly.
- E5: the perturbation norm is explicitly the independent per-centre infinity norm.

Admitted scope: all finite unit-square packings, arbitrary rotations, strict
centre-distance threshold sqrt(5)/2. Four ports, degree four, no triangles,
planar edge bound, three-degeneracy, winding budget and the conditional lifting
theorem hold. Exact sharpness and centre-domain controls are admitted. The
auditor's enlarged triple radius 1/40 is an exclusion; disk separation remains
uniformly strict at radius 3/200. No triangle-area theorem, bipartiteness,
five-cycle exclusion, global embedding classification or scalar-bound gain.

All original evidence is preserved. The separate NOTCH and CENTRE-STARS
results remain author candidates and are not admitted by this audit.
