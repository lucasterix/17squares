# RR-109--111: angle cost admitted; explicit small-angle draft; remaining deliveries

27 September 2026. Baseline 8e161af92f12a788f4631bea47c61ace755f8db3.
The package directory retains the date when the new proof was first written.
Bounds remain 23099/5000 < s17 <= U. No optimality or full k7 closure.

## RR-20260927-109: ANGLE-COST admitted, including the clipped linear corollary

Producer: master 7dde34e3a0899fae129b91312019b5502f7942d4.
Audits: Team A 844153d3710d2ef0a13649e450917d1ebfd76c18, run 20260925-18.
The master read the full cost-angle report, adversary-core report, and separate
non-author audit of the auditor additions. The original analytic proof was
reconciled: correct concavity direction and orientation metric; Heron lowering
stays inside [1,2]^3; the clipped derivative has sign t(H0+sigma^2), with a
positive denominator throughout its interval; closed boundary cases are covered.
The complete unchanged small exact control script was inspected and freshly
replayed. All 1209 actual rational triples pass. These are controls, not the
continuum proof; its finitely sampled polynomial identities were also derived
analytically in the proof and audit. The script does not signal failure by exit
code, so admission checked the exit code AND final ALL PASS AND absence of FAIL
AND zero violations explicitly. See ANGLE_REPLAY.out.

Accepted: f(epsilon)=((1+cos epsilon+sin epsilon)/2)^2 gives
q>=sqrt(4f-1)/4 for every packed non-collinear triple, with arbitrary frames and
contacts; some edge>=sqrt(2) gives q>=sqrt(1+3f)/4. Hence spread>=pi/8 gives
q-1/2>1/52, without a diameter restriction.

The separately audited corollary is also admitted: on the CLOSED clipped
domain and epsilon>0, q-1/2>epsilon/10, improving the previously admitted
coefficient 1/164 on that same domain. The proof rationalizes the radical and
uses concavity f-1 >= (2sqrt(2)-1)epsilon/pi. Bounding sqrt(1+3f)<47/20,
sqrt(2)>1414/1000 and pi<22/7 gives coefficient 9597/95700, exceeding 1/10 by
9/31900. All directions and the strict epsilon>0 condition were checked.

Boundary repair retained: the remaining unevaluated range for this result is
0<epsilon<=epsilon_star=(1/2)arcsin(5-2sqrt(5)) ONLY when every edge is STRICTLY
less than sqrt(2). An edge equal to sqrt(2) belongs to the clipped domain.
The new master draft below is not an admitted closure of this gap.

Category: proof ingredient / verification, master accepted. Consumer: distinct
unconsumed large-spread triangles contribute >1/52 each to E_rem; clipped faces
have the improved linear cost. Neither result forces these faces to occur.
No scalar gain. Residual connectivity, forced spread and boundary accounting
remain separate. No repeat original audit or control run requested.

## RR-20260927-110: new complete author proof of effective rigidity

QUADRATIC_SECTION.tex proves the candidate inequality q(T)-1/2 >= epsilon^2/32768
for EVERY packed non-collinear triple, all orientations, contacts and diameters.
QUANTITATIVE_RIGIDITY.tex embeds the admitted earlier proofs in one compilable
full-English file and appends the new argument. This is not a proof of OPT.

New mechanism: near equality either provides a nearly unit centre pair, whose
geometry forces all frames close by a robust two-square rectangle argument,
or places the triple in positive ports. Retaining slack in all eight separating
branches gives epsilon<=140(2Delta-1) in the latter case. The nearly unit pair
case gives epsilon<101 sqrt(2Delta-1). Long-edge triangles use admitted CLIPPED-ETA.
Thus no compactness-only unknown constant remains at author-proof level.

The path consequence is explicit: for each component C of any remaining face
set, E_rem >= (1/32768) sum_C Theta_C^2/(v_C-1). A shortest edge path uses at most
one edge of any chosen triangle; its charges are distinct. This statement never
reuses cap excess already consumed in a boundary cancellation. It applies to
any square count, including 11, without claiming those optima.

Evidence: master analytic derivation and cached LaTeX compilation, NOT an
independent audit or formal verification. Candidate proof ingredient, pending
A030. Constants are intentionally weak. A positive spread is not forced by this
statement; components can differ; quadratic cost alone cannot pay a linear
small-angle cap deficit. It changes no bound and excludes no full global class.
No breakthrough label is justified before audit and a useful global consumer.

## RR-20260927-111: delivered results and exact continuation points

A44 receipt at d7028d0640dd02ae02c049ec1afb9f8f7b4669ec and A029 delivery at
844153d3710d2ef0a13649e450917d1ebfd76c18 are confirmed. The latter also reports
PARALLEL-CAP and CAP-LINEAR-OBSTRUCTION plus a four-square interior-apex embedding.
Their adversary reports were read, but the complete separate original lens and
control integration remains a master task. They are NOT promoted by RR109.

B35 receipt and completed B015 delivery are at
b11d08c9459bd23dac81f1cb670b40ecacc98058. The v2 summary and v3 errata were read;
the original v1 reduction was read earlier in this same working chain. They
report a sound stripcut audit, a rounded-square cap reduction, several complete
subdomains, an exact obstruction to the single-shift bound at t=2/7,y=20/401,
and a degree-12 Sturm certificate for the main region-II case. Full original
v2 analytic proof, independent audit and replay integration remain pending.
P1, P2 and P3 remain OPEN; P1 includes y>1/2, where the suggested square root
sqrt(1/4-y^2) is undefined. The obstruction is to the stated single-shift
relaxation, not to F<=1/64 or to actual square packing. No global charge exists.

Decision: do not restart delivered A029 or B015 workers. Preserve all evidence.
A030 receives only the new effective-rigidity proof for a bounded independent
analytic audit. Master next reads the original cap/strip reports and repaired
v2 case split, before any new cap continuation. All older pending and deferred
reviews, including SI4, remain. New solo/* branches are not named team-round
branches and have not been reviewed or counted as team deliveries.
