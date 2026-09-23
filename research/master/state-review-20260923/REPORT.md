# Comprehensive master review — 23 September 2026

Evidence snapshot: 21:03:25 UTC (23:03:25 CEST); remote heads re-fetched and
confirmed unchanged at 21:09 UTC. Team A: ef27daf3afa6ee52b64989992d8e0043e8d552b4.
Team B: f46032f36dea33642a9026a2b8c89e94507466d8.
Team B WIP: dd44866e6aca242d69547fc96dd212f84a411356.
PROVENANCE.json records every imported source and hash. WIP is read for research
direction, not promoted as delivered proof. This is a review of repository
evidence, not a claim that an external process is currently running.

## Main assessment

There is substantive, verified progress, including an improvement in the
unrestricted lower bound. There is no proof of the exact optimum and no
certified improvement of the upper construction. The accepted interval is now

**147/32 = 4.59375 <= s_17 <= U = 4.67553009360455095...**

The previous lower bound was 73/16=4.5625. The gain is exactly 1/32. The
remaining numerical gap is about 0.08178009360455, versus 0.11303009360455
previously, a reduction of about 27.65%. That percentage describes only the
interval width; it is not a measure of proof completion or of configuration
space covered. The upper bound is an exact construction (E1), with inherited
exact status; its optimality is the separate unresolved conjecture G.

## Master decisions at this checkpoint

| Result | Decision | What it establishes |
|---|---|---|
| WP147 | Accepted after master analytic/code review, two fresh complete replays and independent team audits | Unrestricted lower bound 147/32 |
| F15 / fifteen-core Route I-X | Accepted on inherited TKPG/TA1 foundations; elementary W1-W5 dependency discharged | At L<=V at least three tilts exceed 1/64 rad |
| CM9 | Accepted after master reread and two independent A audits | At L<=V some width exceeds 2289/2000, hence some tilt exceeds 9 degrees |
| RC1 | Analytic lemma accepted; production checker repairs remain separate | Every strict improvement admits a strict rational certificate at some larger rational side still below U |
| H16-R3 | Independent cross-audit delivered; final master proof/code review pending | Proposed: at least two widths exceed 5479/5000, hence two tilts exceed 5.79 degrees |
| C14 merged exclusions | Conditional candidate; dependencies and remaining cases explicit | 19/21 constant and 175/190 moving hole orbits, only in the exactly-three-large-tilts class |
| Actual construction exports | 49 freshly replayed by master, all feasible and all above U | Additional valid constructions and controls, no improved upper bound |

Here V=11689/2500. Unsigned tilts lie in [0,pi/4]. All accepted statements permit
boundary contacts. RP3/RP4/MP6/MP7 audits are delivered and are not restarted;
their recorded numerical domains lie inside the now accepted CM9 exclusion.
Their separate historical claims retain their individual pending master status.

### WP147

The master inspected the entire proof and both checkers. The repaired released
producer completed 2048/2048 tasks and 749512 nodes; the independent checker
completed 864/864 and 738338 nodes. Both fresh runs returned VERIFIED and exit
0, without cached results. The source bytes match released commit 65d74da and
the latest delivered Team B commit. Team A additionally delivered an analytic
audit, its own slope-based continuum checker and a non-author audit of that
checker. See ../wp-master-audit-20260923/REPORT.md for the acceptance chain.

New master objection WP-2 is separate: optional resume in B's independent
checker trusts external DONE summaries. An empty weighted set at side 5 can be
made to print VERIFIED with a correctly formatted fabricated progress record.
The fresh run rejects. This invalidates unconditional resumed-run acceptance,
not the two actual fresh replays or the bound. The exact counterexample is
committed and a bounded repair plus non-author audit is dispatched.

### F15

The entire fifteen-near-axis class is now closed, including its former F<=D
gap. Master replay of Route I-X checks 36/36 classes, 20844 angle-box pairs,
755924 exact Farkas leaves, 128 empty boxes and no errors. All 15 tamper
controls behave as required. The master accepted cross-audit finding F1:
only W1-W5 are needed from STRUCT, and they follow directly from containment,
separating axes and the accepted token/gap foundations. The disputed extra
STRUCT assertions and SC1 are not used in this route. The exact dependency
discharge and continuum reasoning are written in
../fifteen-review-20260923/REPORT.md. This is stronger than merely collecting
positive reviews of a conditionally stated certificate.

### CM9 and RC1: master proof review

For CM9 the master reread the full original theorem and both independent
reports. The five-chain identifies the SAME three interior squares; each has
width at least 1/(V-2-2/W). The chosen four probes give mass at least one to
every other square. Concavity gives the lower profile only for those three
pinned squares, and their six offsets sum identically to V-2q. Thus the
four-line mass is at least 14+B>4V, while disjoint open chords give at most
4V. Supporting lines, axis squares, equality in separations, both wall bounds
and probe order are covered. The positive rational margins and exact
9-degree comparison are consistent. Optional presentation edits P1-P8 do not
repair a missing premise; the pinned original remains unchanged. This closes
the pending analytic audit, not the mixed-angle complement.

For RC1 the master reread the full lemma and Team A's independent derivation.
Dilate any packing with L<U to a rational L' strictly between L and U, then
retain concentric unit squares. Their closed sets have positive pair and wall
distances. Density of rational centres and rational points on the unit circle
preserves these distances under sufficiently small perturbations. L' stays
fixed and below U. This proves the lemma, including initial contacts, and
neither assumes a rational optimum nor promises a finite exhaustive search.

The prototype's exact geometry and Sturm logic have positive code audits.
Its JSON guards, reference binding, exception handling and tests need the
specific delivered repairs. An isolated replacement of reference_U.json could
otherwise make a comparison use the wrong root. The master candidate replay
pins both the original checker and reference bytes and rejects duplicate keys
and unknown square fields; it is an audit wrapper, not the final production
repair. A separately developed, repaired Team A checker already exists on
their branch. The next queue asks for a consolidated immutable admission
release, not a rerun of RC1's proof.

## Construction search: actual work and limitations

Four substantially different completed formulations are documented. Counts
below are producer campaign counts, not a new master rerun of the searches.
Starts have very different computational costs and must not be added as if
they were comparable coverage units.

| Formulation | Executed work | Result |
|---|---|---|
| Free centres/angles, continuation and basin changes | 1259 starts, about 1.82 million local minimizations, about 3.5 CPU hours | Independently recovered E1's structure; 11 reported families below 4.70; 9 exact exports |
| Structured assemblies followed by free optimization | About 50100 starts, 18 campaigns plus refinement, about 7.3 CPU hours | Includes 27428 direct starts at L=4.674 with no feasible hit; 29 exact exports |
| Symmetry subspaces, symmetry release and compression | 231500 starts in the initial symmetry batches; seven batches in total | Further nonsymmetric families; 6 exact exports; no improvement |
| Labelled E1-local perturbations | 3621 runs, recorded budget about 9000 seconds | No certified descent; 5 exact exports; numerical first-order evidence only |

All **49 exact exports** were frozen from f46032f and replayed here using the
existing geometry kernel, with the exact reference hash pinned. Every one
passes 68 vertices and 136 pair checks and is strictly greater than U by exact
comparison. See master_candidates_replay.json and replay_candidates.py.
This is a fresh master replay, not another independently written kernel.
The 49 exports are not asserted to be 49 different geometric families.

The search has correctly remained outcome-open. It has not merely tested E1
or a fixed contact list. Nevertheless the reports reveal actionable issues:

* Some runners only freeze L<U-1e-9. Any apparent smaller value must be retained,
  even within that tolerance, together with near-threshold uncertain cases.
  Exact arithmetic decides whether it improves U. No missed improvement is
  established, but the current trigger could suppress one.
* Some symmetry runs use wall-clock schedules, omit runner hashes, and were
  followed by a change in deep_polish.js. Reproduced prefixes do not make the
  complete campaigns reproducible. Pin executable versions and use recorded
  deterministic iteration budgets where possible.
* Assembly budget/count discrepancies and the symmetry-family matching
  overclaim have audit corrections. In particular only five lowest values
  match the compared free-search list; 4.681689518562 is newly reported there.
* Raw logs of some searches are intentionally outside Git with hash manifests.
  A hash is an integrity commitment, not availability or a replay. Preserve
  manageable final candidates and adequate reproducible generation records.

The local first-order numbers do not prove nonlinear local optimality, much
less global optimality. A numerical zero or tiny dL cannot revive the retracted
all-rotations-frozen claim.

## Coverage: what remains

Write the ordered tilts as tau1>=tau2>=...>=tau17. The accepted necessary
conditions at L<=V now include tau1>9 degrees and tau3>1/64 radian. If H16-R3
survives final master review, it adds tau2>5.79 degrees. These statements combine
through sorted tilts; they do not assert that separately chosen witnesses
refer to different squares. H16-R3 and CM9 are complementary, not stronger and
weaker versions of the same result.

The C14 numbers cover only tau3>1/64>=tau4. Two constant orbits remain, si12
and diagonal si20, plus 15 moving orbits with 1223 reported open multisets.
The non-author and producer kernels agree on all 6461 decoupled jobs and
their 49.95 million leaves. Their si20 residual lists differ (88 versus 72)
because only the producer checks eight additional coupled jobs; si20 stays
open in both. This discrepancy does not invalidate the common excluded list,
but cannot be silently used to close the residual.

C14-TOK and C14X still need canonical master acceptance. The merged certificate
report describes about 525 MB of certificates retained locally rather than
committed. Master did not rerun that set. Before promotion, supply an accessible
immutable replay package or deterministic reconstruction; a manifest alone
does not suffice. Do not spend another large batch merely to reproduce already
verified decoupled jobs. Attack the remaining coupled geometry and hypotheses.

Even complete C14 would only force a fourth tilt above 1/64. It would not reach
E1-like configurations, which have seven such tilts. The domain with four or
more substantial tilts, and especially mixed tilts around 37-40 degrees,
remains the main global gap. There is no proved global reduction to E1's
contact graph, its neighbourhood or a complete finite contact catalogue.

## Work in progress: promising, not accepted

The last Team A delivery names c14r2, c14-orbit20, rd-zone-2 and c13-residual-2.
Team B's WIP checkpoint reports a count extension H16W with an exact candidate
at narrow width 1029/1000 and new labelled-rectangle constraints. It still
needs its assembled proof, immutable release and adversary. Its target width
5479/5000 has not been achieved in that checkpoint. Disk-only relaxation
witnesses are explicitly not packings.

RTI's WIP checkpoint reports exact first-order feasible rays for levels H0-H4;
finer levels are still being examined. This is evidence against those weaker
rigidity formulations, not a nonlinear smaller packing. The contact inventory
also differs from the local numerical report (24 versus 22 pairs); reconcile
indexing, contact definitions and zero multipliers before reusing a common
active set. New construction work cons-class and cons-lpx is assigned and has
WIP artifacts; it is not counted among the four completed campaigns above.

## Research direction and next delivery

1. **Team A:** preserve finished F15/CM9/WP147 audits. Concentrate existing C14
   workers on the exact remaining coupled cases and the dependency/availability
   gates; retain the independent C13 and large-angle routes. Consolidate the
   already proved admission repairs and continue independent candidate checks.
2. **Team B:** fix WP-2 in a bounded, independently audited patch. Continue the
   genuinely new H16W/RTI mechanisms and ongoing construction formulations;
   repair near-U freezing and campaign provenance. An exact feasible relaxation
   blocks only that relaxation; reopening requires an added geometric constraint.
3. **Master:** accept only the scoped results above; review H16-R3 next, then
   the C14 foundations and coupled-row verifier. Integration effort should now
   follow independent completed evidence, while research effort follows the
   surviving mixed-angle domain. No arbitrary worker quota is prescribed.

Queue revision 4 makes these directions durable at the next planning boundary.
Both teams' revision-3 receipts are confirmed in the frozen inputs. Revision-4
receipt is not assumed from the push. OPT, G, the complete standalone optimum
proof and the full Lean objective remain unresolved.
