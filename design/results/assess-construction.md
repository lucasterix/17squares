# Result: assess:construction

## area
Upper-bound / construction track: E1 (Bidwell 1997/98), RC1, the construction search campaign (open-search-20260923, construction-gate-20260925, Team B cons-* runs, RETRO, SN-REDOCK), and whether E1 is known to be a local optimum

## detailed_summary
WHAT E1 IS (checked independently). E1 comes from the legacy workspace (archive/legacy_workspace/SOLUTION.tex, root_exact2.py, root_exact3.py). The 22–25 Sep effort inherited it and did not produce it. I rebuilt it from the published formulas in my own 120-digit mpmath code, with my own separating-axis test (scratch: .../scratchpad/ub/work/e1.py, check1.py).
- Parameters: t0 = 0.46838145952353194203…, w0 = 0.33094867472273991043…, L = 4.675530093604550951634111270483…
- Containment: all 68 vertices lie in [0,L]^2. The 29 wall contacts are exact zeros; the smallest positive wall margin is 0.58328.
- Disjointness: all 136 pairs are separated. Exactly 22 pairs touch. The smallest non-touching gap is 0.023161 (squares 4,5).
- The degree-18 polynomial P_L vanishes at L to 1e-104.
- I also replayed the exact number-field certificate (root_exact2.py and root_exact3.py, copied to scratch, run with a local sympy). Both passed: 243 strict and 29 zero wall margins, all 136 pairs certified, P_L(L) = 0 exactly in K, P_t and P_L irreducible, one root in [4.6755, 4.6756].
- The "24 versus 22 contacts" discrepancy flagged in the repo is resolved. The certificate counts pairs (1,9) and (12,14) because their first-found separating line has a zero vertex quantity. Another line separates both pairs with gap at least 1.1, so they are not contacts.

STRUCTURE.
- 10 axis-parallel squares form a boundary frame:
  - corners 2, 1, 14, 11;
  - left column 2-6-15-1, with gaps 0.1135 and 0.562;
  - bottom row 2-9 | 12-11, with a gap of 0.676;
  - right side 11-16 and 14;
  - top row 1-10-14.
- 6 squares share angle θ = 50.1950410202°, i.e. an unsigned tilt of 39.805°. In their own frame they form a sheared 2×3 block:
  - the upper row 3-8-0 is a face-to-face contact chain;
  - 13, 4, 5 sit directly below 3, 8, 0 (face contacts), with gaps of about 0.024 inside the lower row.
- Square 7 sits alone at 36.6237863834°, i.e. 13.57° away from the block orientation. It is wedged in the upper-left pocket against 1, 15, 10 and 8.
- So k = 7 tilts exceed 1/64 rad. This holds along the whole free family: the rattler 9 can tilt by at most about 1e-3 rad.
- L is fixed by a diagonal width chain in the block direction u = (cos θ, sin θ): the corner (0,0), squares 2 and 6 (corner (1,2)), squares 3, 8, 0, then corner (L−1, L−1) of square 14. This gives L(c+s) = 3 + 2c + 3s. The contacts of square 7 then pin θ.
- The chain alone would allow about 4.56 at θ ≈ 27°. The value is therefore set by the interplay of the chain and the pocket, not by the chain alone. dL/dθ ≈ 0.70 per rad, matching Team B's C1 slope of 0.708.

FIRST ORDER AND RIGIDITY (checked independently, in floats, with scipy HiGHS).
- There are 22 contact pairs. Nine face-face pairs have two tight separating lines, and two corner contacts have four. That gives 8192 branch selections, which collapse to 512 distinct linearisations, matching Team B.
- In all 512, min dL = 0, so the container cannot shrink to first order.
- A minimum-sum stress has multiplier sum 5.2363655 and smallest positive multiplier 0.00498. Both match the legacy exact stress exactly.
- With dL = 0, only these can move to first order: square 2 (+x only), sliders 4 and 13, and rattler 9 (translation and rotation).
- Stress can be carried by every square except 9. In particular, sliders 4 and 13 bear load: deleting them creates a first-order descent of 0.30.

My new observation (strut elimination):
- Squares 4 and 13 are struts:
  - square 4 sits between the corner (L−1, 2) of 16 and a face of 8;
  - square 13 sits between the corner (L−2, 1) of 12 and a face of 3.
- Replace each by the implied point-to-face-segment distance ≥ 1. This is valid locally because the perpendicular feet lie inside the faces, at offsets 0.213 and −0.196 from the face centres (half-length 0.5).
- After dropping 9, the reduced 13-square system has 32 branches. In every one, the only first-order L-preserving motion is the one-sided slide of square 2.
- The sharpness constant is dL ≥ 0.0135·max|d_j| (j ≠ x2). The weakest mode is rotating square 7, consistent with Team B's scan slope of 0.0148 per rad.
- Hence E1 should be a sharp (first-order) local minimum modulo its free motions, with no second-order analysis needed.

WHAT THE REPO ACTUALLY ESTABLISHED ABOUT LOCAL OPTIMALITY.
- Current ledger: the legacy exact stress for one branch (Corollary cor:firstorder) and Team B's float first-order data (cons-e1local; it says "Second order: OPEN").
- The master told workers not to infer local optimality.
- The pre-effort archive has an exact local certificate, LOC (archive/packing17_proof_7pc6f5x7/control/REGISTRY.md §E; reviews/master_20260922/replay_local.py):
  - 132 identities in K cover 1024 reduced branch assignments;
  - scope: an l∞ box of radius 6e-6 in the 48 coordinates other than square 9's;
  - it proves L ≥ U there;
  - I replayed it in scratch: PASS in 3 s.
- But its closure chain was never written (audit objection 5c accepted), it was "retired", and it is not in control/claims.json. The repo therefore has an almost-finished but unused local-optimality proof, with a useless radius.

RC1. The lemma is correct but standard (uniform dilation of centres gives strict margins; rational points on the unit circle are dense). It is admission infrastructure only and guarantees nothing about finite search.

CONSTRUCTION SEARCH.
Legacy phase (before the effort):
- 36,905 local minima and 255,694 fixed-side relaxations;
- a fixed-side falsification probe at L = U − δ (δ from 1e-3 to 1e-9): minimum violation ≈ 0.286δ.

During the effort, about ten Team B formulations ran, roughly 35 CPU-hours in total:

| Run | Scale | Budget / note |
|---|---|---|
| cons-free | 1259 starts, 1.82M minimisations | 3.5 CPU-h |
| cons-assembly | about 50,100 starts, 27,428 of them directly at L = 4.674 (0 feasible) | 7.3 CPU-h |
| cons-sym | 231,500 symmetric-subspace starts | about 4.9 CPU-h |
| cons-e1local | 3621 E1-local branches | — |
| cons-pt (parallel tempering) | — | 3.1 CPU-h |
| cons-infl (Gensane–Ryckelynck comparator) | 9000 starts, 2 U hits; about 25–30× less efficient than the free route | — |
| cons-class, cons-lpx, cons-frame | — | restricted and/or E1-seeded |
| cons-obst | 1.5e9 evaluations | — |
| RETRO (calibration) | rediscovered Ellsworth's Dec-2025 n = 28 record in 1/300 starts; 0 hits at n = 29 | 2.1 CPU-h |
| SN-REDOCK pilot | failed its own scramble gate, 0/100; the track was then closed | — |

Outcome of the search:
- Every result was ≥ U. Hundreds of exact decisions (dilation, rational form, Sturm comparison) agree.
- The near-U catalogue is: U; 4.6776482950 (already public, Burns 2026); 4.678575; 4.678926; 4.680125 (Cantrell's 2023 symmetric packing); 4.681690; and a new 4.69656, which is above U.
- No new structure below 4.70 beyond what was already known.

Defects:
- small budgets and 30-minute batch caps;
- a kernel shared across formulations;
- runner bugs:
  - GR comparator v1–v3: angles grew to 1e18;
  - an RNG seed defect;
  - freeze gates set at U − 1e-9;
  - logging of only the first L key;
  - wall-clock schedules;
- SLP polishing with a single separating face per pair;
- a false legacy claim that every symmetric family bottoms out at 4 + 1/√2. Cantrell's 4.680125 and cons-sym's 4.68039 refute it.

The upper bound did not move: 0% of the gap U − 23099/5000 = 0.05573 was closed by construction.

## results
- {"id": "E1", "statement": "17 unit squares fit in [0,U]^2, U = unique root in (4.6755,4.6756) of an irreducible degree-18 integer polynomial P_L. Data lie in K = Q[t]/(P_t), t0 ≈ 0.46838. Ten squares are axis-parallel, six are at 50.195° (unsigned tilt 39.805°), square 7 is at 36.624°. There are 22 contact pairs and 29 wall vertex contacts.", "relevance": "imported-external", "validity_assessment": "Correct. I verified it independently with 120-digit mpmath and my own SAT code: all margins ≥ 0 and P_L(L) ≈ 1e-104. I replayed the exact K-certificate (root_exact2.py and root_exact3.py) in scratch: PASS, irreducibility confirmed, a single root in the interval. The 24-versus-22 contact discrepancy is explained by (1,9) and (12,14): each has a zero vertex quantity on a non-maximal separating line but gap ≥ 1.1.", "importance_for_optimality_proof": "Essential as the matching construction. U is irrational of degree 18 and the optimum is asymmetric, so any proof must end in an exact algebraic local argument; no rational slack is available at U.", "novelty_assessment": "The packing is Bidwell's (1997/98), based on Hämäläinen's 1980 packing. Ellsworth's public list already shows 4.67553009360455 with a degree-18 lock icon. The exact number-field certificate is a good independent verification, not new mathematics. It was also produced before the 22–25 Sep effort (legacy workspace).", "repo_status": "inherited-exact; 'not newly audited during migration' (control/claims.json). U is referenced through research/master/open-search-20260923/reference_U.json."}
- {"id": "E1-FIRST-ORDER", "statement": "In all 8192 separating-line selections (512 distinct linearisations), min dL = 0: E1 is a KKT point. With dL = 0, only square 2 (+x only), squares 4 and 13 (slides) and square 9 (rattler) move to first order. An exact stress exists (sum 5.2363655, smallest multiplier 0.004984).", "relevance": "structural-lemma", "validity_assessment": "Confirmed independently (scipy HiGHS, floats): 512 distinct systems, min dL = 0 in every one, the same movable set, and stress sum and smallest multiplier matching the legacy exact values to all printed digits. The legacy remark lists only 11 rigid squares and omits 5 and 14, which are also rigid; this is a harmless slip.", "importance_for_optimality_proof": "Needed as the local endgame. On its own it is not local optimality.", "novelty_assessment": "The legacy exact stress is from before the effort. Team B's cons-e1local (23 Sep) re-derived the branchwise first-order data.", "repo_status": "Legacy SOLUTION.tex Prop. stress (exact for one branch). Team B teams/team-b/runs/20260923-01/cons-e1local/REPORT.md (float, all branches; 'second order OPEN')."}
- {"id": "LOC (archive)", "statement": "Exact local minimality: with the 48 coordinates other than square 9's within an l∞ radius of 6e-6 of E1 (plus its 8 dihedral images), every packing has L ≥ U. Evidence: 132 exact identities in K covering 1024 reduced branch assignments, plus constants D=7, C=8, Lip=12.", "relevance": "structural-lemma", "validity_assessment": "Plausibly correct. I replayed archive/packing17_proof_7pc6f5x7/reviews/master_20260922/replay_local.py in scratch: PASS, 132/132 identities. However, the closure/bootstrap inequality was never written out (audit objection 5c accepted), so it is not a complete proof. The radius of 6e-6 is far too small to hand off to any global method.", "importance_for_optimality_proof": "High in principle: a global branch-and-bound cannot close the E1 neighbourhood without such a lemma. It needs a written closure and a much larger radius.", "novelty_assessment": "New. It predates the 22–25 Sep effort and was dropped from the current ledger ('retired').", "repo_status": "Archive only (control/REGISTRY.md §E). Absent from control/claims.json. Team B, apparently unaware of it, calls second order open."}
- {"id": "STRUT-REDUCTION (my computation)", "statement": "The sliders are struts: 4 lies between corner (L−1,2) of square 16 and a face of square 8; 13 lies between corner (L−2,1) of square 12 and a face of square 3. Near E1 they can be replaced by the implied constraints dist(corner, face segment) ≥ 1, which are valid because the perpendicular feet are interior (offsets 0.213 and −0.196 from face centres of half-length 0.5). After also removing rattler 9, the reduced 13-square system has 32 branches. In each, the only L-preserving first-order motion is the one-sided +x slide of square 2, and dL ≥ 0.0135·max_j|d_j| over all other coordinates. The weakest mode is rotating square 7.", "relevance": "structural-lemma", "validity_assessment": "Numerical (floats, LP), done by me in scratch scripts strut.py and sharp.py. It agrees with Team B's measured scan slopes: θ7 at 0.0148 per rad and the cluster angle at 0.708 per rad. The implied-strut derivation is elementary: separation by the strut's two parallel edge lines gives a width ≥ 1, and max-min over directions equals the point-to-segment distance.", "importance_for_optimality_proof": "It turns local optimality into a first-order, exact-arithmetic-certifiable statement (sharp minimum modulo explicit free motions), with an explicit modulus. This is the natural way to get a quantitative neighbourhood radius.", "novelty_assessment": "Not found in the repo. Legacy and Team B both treat 4 and 13 only as free sliders. The idea is standard in rigidity theory (eliminating two-contact struts).", "repo_status": "Not in repo; my scratch computation only."}
- {"id": "RC1", "statement": "If a packing exists at some L < U, one exists at a rational L' < U with rational centres, rational rotation data and strict margins.", "relevance": "infrastructure", "validity_assessment": "Correct. Uniform dilation of the centres makes all wall and pair margins strictly positive; rational points on the unit circle are dense.", "importance_for_optimality_proof": "None for the lower bound. It only justifies rational admission of improved packings.", "novelty_assessment": "A standard observation; not novel.", "repo_status": "accepted-master-audited (research/master/open-search-20260923/RATIONAL_CERTIFICATE_LEMMA.tex)."}
- {"id": "CONSTRUCTION-NULL", "statement": "About ten search formulations (free basin hopping, assemblies, symmetric subspaces plus release, parallel tempering, Gensane–Ryckelynck inflation, obstacle-first, frame census, class/LP-restricted, E1-local, component re-docking), about 35 CPU-h, found no admissible packing with L < U. Every near-U record was decided exactly as greater than U.", "relevance": "other", "validity_assessment": "The exact decisions are sound; the pipeline is dilation, rational form, and Sturm comparison with two checkers. As evidence the null is weak to moderate: small budgets, a shared kernel, several E1-seeded or restricted formulations, and runner defects fixed after the fact. RETRO calibration shows the free route can find a 2025 n=28 record at 1/300 starts but got 0 hits at n=29.", "importance_for_optimality_proof": "None as proof. It only mildly strengthens the prior that U is optimal.", "novelty_assessment": "Every structure found below 4.70 was already public or is a minor new local minimum: U, 4.6776483 (Burns 2026), 4.680125 (Cantrell 2023), plus 4.678575, 4.678926, 4.681690 and the new 4.69656 above U.", "repo_status": "Team B runs on origin/codex/team-b; master closed B-004 after SN-REDOCK failed its gate (control/STATUS.md; research/master/construction-gate-20260925/REPORT.md)."}
- {"id": "NEAR-U-CATALOGUE", "statement": "Distinct local minima below 4.70 are U, 4.6776482950, 4.6785748, 4.6789264, 4.6801253, 4.6816895, …: about 73 values in cons-sym, with dozens of exact rational exports. The next-best is U + 0.00212, reached by flipping the tilted cluster's sign so that square 7 joins it.", "relevance": "infrastructure", "validity_assessment": "Values were replayed exactly for the exported representatives. Completeness is unknown.", "importance_for_optimality_proof": "Useful as the list of 'critical configurations' that a Markót–Csendes-style branch-and-bound would have to treat with individual local certificates.", "novelty_assessment": "Largely overlaps public data; a few values may be new.", "repo_status": "Team B pools, e.g. teams/team-b/runs/20260923-01/cons-sym, cons-free and cons-frame on origin/codex/team-b."}
- {"id": "E1-DERIVED-CEILINGS", "statement": "E1-derived rational nonpackings at L = 2337/500 = 4.674 and 46743/10000 = 4.6743 (COREBAR-CEILING, JOINT-CEILING, CENTRE-STAR-CEILING) satisfy all core-bar, S1/S2, orientation-distance and square-incircle necessary conditions while full squares overlap.", "relevance": "method-limit", "validity_assessment": "The exact replays are credible (I did not rerun them). The statements are correctly scoped to the specific relaxations.", "importance_for_optimality_proof": "Important negative information: relaxations built from cores, bars, pairwise screens and incircles cannot prove L ≥ U. Coupled multi-square geometry (for example NOTCH on triples) is required.", "novelty_assessment": "New and specific to this repo, but narrow.", "repo_status": "accepted-master-audited (control/claims.json)."}

## strengths
- The exact verification of E1 is sound and reproducible: the K-certificate replays in about 9 s, signs are decided by rigorous interval Horner arithmetic, and roots are isolated by Sturm sequences. My independent 120-digit check agrees on every contact and margin.
- The admission pipeline for claimed improvements (rational reconstruction, a dilation lemma, Sturm comparison with U, two independent checkers, negative controls) is careful and would reliably certify a real improvement.
- The search was outcome-open, with several genuinely different formulations. E1 was rediscovered from E1-blind random starts by every free formulation, which is real evidence that its basin is large and easy to find.
- The RETRO calibration against the Dec-2025 n=28 record is a good methodological idea: it shows the main route is competitive with recent simulated-annealing record finders on at least one instance.
- First-order data are correct and consistent across legacy, Team B and my recomputation: 512 linearisations, identical stress sum and smallest multiplier, identical movable set.
- The self-assessment is honest overall: the repo never claims local or global optimality and records that U is unchanged.

## weaknesses_and_deficiencies
- The upper bound did not move: 0% of the gap was closed on the construction side, and every structure below 4.70 found was already public (Bidwell 1998, Burns 2026, Cantrell 2023, Göbel, Hämäläinen).
- The total search budget (about 35 CPU-h in 30-minute batches) is small next to external simulated-annealing campaigns and the 28 years of attempts since 1998. The null adds little beyond the public state of the art.
- Several formulations are E1-seeded or restricted (cons-class, cons-lpx, cons-frame, cons-e1local, SN-REDOCK), and the cons-free kernel is reused across others, so 'ten formulations' overstates independence.
- Numerous runner defects were found after the fact: GR comparator angles blew up to 1e18, a B7 RNG seed defect, freeze gates at U−1e-9, logging of only the first L key per 9 decimals, and wall-clock schedules that cannot be replayed. SLP polishing selects a single separating face per pair.
- Local optimality of E1 was never closed. The archive LOC certificate (radius 6e-6) lacks its written closure and was dropped from the ledger. Team B called second order 'OPEN'. The master discouraged the topic, even though any final proof needs it as the branch-and-bound endgame.
- Process overhead dominated mathematical yield late in the effort: CRLF byte repairs, manifests, preregistered 100-start functionality pilots, and an SN-REDOCK pilot that failed its own gate.
- Legacy numerical claims contain demonstrable errors (all symmetric families bottom at 4+1/√2 — false; rigid-square list omits 5 and 14; earlier stress on non-separating lines; 'all rotations frozen' MILP retracted). Unreplayed legacy statistics such as the 36,905 minima and the 0.286δ probe law therefore deserve caution.

## red_flags
- The E1 claim is listed as 'inherited; not newly audited during migration'. I replayed the exact certificate and it passes, but the repo itself never re-audited it during the effort.
- The legacy statement that every symmetry-restricted family bottoms out at 4+1/√2 is false: cons-sym found a symmetric 4.68039, and Ellsworth lists Cantrell's symmetric packing at 4.68012531. The cons-sym claim that 'no pool entry below 4.70 keeps an exact symmetry' is also questionable, since its 4.680125311320 equals Cantrell's symmetric value.
- The degree-18 exact specification is presented as a result, but Ellsworth's public page already marks the n=17 value with a degree-18 lock icon. Its novelty is only the independent certificate.
- Institutional-memory inconsistency: an exact local certificate (LOC) exists in the archive and replays, yet current documents treat local optimality as unexamined or open.
- 'Stage W' was never run, and the construction track was closed after a failed functionality gate, so the searches did not escalate into a large-scale search for better packings.
- There was a 'no web / external sources' rule for teams until the user lifted it on 24 Sep. Construction work before that could not use the literature, such as the Gensane–Ryckelynck procedures or published near-records, and partly rediscovered known values.
- Lower-bound context: of the current gap to 23099/5000, the effort's own contribution is 4447/499265000 ≈ 8.9e-6 (about 0.016% of the 0.0557 gap). The step from 4.59375 to 4.6198 was imported from external work (Kleddamag EXT461).

## reusable_insights_for_proof
- E1's side is a directional width chain: in the block direction u = (cos θ, sin θ), corner(0,0) → squares 2 and 6 (corner (1,2)) → three tilted squares 3-8-0 → corner (L−1,L−1) of square 14. This gives L(cos θ + sin θ) = 3 + 2cos θ + 3sin θ. The pocket around square 7 pins θ = 50.195°. The chain alone would allow L ≈ 4.56 at θ ≈ 27°, so any proof must couple the chain with the pocket and frame.
- Sliders 4 and 13 are two-contact struts (corner-to-face). Replacing them by 'point to face segment distance ≥ 1' constraints, valid locally because the feet are interior (offsets 0.213 and −0.196), and dropping rattler 9 gives a 13-square system. That system is first-order sharp in all 32 branches except for the +x slide of square 2, with modulus ≈ 0.0135 per unit coordinate displacement. The weakest direction is θ7 (≈0.015 per rad one-sided). So local optimality of E1 should follow from exact Farkas certificates in K with no second-order analysis.
- Near E1 the feasible set is a finite union of smooth branches: 22 contact pairs, 8192 selections, 512 distinct linearisations. 8 near-zero separating lines are not constraints: (1,9), (2,16), (5,6), (6,11), (6,12), (9,15), (9,16), (12,14). Including them manufactures false rigidity.
- The stress (multiplier sum 5.23637, min 0.00498) can be supported on 54 of 62 active constraints and on every square except 9. Only square 9 is truly idle. Sliders 4 and 13 carry load.
- The next-best local minimum is U + 0.00212, a qualitatively different sign pattern. The basin gap is small in L, so global branch-and-bound margins near U are tiny. A local lemma with an explicit radius, around E1 and its 8 dihedral images, is indispensable.
- Relaxations using only axis cores, core bars, pairwise S1/S2, orientation-distance and square-incircle conditions have exact nonpacking witnesses at 4.674 and 4.6743 < U (COREBAR, JOINT and CENTRE-STAR ceilings). Coupled triple or quadruple full-square geometry, as in NOTCH, is required.
- With the angles fixed and each pair's separating line chosen, the problem becomes an LP in the centres and L. The natural global architecture is an outer branching over 17 angles (mod π/2), an inner disjunctive LP with dual certificates lifted to angle boxes, and exact local certificates at each catalogued near-U critical configuration.

## proof_approach_ideas
- Write and certify a 'LOCAL-E1' theorem in K: for each of the 32 reduced branches, give an exact positive stress plus a full-rank certificate, with explicit Taylor-remainder bounds. That would prove L ≥ U + c·dist(z, E1-family) − K·dist² on an explicit radius. Aim for r ≈ 1e-3 by using the struts' exact geometry rather than crude Lipschitz constants (the legacy radius is only 6e-6). Repeat for the 8 dihedral images and the slider/rattler family.
- Use the known near-U catalogue (U, 4.67765, 4.67857, 4.67893, 4.68013, 4.68169 and so on) as the finite set of 'critical configurations', in the style of Markót–Csendes for circle packings. The global part only has to show that every packing with L < U lies within the local radius of one of these, which is still a huge job.
- Decompose into outer angles and inner LP: branch over angle boxes for the 7–10 non-axis squares, using the proven lower-bound facts (at least 3 tilts > 1/64, one > 9°, second > 5.79°, the k=4 ≤ 13.5° class excluded) to prune. For fixed angle boxes, solve the disjunctive position LP with robust dual certificates (Farkas multipliers valid over the whole angle box).
- Directional-width / strip-capacity inequalities in the dominant tilt direction, not just the axes: generalise the repo's axis-line chord and fence lemmas to lines at angle θ, since E1's tight chain is a width chain in the direction of the tilted block.
- Try a global virtual-work certificate on large regions of configuration space: find nonnegative weights λ_k(z), possibly polynomial in the (c_i, s_i) variables with c_i^2 + s_i^2 = 1, such that Σ λ_k g_k(z) ≤ L − U. Use sum-of-squares relaxations per combinatorial type, seeded by E1's exact stress.
- Independent evidence rather than proof: a large, genuinely E1-blind simulated-annealing campaign (Schadt/Ellsworth style, hundreds of CPU-hours), calibrated on n = 28 and 29, to sharpen the prior before investing years in the proof.

## key_numbers
- U = 4.675530093604550951634111270483…; t0 = 0.4683814595235319420…; w0 = 0.3309486747227399104…
- Tilts: 6 squares at 50.1950410202° (unsigned 39.8049589798°), square 7 at 36.6237863834°, 10 squares at 0°. k = 7.
- 22 contact pairs, 29 wall vertex zeros, 243 strict wall margins (min 0.58328), smallest nonzero pair gap 0.0231613 (squares 4,5).
- 8192 branch selections, 512 distinct linearisations; min dL = 0 in all (my independent LP).
- Stress: sum 5.2363655076, smallest positive multiplier 0.00498 (matches legacy exactly). 54/62 active constraints can carry stress.
- After strut elimination: 32 branches, critical cone = {+x slide of square 2}, sharpness constant ≈ 0.01348 (weakest: θ7).
- Archive LOC: 132 exact identities, 1024 branch assignments, radius η = 6e-6; replay PASS in 3.1 s.
- Chain identity: L(cos θ + sin θ) = 3 + 2cos θ + 3sin θ; dL/dθ ≈ 0.70 per rad.
- Next-best local minimum 4.6776482950 = U + 0.0021; Cantrell's symmetric 4.68012531; cons-frame's new structure 4.69656.
- Construction compute about 35 CPU-h in total: cons-free 3.5, cons-assembly 7.3, cons-sym 4.9, cons-pt 3.1, RETRO 2.1, cons-obst about 1.4, …
- Legacy (pre-effort) search: 36,905 local minima, 255,694 relaxations; falsification probe violation ≈ 0.286δ at L = U − δ.
- Gap U − 23099/5000 = 0.0557301 (1.19% of U); construction contribution to closing it: 0.
- My subjective P(s17 = U) ≈ 0.85.

## claims_needing_independent_check
- The archive LOC certificate's closure/bootstrap argument (audit objection 5c): is 'L ≥ U on the η=6e-6 box' actually proved once the chain is written out?
- My strut-elimination claim: that the point-to-face-segment constraints are valid necessary conditions throughout a neighbourhood, and that the 32-branch first-order sharpness (constant ≈ 0.0135) holds exactly in K rather than only in floats.
- The exact status of Cantrell's 4.68012531 packing (symmetric or not), which bears on the cons-sym completeness claim and the refuted legacy symmetric-family claim.
- The legacy probe law (violation ≈ 0.286δ, 15–25k starts per δ) and the 36,905-minima statistic, which were never replayed during the effort.
- Whether Ellsworth/Schadt's 2025 simulated-annealing campaigns actually targeted n=17. This affects how much external evidence supports U's optimality.
- The cons-sym claim that its 16 symmetry cells cover every symmetric 17-square configuration for L < 5 (unaudited; cell D1m_k3 undersampled).

## verdict
The construction side is competent verification, not progress. E1 was inherited from the pre-effort legacy workspace. It is Bidwell's 1997/98 packing, and its degree-18 algebraic value was already marked on Ellsworth's public list. The exact number-field certificate is correct: I rebuilt E1 independently at 120 digits and replayed the certificate in K. It is a useful rigorous record but not new mathematics.

RC1 is correct and trivial. About 35 CPU-hours of search across roughly ten partly overlapping formulations found nothing below U, and every structure below 4.70 it found was already public (Burns, Cantrell, Göbel, Hämäläinen). Budgets were small, several runs were seeded from E1, and many runner defects were fixed after the fact. The track was closed after its re-docking pilot failed its own gate. As evidence that U is optimal it only mildly adds to the stronger external fact that 28 years of searches, including simulated annealing from random starts in 2025 that beat other n, have not beaten it. The upper bound did not move, so construction closed 0% of the gap.

The most consequential omission is local optimality. The legacy phase had an almost-finished exact local certificate: it replays, but its closure chain was never written and its radius of 6e-6 is useless. The current ledger drops it, and Team B calls second order 'open'. My own linear programs indicate a cleaner route. Treat the two sliders as struts and replace them with point-to-face distance constraints. Then E1 is first-order sharp modulo one one-sided slide, with modulus about 0.013 and the weakest mode being the rotation of square 7. A standalone mathematician should turn this into an exact local-E1 lemma with an explicit radius. That lemma is a prerequisite for any global computer-assisted proof.

My estimate is that s17 = U with probability about 0.85. The reasons are the sharp, heavily stressed local minimum, the easily found dominant basin, a next-best minimum 0.0021 higher, and long historical stability. None of this is proof-relevant beyond the local analysis.
