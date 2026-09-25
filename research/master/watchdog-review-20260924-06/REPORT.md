# Watchdog review 6: exact one-body implementation and orientation propagation

Baseline main a47d209bbf36ea30b27c2e99ee991197b7c73937.
Released heads read: A da46e1b33aff9da164d0d0b627428bba64d2efcc,
B a370306a4418ce1e31604e707b8e45576122a3d3. WIP branch excluded.
No checkout switch, team mutation, worker duplication or automatic merge.

## RR-045: ORIENTATION-PATH — admit as a proof ingredient

Read the whole original non-author audit and its independent finding/spot check
at B a370306a, together with the unchanged master proof at c73df17a. All eight
mathematical items are SOUND, with three explicit clarifications adopted here:

1. w(t)=cos(t)+sin(t) is strictly increasing on the whole closed interval
   [0,pi/4], though its derivative vanishes at the last endpoint.
2. The uniform box hypothesis is H_i >= sup over p in P_i of
   min(p_x,p_y,V-p_x,V-p_y); R_ij bounds the supremum over both centre boxes.
   The smaller container [0,L]^2 has the same lower-left origin. These are
   upper, not lower, bounds. Contact at distance one is allowed.
3. The rational seventeen-centre control excludes packings for L<=V; the
   displayed contradiction is to L>=5066/1033>V. The disk-feasible full
   34-dimensional box is distinct from the two-obstacle lens control, whose
   *centre* admits a disk but whose entire box is not disk-feasible.

The proofs supply the sharp SAT distance bound, a quarter-turn metric,
wall-to-angle and path propagation, uniform boxes, general-k mixed ranks, and
an all-angle forbidden lens. For seventeen squares the rank inequality itself
is the already accepted FC1-RANK; do not count it twice. The general form also
applies to N>=10 with k=4 (hence to eleven). The explicit centre-box control can
use CM9/H16W105 once its angle bounds are known; no residual class is closed.

Master checked the inequality directions and every analytic step, then replayed
the two unchanged independent exact checkers in an isolated clone. The first
uses clipping and exact Dijkstra; the second includes Minkowski facets/contact
controls, a separate chain execution and the box arithmetic. Replays and hash
comparisons are in REPLAYS.json. Finite controls support the analytic proof.

Decision: **admit ORIENTATION-PATH**, restricted to its quantified necessary
conditions and specified centre domains. Its use as cheap propagation is valid;
scaling distance information alone is already obstructed by admitted
JOINT-CEILING. No unrestricted bound, whole-k class or global cover changes.

## RR-046: Q4 software — admit fixed-input implementation with versioned R1 repair

Read B's full q4-sw-audit/AUDIT.md and q4-sw-audit-check/CHECK.md. Master also
read all of solver.py and rational_poly.py against the already admitted
FREE-SQUARE-Q4 theorem. The auditor independently derived the seven oracles,
replayed all seven controls under their original caps, and tested five specific
degeneracies. No cap occurred and every original status/witness/statistic
reproduced. There is no load-bearing solver or arithmetic-kernel objection.

The genuine finding R1 concerns only controls.py: after TimeoutExpired it
recorded INCONCLUSIVE but continued to later, potentially larger cases. That
violates the predeclared stop gate. Version 2 in the adjacent package adds
exactly the independently proposed and tested summary/break line. The solver
and kernel remain byte-identical. New runner bytes are compared directly with
the independent checker's generated repaired variant.

Master freshly replayed the non-author fault-injection test: timeouts at each
of the seven positions plus a no-timeout baseline, both original and repaired.
The repair launches no later case, records INCONCLUSIVE and persists the summary.
The tests use a subprocess stub, not another costly solver campaign. Master
also replayed the independent row, root/sign, witness and targeted-instance
checks, with the row test under a hard 60-second limit. No general solver was
reimplemented and no accepted control campaign was repeated.

Notes preserved:
- The second checker rejects the first auditor's CRLF allegation: the committed
  files have LF bytes; no normalization repair is needed.
- Never use -O. Rational string inputs, exact genuine frames and positive sides
  are the release contract. Floating-point input is not evidence about an
  intended different exact rational instance.
- A q_algebraic polynomial need not be minimal; always identify its isolated
  root. The general kernel was tested on irreducible quartics, but no positive
  geometric control forces an irreducible cubic/quartic witness. This is a test
  coverage limit, not an unproved geometric step in the admitted procedure.
- Full negative decisions with sixteen obstacles remain unmeasured and may be
  far too expensive for the current gate. The audit's cost extrapolation is not
  a runtime result. No global obstacle-parameter cover is provided.
- The original solver's audit-status strings remain frozen historical text;
  the registry and this release record determine the current status.

Decision: **admit solver.py/rational_poly.py for the fixed rational input
contract, together with the corrected version-2 control runner**. Classification:
software verification/infrastructure supporting an admitted proof ingredient,
not a new excluded geometric domain. Independent full bit-time audit remains
separate. Per-consumer relevance and stop gates remain mandatory.

## RR-047: proposed H16W*(107/100) consumer — no pilot launch

The mathematical conditional reduction is sound: if the strengthened mixed
model (15 widths <=107/100, one wide square, and a free disk whose centre has
wall distance >5479/10000) were excluded at L<=V, then H16-R3 would imply at
least three square widths >107/100. This would strengthen the current third
width restriction. It is a proposed target, not a proved exclusion.

The proposed cheap pilot has a serious selection defect, found by the
non-author checker and freshly checked by the master through its exact script:
- each saved `fails` array contains only the first 2,000 records, versus
  n_fail=111,430 and 48,537 in the respective capped runs;
- all 4,000 stored prefix cells satisfy px_hi<501347/1000000<5479/10000;
- their complete elimination by the new wall row is therefore predetermined;
  it provides no evidence about the unsaved failures or unexplored root.
- E1V tests the wall predicate but is not a same-model positive control (seven
  wide squares). The proposed full-rule positive control is not supplied.

Decision: **do not run the saved-prefix census or resume an 1150-second search**.
Do not treat the suggested replacement generator run as authorized. Reopening
requires a precise audited modified verifier, complete failure retention or a
predeclared sufficient histogram, and a genuine full-rule positive control,
plus a new informative gate. Prefer the already assigned independent interface
question for the many-tilt complement over a known-outcome prefix computation.
No bigger depth, threshold or budget is commissioned. This is a useful rejection
of an uninformative experiment, not a theorem that H16W* is false.

## RR-048: A's joint-audit resolver and queue-23 receipt

The new non-author resolver at 55b4f9e3 confirms R1-R4 of the previously admitted
joint/wall package. Its literal *set-distance* reading of the old registry
sentence is false: a tilted square touching a wall has set distance zero but
need not contain an axis unit square. Its centre-distance repair is essential.
The TeX always used centre distance, and a47d209's current registry already
explicitly says **centre**, with H>=1/2 and a coordinate-wall half-plane.
Thus the historical statement defect is resolved; no admitted proof is refuted.

The full dependency list, explicit SAT distance proof, open/interior convention,
changed-data audit separation, appended superseding reviews and exact rounding
provenance were already adopted in the last checkpoint. No repeated complete
joint-witness replay is justified. The new resolver supplies corroboration,
not a new model ceiling or bound.

A's queue-23 receipt is read completely: A-016's new short-neighbour adversary
is launched; consumer-design-v2 and C13 continue. The new short-neighbour proof
remains **pending**. A launch is not an audit verdict. The newly committed
consumer-v2 scripts are work in progress, with no released mathematical outcome;
no discovery script was run by the master.

## Before/after and next decisions

Bounds are unchanged: **461300/99853 < s17 <= U**. No breakthrough is admitted.
We have secured two earlier tools, repaired one stop-policy defect, and rejected
an uninformative escalation gate. Current A23 work is preserved. B21 receives
completed-audit/repair status and the explicit no-launch decision; B-011 and
independent RETRO construction continue. Separate bit-time and new skeleton
checks, consumer foundations and the previously recorded coverage integrations
remain pending with immutable inputs.
