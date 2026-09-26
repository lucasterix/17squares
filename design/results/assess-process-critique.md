# Result: assess:process-critique

## area
Research process and methodology critique: master/two-team architecture, governance (control/, prompts/, templates/, dispatch queues, receipts, watchdog, result reviews), strategy documents (decision-plan-20260924, proof-strategy-20260924, progress-assessment-20260925), git history on main and team branches (22–25 Sep 2026)

## detailed_summary
Scope and method. I read the governance layer (AGENTS.md, control/PROTOCOL.md, WATCHDOG.md, RESULT_REVIEW.md, RESEARCH_PROGRAM.md, SOURCE_POLICY.md, dispatch/*.json, both spawner prompts, templates), the strategy reports, the literature review, the global-geometry, collective-charge and state-review reports, and the claim and review registries. I analysed git history on main and on origin/codex/team-a and team-b. I classified every tracked file by name/extension with a script, which is a heuristic. I ran three small computations of my own: gap arithmetic, a Delaunay analysis of E1's centres, and a numerical stress test of TRIANGLE-AREA. Scratch scripts are in /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/process/.

Timeline and scale. Main has 102 commits over about 58.6 h (22 Sep 20:52 to 25 Sep 07:30). Team A has 150 commits not on main and Team B 196. The archive shows an earlier "clean-room" phase from 20 Sep with web search forbidden. The no-web rule lasted until the literature review at 24 Sep 01:22 (ed0775d). Before that, Team B produced WP147 = 147/32 = 4.59375. That bound was already weaker than the public Kleddamag certificate 461300/99853 ≈ 4.619791, which jlevy/squares had already reviewed on 21 Sep. After the rule was lifted, the external bound was audited and admitted as EXT461 (24 Sep 12:53). The project's own global-bound increment is EXT46198 = 23099/5000. It keeps the same external weights and triples, re-centres the site pattern in a slightly larger container and re-sweeps all 7853 rows. The gain is 4447/499265000 ≈ 8.9e-6. That is 0.016% of the gap U − 461300/99853 ≈ 0.055739 that existed publicly when the project started. Measured from the repo baseline 73/16 (gap 0.11303), 50.7% of the gap was closed: 27.6% by WP147, which was superseded on arrival; 23.0% by the imported EXT461; and 0.016% by EXT46198. The upper bound did not change. About 20 CPU-h of construction search across nine formulations, with 49 exact exports, found nothing below U. By 25 Sep the construction track sat behind STOP gates ("No mesh or construction solver call"), which contradicts RESEARCH_PROGRAM.md's rule that it "cannot be indefinitely deferred".

Claim ledger. control/claims.json has 74 claims:
- 48 accepted-master-audited.
- 9 inherited (from before the project).
- 15 pending in four different pending states.
- 2 unresolved: G and OPT.

My classification of the 48 accepted claims:
- 3 unrestricted scalar bounds: WP147, EXT461 (imported), EXT46198 (tiny extension of the import).
- 5 global necessary conditions at L ≤ V = 4.6756: CM9, F15, H16-R3, H16W105, FC1-RANK. These are genuine and useful: every packing at L ≤ V has at least three widths > 21/20, a largest tilt > 9°, and a second-largest tilt > 5.79°.
- 7 restricted class exclusions, all with k ≤ 4 (k = number of tilts > 1/64 rad): C14-FOUND, C14-O20-POINT, C14-SI20-FULL, ATCBOX77, C13-T135, C13-PIN17, S1J-78.
- 24 general lemmas: ATC, NOTCH, MULTI-NOTCH, fences, ORIENTATION-PATH, ROTATION-ARC, TRIANGLE-AREA, BOUNDARY-TRANSFER, ALIGNMENT-RIGIDITY, and others.
- 9 "ceilings" about non-packing relaxation witnesses.

The master's own 108 result reviews in RESULT_REVIEWS.json break down as 1 global_bound, 8 partial_theorem, 35 proof_ingredient, 15 method_obstruction, 27 verification, 16 no_demonstrated_gain and 6 infrastructure.

Coverage. k ≤ 2 is closed at L ≤ V. In k = 3 (C14), only one orbit, some point instances and one box are closed; si4, si12 and si138 remain open after three days. In k = 4, only the part with all four tilts ≤ 13.5° is closed. Nothing is closed for k ≥ 5. E1 is k = 7: six tilts at 39.805°, one at 36.624°, ten at 0° (my computation from archive/legacy_workspace/candidate_data.json). The heavy certified class work therefore sits far from the only known near-optimal structure.

Process overhead. Queue revisions reached A44 and B35 in about 59 h, one every 1.3–1.7 h. There were 44 tasks with 179 task revisions in total; SI4 task A-007 alone had 18. Of the 78 main commits since the watchdog started (24 Sep 16:00), 33 are pure dispatch, publish or record commits, so a main commit landed about every 12 minutes. Of the 102 main commits overall, 47 are dispatch/publish/record; 91 of Team A's 150 and 74 of Team B's 196 commit subjects mention receipts, intake, handoff, briefs or launches.

Text volume. Among human-readable md/tex on main (excluding archive), 33% by bytes is proof text, 47% report/audit prose and 20% governance/process. On Team A's branch proof text is 15.5%, report/audit prose 68% and process 16%. Master-side governance and report prose totals about 107k words, against about 102k words of LaTeX.

Role drift. Team A became essentially an audit service: about 24 of its 29 tasks were audits, mostly of master-authored proofs. From 24 Sep evening on, the master authored most new mathematics and also admitted it, with independence resting on same-model auditors.

Compute and effort limits:
- Late tasks were capped at 45 elapsed min / 3 CPU-min / 2 processes (earlier caps: 40/3, 30/2, 20/2, 60/10).
- The largest single verified run was 73 CPU-min.
- Non-author audits of multi-page analytic proofs took under 5 to 15 minutes: A-025, A-026 about 7.5 min, A-028 about 14 min, A-029 about 15 min for three proofs.
- The real binding constraint was LLM usage limits, with at least five usage-limit stops across the teams. Governance text consumed the same scarce resource as the mathematics.

Did the governance help? Partly. It caught real defects:
- the WP-2 resume bug;
- an unsafe scanner default in the 4.6198 run;
- the refuted NX converse;
- a false CM9X scope sentence;
- a false three-line example;
- a rounding error in H16W (2.9416 → 2.9415).

The self-assessments (proof-strategy-20260924, progress-assessment-20260925, the global-geometry REPORT) are unusually candid. They attribute EXT461 externally, call the 4.6198 gain "small", refuse completion percentages, and state that no path to OPT exists. I found no significant overclaiming in those texts. Residual issues are presentation-level: README headlines put the bold "accepted 4.6198" first; "accepted" counts include ceilings on non-packings; and some documentation is stale (verification/README.md still gives 461300/99853 as the current bound, and manuscript/README.md points to an old draft).

Main methodological failures:
(1) The no-web clean-room phase caused about 3.5 days of rediscovery.
(2) Early direction was driven by what the machinery could certify: near-axis token/hole interval enumeration for k = 3/4, which cannot touch E1.
(3) The strategy is a proliferation of local lemmas, each tested against one witness and stopped. There is no integrating architecture for k ≥ 5, which the decision plan itself concedes.
(4) Policy rules ("no automatic target ladder", "one bounded pilot per mechanism", minute-level CPU caps) blocked the one obvious quantitative route. Nobody re-optimised the Kleddamag-type weights and threshold constraints by LP or column generation at targets above 4.62. APPROACHES.md itself says new weights are outside the frozen-function obstruction.
(5) E1's local optimality was never carried to accepted status. The pre-project local certificate (archive reviews/master_20260922) "lacks its written final closure chain".
(6) There is no consolidated manuscript.

The most promising late development is the master's global centre-triangulation family: TRIANGLE-AREA, BOUNDARY-TRANSFER, ALIGNMENT-RIGIDITY, CLIPPED-ETA. My E1 computation gives a hull of centres equal to the full centre square (area 13.5095), b = 10, 22 Delaunay triangles, and n − b/2 − 1 = 11. The required excess is therefore exactly 2.5095 at E1, about 0.114 per triangle. The proved constants (q − 1/2 > 1/52 at spread ≥ π/8; ε/164) are far too weak for that.

## results
- {"id": "PROC-GAP-LEDGER", "statement": "Attribution of lower-bound progress. Public state of the art at project start was 461300/99853 ≈ 4.6197911 (Kleddamag, reviewed by jlevy/squares on 21 Sep 2026). The repo baseline was 73/16. Own WP147 = 4.59375 was superseded on arrival. Imported EXT461 was admitted 24 Sep. Own EXT46198 = 23099/5000 adds 4447/499265000 ≈ 8.907e-6, i.e. 0.016% of the public gap 0.055739 (my exact Fraction computation).", "relevance": "global-bound", "validity_assessment": "The arithmetic is mine and exact. EXT46198's validity rests on a re-centred re-sweep of the external certificate: a primary run plus an independent kernel replay with 0 row mismatches, minimum 1000020517, surplus 1921433. I did not re-run it.", "importance_for_optimality_proof": "Low. The weighting family's frozen function is proved saturated at about 4.62 (EXT-462-FIXED-CHARGE-CEILING). A new weight optimisation, not recentring, is needed to go further.", "novelty_assessment": "Method and weights are external (Joshua Levy / Guzhou / Mira / Kleddamag). The only own element is the enlarged-domain certificate.", "repo_status": "EXT461 and EXT46198 accepted-master-audited; attribution preserved in PROVENANCE.json and LICENSE_EXTERNAL.txt."}
- {"id": "PROC-CLAIM-CLASSIFICATION", "statement": "The 48 accepted claims split as follows: 3 unrestricted scalar bounds (1 own and superseded, 1 imported, 1 tiny extension); 5 global necessary conditions at L ≤ V (CM9, F15, H16-R3, H16W105, FC1-RANK); 7 restricted class exclusions, all in k ≤ 4; 24 general lemmas; 9 model ceilings about non-packing witnesses. The 108 master result reviews contain 1 global_bound and 8 partial_theorem.", "relevance": "other", "validity_assessment": "My own classification from claims.json statements and domains; boundaries between lemma and exclusion are somewhat subjective. The review-category tallies are read directly from RESULT_REVIEWS.json.", "importance_for_optimality_proof": "Shows the accepted mass is mostly local ingredients and negative results. The only complete class closures are k ≤ 2 at L ≤ V and narrow slices of k = 3 and 4.", "novelty_assessment": "n/a (meta-result)", "repo_status": "control/claims.json (74 claims), control/RESULT_REVIEWS.json (108 reviews)"}
- {"id": "PROC-COVERAGE-MAP", "statement": "Accepted coverage at L ≤ V = 11689/2500. k ≤ 2 is fully excluded (H16W105/F15). In k = 3 (C14), only the si20 orbit, point instances and the ATCBOX77 box are closed; si4 is conditional and si12/si138 are open. In k = 4, only C13-T135 (all four tilts ≤ 13.5°) is closed. Nothing is closed for k ≥ 5. E1 is k = 7 (tilts 39.805°×6, 36.624°, 0°×10).", "relevance": "partial-class-exclusion", "validity_assessment": "Consistent with the repo's own proof-strategy and progress-assessment reports. E1 tilts are my computation from archive/legacy_workspace/candidate_data.json.", "importance_for_optimality_proof": "The certified class work sits far from the only known near-optimal structure. The hard core (k = 5..10, large tilts) is untouched.", "novelty_assessment": "The k ≤ 4 restricted exclusions appear new; no prior literature treats s_17 structure. They were produced with machinery designed for near-grid configurations.", "repo_status": "accepted for the listed pieces; the C14 round-2 merge and si4 are still pending master integration"}
- {"id": "PROC-GLOBAL-NECESSARY", "statement": "Global structural facts at L ≤ V = 4.6756: at least three squares have width > 21/20 (third tilt > 2.9415°); at least two have tilt > 5.79°; some tilt exceeds 9°; and L ≥ 2 + 1/w(1) + 1/w(2) + 1/w(3) for any N ≥ 17. The last gives L ≥ 5 in the axis-parallel case.", "relevance": "structural-lemma", "validity_assessment": "Plausible. These were master-accepted after cross-team audits and exact replays. I checked FC1-RANK against the axis-parallel case (gives 5) and against E1 (requires top-3 widths ≥ about 1.12); both are consistent.", "importance_for_optimality_proof": "Moderate. These are the only accepted universal statements beyond the scalar bound. H16W105's incircle idea (15 narrow squares plus 1 arbitrary square leave no free radius-1/2 disk) is a reusable exclusion mechanism.", "novelty_assessment": "Likely new for n = 17. FC1 generalises the classical axis-parallel counting argument.", "repo_status": "accepted-master-audited (CM9, F15, H16-R3, H16W105, FC1-RANK)"}
- {"id": "PROC-RELAXATION-CEILINGS", "statement": "Exact non-packing witnesses at L = 2337/500 = 4.674 and 46743/10000 = 4.6743, both < U = 4.67553, satisfy every core-bar, S1/S2, rank, 136 orientation-distance and 272 incircle constraint, and the hybrid chord budgets. So these relaxations cannot prove U; each needs full-square information near specific phantom configurations.", "relevance": "method-limit", "validity_assessment": "Exact rational witnesses, accepted after non-author audit. I did not recheck them.", "importance_for_optimality_proof": "High as a negative guide: any proof must use full square geometry and shared orientation near E1-like phantoms. Positively, the ceilings sit only 0.0015 below U, so these relaxations are nearly tight in their classes. The project read them only as stop signals, which I consider an under-used insight.", "novelty_assessment": "New to this project.", "repo_status": "COREBAR-CEILING, JOINT-CEILING, CENTRE-STAR-CEILING, CORE-BUDGET-SCOPE accepted"}
- {"id": "PROC-WEIGHT-CEILING", "statement": "The frozen external site/triple weight function cannot certify 4.62. An axis-parallel parent square contained in the container has charge 589,901,223, and the counting deficit is M − 17·C(P) = 6,970,106,565 > 0. The wall-shadow augmentation also fails uniformly for that frozen function.", "relevance": "method-limit", "validity_assessment": "The repo reports an exact membership enumeration by two checkers; accepted. I did not recheck it.", "importance_for_optimality_proof": "It limits only the frozen weights. Re-optimising sites, weights and k-of-m threshold constraints via LP/column generation was never attempted. That is the most direct untested route to a better universal bound, and its LP dual would give the true method ceiling.", "novelty_assessment": "New.", "repo_status": "EXT-462-FIXED-CHARGE-CEILING and WALL-SHADOW-462-CEILING accepted"}
- {"id": "PROC-DELAUNAY-ROUTE", "statement": "TRIANGLE-AREA states that three interior-disjoint unit squares with all centre distances ≤ √2 have centre-triangle area ≥ 1/2, with equality iff they share a frame at (0,0),(1,0),(u,1). BOUNDARY-TRANSFER gives area(K) = n − b/2 − 1 + E + I + B. My E1 computation: hull = full centre square, area (U−1)² = 13.5095; b = 10; 22 triangles; one triangle of area 0.273; 3 interior and 5 boundary edges > √2; required total excess exactly 2.5095 (about 0.114 per triangle). Proved per-triangle excess constants are 1/52 (spread ≥ π/8) and ε/164.", "relevance": "structural-lemma", "validity_assessment": "TRIANGLE-AREA is master-accepted. My pure-Python random-restart hill-climb over 300 starts found a minimum feasible area of 0.50018 at a common orientation, consistent with the lemma and with ALIGNMENT-RIGIDITY. The Euler-count consequence n ≤ (L−1)² + b/2 + 1 is correct but gives zero gain as stated. The repo says so too.", "importance_for_optimality_proof": "The only genuinely global and E1-compatible architecture in the repo, in the style of Hales-type local scoring plus an Euler/area identity. It needs sharp local inequalities that are tight on E1's 22 triangles and boundary edges. Current constants fall short by roughly an order of magnitude.", "novelty_assessment": "Novelty is unknown. Area/Euler (Oler/Groemer-type) counting and Delaunay scoring are classical; the square-specific sharp constant 1/2 with its equality classification may be new.", "repo_status": "TRIANGLE-AREA, BOUNDARY-TRANSFER, BOUNDARY-APEX, ALIGNMENT-RIGIDITY, CLIPPED-ETA and RESIDUAL-Z-CUT accepted; Z-STRIP-CAPACITY, ANGLE-COST, PARALLEL-CAP and CAP-LINEAR-OBSTRUCTION pending audit"}
- {"id": "PROC-E1-LOCAL", "statement": "E1's local optimality (strict local minimality or rigidity certificate) is not an accepted result. The pre-project local certificate (132 certificates, radius η = 6e-6, archive reviews/master_20260922/ASSESSMENT.md) was later flagged as lacking its written final closure chain and was deprioritised.", "relevance": "other", "validity_assessment": "This is a status observation from STATUS.md item 10 and the archive, not a mathematical claim.", "importance_for_optimality_proof": "A cheap and informative missing piece. Any sharp global inequality must be tight exactly on E1's active contacts, so a stress certificate would show which local inequalities must be sharp.", "novelty_assessment": "n/a", "repo_status": "not in claims.json; archive only"}
- {"id": "PROC-OVERHEAD", "statement": "Measured process footprint:\n- Commit cadence: 102 main commits in 58.6 h, 47 of them dispatch/publish/record. Since the watchdog started, 78 commits in about 15.5 h, one every ~12 min.\n- Dispatch churn: queue revisions A44 and B35; 44 tasks with 179 revisions in total.\n- Team roles: about 24 of 29 Team A tasks were audits.\n- Text split on main md/tex: governance/process 20%, report/audit prose 47%, proof text 33%. Team A's branch: proof text 15.5%.\n- Limits: CPU caps of 3 CPU-min per task late on; at least five LLM usage-limit stops.", "relevance": "infrastructure", "validity_assessment": "Counts come from git log, dispatch JSON and a heuristic filename classifier I wrote. Byte shares for all files are dominated by certificate data (80–90%), so I report text-only shares.", "importance_for_optimality_proof": "Shows that the binding resource (LLM usage) was heavily spent on coordination, and that compute was too constrained for computer-assisted exploration.", "novelty_assessment": "n/a", "repo_status": "control/, control/dispatch/, teams/* on team branches"}

## strengths
- Exceptional epistemic hygiene. Relaxation witnesses are never confused with packings, failed searches are never counted as exclusions, and validity is kept separate from relevance. Restricted results carry explicit quantifiers, closed/open boundary conventions and complements.
- The self-assessments are honest. EXT461 is attributed externally, the 4.6198 gain is called 'small', completion percentages are refused, and 'no demonstrated complete path' is stated plainly (progress-assessment-20260925, proof-strategy-20260924).
- Adversarial audits caught real defects: the WP-2 resume bug, an unsafe --A scanner default, a refuted NX converse, a false CM9X scope sentence, a false three-line example in A-021, and the H16W rounding 2.9416→2.9415.
- Exact rational certificates and exact comparison against the algebraic U, not a decimal. Pinned immutable commits and hashes make results reproducible.
- Negative results (model ceilings, frozen-weight ceiling, C5 counterexample, residual-connectivity counterexample) are recorded precisely. They save a future researcher from repeating dead ends.
- From 24 Sep afternoon the master explicitly re-oriented toward mechanisms for the k≥5 region containing E1, with an experiment gate against uninformative compute. The late centre-triangulation family is the most globally meaningful idea in the repo.

## weaknesses_and_deficiencies
- Almost no net global progress beyond public literature. The own universal-bound gain is 8.9e-6, about 0.016% of the gap. The upper bound is unchanged.
- The clean-room/no-web rule (20 Sep to 24 Sep 01:22) led to re-deriving a weaker bound (147/32) while a stronger public certificate (461300/99853, reviewed 21 Sep) existed. Classic sources were only read on day 3: Stromquist s(10), Nagamochi, Bentz, Friedman's survey.
- Early direction was machinery-driven. Near-axis token/hole interval enumeration handles k=3,4, where certification is easy but E1 (k=7) does not live. Even k=3 (C14) was not closed after three days.
- There is no coherent closing architecture. The repo holds 24 accepted local lemmas, each tested against one witness and then stopped. Neither completion architecture in decision-plan PLAN.md has a concrete plan for k≥5.
- The obvious quantitative route was never pursued: re-optimising site/threshold weights via LP or column generation at targets above 4.62, and computing the method's dual ceiling. Policy rules ('no automatic target ladder', one pilot per mechanism, 3-CPU-min caps) effectively blocked it.
- Compute starvation. The late caps (45 min / 3 CPU-min / 2 processes) rule out any serious computer-assisted proof or construction search. The construction track was STOP-gated despite RESEARCH_PROGRAM.md forbidding indefinite deferral.
- Governance overhead was very high:
- Queue revisions A44/B35 in about 59 h; 179 task revisions.
- About half of main's commits are dispatch/record.
- Report/audit prose outweighs proof text on main (47% vs 33% of md/tex) and far outweighs it on Team A's branch (68% vs 15.5%).
- Each checkpoint repeats boilerplate ('unchanged' appears 213 times in control and report prose).
- LLM usage was the binding limit (at least five usage-limit stops), so this overhead competed directly with mathematics.
- Role drift. Team A became mainly the master's audit service, and the master became both main author and acceptor. Independence rests on same-model agents doing audits of 5–15 minutes.
- E1's local optimality was never finished. There is no consolidated manuscript (manuscript/README.md is 54 words and stale), and results are scattered across about 70 research/master folders.
- Documentation drift despite the heavy process. verification/README.md still says the current strict lower bound is 461300/99853, and manuscript/README.md points to an outdated draft.

## red_flags
- README and STATUS headlines ('accepted strict unrestricted bound 4.6198') can read as a project-made bound jump from 4.5625. In fact 99.98% of the jump past WP147 is the imported Kleddamag result, although the fine print is correct.
- 'accepted-master-audited' counts inflate the impression of progress. 9 of 48 accepted claims are ceilings about non-packings, and 24 are lemmas with no demonstrated additional coverage.
- 'Independent' audits are by same-model agents, sometimes under 5 to 15 minutes for multi-page analytic proofs (A-025 <5 min; A-026 about 7.5 min; A-028 about 14 min; A-029 about 15 min for three proofs), reported as 'SOUND n/n' tallies.
- Several recent master proofs are still author-only (Z-STRIP-CAPACITY, ANGLE-COST, PARALLEL-CAP, CAP-LINEAR-OBSTRUCTION). They should not be relied on yet.
- Possible underclaim or misreading: relaxation ceilings at 4.674 < U were treated purely as stop signals. They also show the relaxations are within 0.0015 of U in their classes, a reason to add local geometry at the phantoms rather than abandon the model.
- The policy text and actual practice diverge. The construction search is mandated as persistent, yet is STOP-gated with 'no solver call' caps.
- The pre-project E1 local certificate silently dropped out of the claim ledger instead of being repaired or explicitly retired.

## reusable_insights_for_proof
- Waste budget at the conjectured optimum: U² − 17 = 4.8606. The centre domain is [1/2, U − 1/2]² with area (U − 1)² = 13.5095.
- E1's Delaunay data (my computation): the hull of centres equals the whole centre square; b = 10; 22 triangles; n − b/2 − 1 = 11. The required excess E + I + B is exactly 2.5095, about 0.114 per triangle on average. One triangle has area 0.273 because of a long edge, and E1 has 3 interior and 5 boundary edges > √2. Any triangulation/area proof must be exactly tight on these.
- Minimum centre distance of two unit squares with relative angle δ: r ≥ (1 + cos δ + sin δ)/2, from separating-axis projection (ORIENTATION-PATH). I checked it is tight at δ = 0 and δ = 45°.
- TRIANGLE-AREA: with all pair distances ≤ √2, the centre triangle has area ≥ 1/2. Equality holds iff the squares share a frame at (0,0),(1,0),(u,1). My numerical search agrees (min 0.50018).
- FC1-RANK: L ≥ 2 + 1/w(1) + 1/w(2) + 1/w(3), with w = cos τ + sin τ, for any N ≥ 17.
- H16W105 mechanism: the 17th square contains an open disk of radius 1/2. Showing that 16 squares with enough narrow ones leave no free radius-1/2 disk excludes whole tilt profiles. At L ≤ V: at least three widths > 21/20, some tilt > 9° (CM9), and two tilts > 5.79°.
- Obstruction 1: relaxations built from inner cores, core bars, pairwise S1/S2 separations, orientation-distance and incircle conditions admit non-packing witnesses at 4.674 < U. A proof near U must use full-square geometry together with a shared orientation per square across different cut lines.
- Obstruction 2: the frozen external site/triple weight functional cannot reach 4.62, since some parent square collects too little charge (589,901,223 < M/17). Wall-shadow augmentation does not rescue it.
- Obstruction 3: the Euler/area count with the triangle lemma alone excludes only b ≤ 5, which is impossible anyway. Boundary and orientation excess must be quantified.
- Further false shortcuts, each refuted by an exact example: general bipartiteness of the short-neighbour graph fails (axis-parallel C5); unrestricted residual connectivity fails (six-square control); cap compensation has no uniform O(ε²) repair (shortfall/ε → 1/32); fixed-period separable area scoring is obstructed (AREA-M1X-S).
- The inner-core idea: a square with tilt ≤ 1/64 has chords ≥ 1 on every axis line meeting its core (ATC). The wall-shadow lemma shows that a square near a wall loses inward width only quadratically in height.
- The coarse partition by k = #{tilts > 1/64} is exhaustive but poorly matched to E1. A partition by the number of axis-parallel squares and the structure of the tilted cluster (E1: 10 axis-parallel, 7 at about 37–40°) is likely more natural.

## proof_approach_ideas
- Weight-LP program. Formulate the Kleddamag-type certificate as an LP: nonnegative weights on sites and k-of-m groups, 2-of-3 and 2-of-5 conditions, and every placement's core charge ≥ c. Solve it by column generation over placements with exact certified sweeps at targets 4.63–4.66. Compute its LP dual, a fractional placement measure, to get the method's true ceiling. This either raises the universal bound measurably or proves exactly where single-square charging dies. That is the most informative computation the repo never ran.
- Hales-style local scoring on the centre Delaunay triangulation. Design per-triangle scores σ(T) ≤ area(T) − 1/2 − (orientation/edge corrections) and boundary-edge scores tied to wall geometry, such that the scores sum to ≥ (L − 1)² − (n − b/2 − 1) and are tight on E1's 22 triangles and 10 boundary centres. Verify the local inequalities by interval arithmetic in 3- or 4-square configuration spaces (≤ 12 parameters, which is tractable). Close with an LP over combinatorial triangulation types for n = 17.
- First certify E1's local strict optimality: an exact stress/Lagrange-multiplier certificate on its 22–24 active contacts, plus second-order or nonlinear radius control. This identifies which inequalities any global argument must make tight, and tests G locally.
- Replace the k-partition by a structural partition around E1: m = number of axis-parallel or near-axis squares. Generalise the H16W incircle/free-disk argument to show m ≥ 11 is impossible below U. Then treat 7 ≤ 17 − m ≤ 10 by a tilted-band analysis in which wall-shadow quadratic loss and orientation-distance bounds supply waste.
- Waste accounting: prove per-square or per-contact lower bounds on wasted area against the target U² − 17 = 4.86, from walls (tilted squares near walls waste ≥ f(τ)) and from mixed-orientation neighbours (the r ≥ (1 + cos δ + sin δ)/2 excess). Combine them in an LP.
- Use the relaxation ceilings positively. Since the COREBAR/JOINT models already reach 4.674, use them as branch-and-bound relaxations and add exact full-square non-overlap only in small neighbourhoods of their optimal phantom configurations, instead of abandoning the models.

## verdict
This was real but marginal progress toward determining s_17. The research was not "deficient" in rigor. It was deficient in strategy and allocation. Nearly all universal lower-bound progress is imported. The public certificate 461300/99853 existed before the project began, and the project's own addition (EXT46198, a re-centred re-sweep of the external certificate) closes about 0.016% of the gap. The upper bound is unchanged.

The genuine own contributions are:
- a handful of global necessary conditions at L ≤ 4.6756 (at least three widths > 21/20, a tilt > 9°, FC1-RANK);
- complete exclusions only in the small-tilt classes k ≤ 2, plus narrow slices of k = 3 and 4, all far from Bidwell's k = 7 structure;
- a well-documented set of method obstructions;
- a late, genuinely global centre-triangulation mechanism, whose constants are still roughly an order of magnitude too weak.

The master + two-team + receipts architecture enforced excellent hygiene: exact certificates, candid labels, and real bug catches. But it consumed a large share of the binding LLM budget on coordination. About half of main's commits were dispatch/record, there were 179 task revisions, and Team A was turned into an audit service. Minute-level CPU caps then foreclosed exactly the computer-assisted work (weight-LP re-optimisation, large certified sweeps, construction search) that could move the numbers.

Early directions followed what the machinery could certify, near-grid enumeration. Later work multiplied local lemmas without an integrating proof architecture, and the repo concedes this. Its self-assessments are honest and, if anything, slightly undersell the near-tightness of its relaxations.

A strong human would have done five things differently:
- read the literature on day 0;
- fixed E1's local rigidity first;
- attacked the E1-type structure directly, not the easy small-k classes;
- re-optimised the imported weighting LP to find its true ceiling;
- committed to one global scoring architecture sharp on E1, spending compute in CPU-days rather than CPU-minutes.

For a solo optimality attempt, the reusable assets are the list of obstructions, the sharp local lemmas, and the E1 Delaunay budget: excess 2.51 with b = 10.

## key_numbers
- U ≈ 4.67553009360455; accepted lower bound 23099/5000 = 4.6198; gap 0.05573
- Public SOTA at project start: 461300/99853 ≈ 4.6197911 (Kleddamag; jlevy review dated 21 Sep 2026)
- Own EXT46198 gain: 4447/499265000 ≈ 8.907e-6, i.e. 0.016% of the public gap
- From repo baseline 73/16 (gap 0.11303): 50.7% closed = WP147 27.6% (superseded) + EXT461 import 23.0% + EXT46198 0.016%
- Claims: 74 total = 48 accepted, 9 inherited, 15 pending, 2 unresolved (G, OPT)
- My split of the 48 accepted: 3 scalar bounds, 5 global necessary conditions, 7 restricted class exclusions (k ≤ 4), 24 lemmas, 9 model ceilings
- RESULT_REVIEWS: 108 reviews = 1 global_bound, 8 partial_theorem, 35 proof_ingredient, 15 method_obstruction, 27 verification, 16 no_demonstrated_gain, 6 infrastructure
- Main: 102 commits in 58.6 h, 47 dispatch/publish/record; since 24 Sep 16:00, 78 commits in about 15.5 h (33 dispatch/record)
- Team branches: A 150 commits (91 process-type subjects), B 196 (74)
- Dispatch: queue revisions A44 / B35; 44 tasks, 179 task revisions (A-007: 18, B-004: 12); about 24 of 29 A tasks were audits
- md+tex share on main (excluding archive): proof text 33%, report/audit prose 47%, governance/process 20%; Team A branch: proof 15.5%, reports 68%, process 16%
- Late compute caps: 45 min / 3 CPU-min / 2 processes; largest run 73 CPU-min (EXT46198 replay); construction search about 20 CPU-h total; at least five LLM usage-limit stops
- Audit durations: A-025 <5 min; A-026 about 7.5 min; A-028 about 14 min; A-029 about 15 min (three proofs)
- E1: tilts 39.805°×6, 36.624°, 0°×10 (k=7); waste U² − 17 = 4.8606; centre square area 13.5095 = hull area; b = 10; 22 Delaunay triangles; required excess 2.5095
- Relaxation ceilings: non-packing witnesses at 4.674 and 4.6743 (< U by about 0.0015)
- Frozen weight ceiling at 4.62: parent charge 589,901,223; deficit M − 17·C(P) = 6,970,106,565
- TRIANGLE-AREA numerical check (mine): min feasible area 0.50018 over 300 random restarts

## claims_needing_independent_check
- EXT46198: that the enlarged-domain re-sweep (154 changed row minima; minimum 1000020517; surplus 1921433) is a valid continuum certificate, including the closed-boundary and D4 arguments. It relies on external weights whose interpretation both kernels share.
- H16W105 and C13-T135: heavy computer-assisted interval certificates (113,923 leaves; eight-root closure) and their packing-to-certificate implications.
- EXT-462-FIXED-CHARGE-CEILING and WALL-SHADOW-462-CEILING: the exact parent charge 589,901,223 < M/17.
- COREBAR/JOINT/CENTRE-STAR ceiling witnesses at 4.674/4.6743: that they satisfy exactly the stated model rows.
- BOUNDARY-TRANSFER identity, especially the sign conventions of the boundary term B and the treatment of collinear hull centres. Also ALIGNMENT-RIGIDITY's equality classification.
- The author-only master proofs Z-STRIP-CAPACITY, ANGLE-COST, PARALLEL-CAP and CAP-LINEAR-OBSTRUCTION, which are not yet audited.
- Novelty of TRIANGLE-AREA, ORIENTATION-PATH (SAT distance bound), ROTATION-ARC and NOTCH relative to classical packing/no-fit-polygon literature and Stromquist's s(10) methods.
- The C14 round-2 counts (19/21 constant, 188/190 moving) and si4 closure, which are not master-admitted.
- Whether E1's pre-project local-optimality certificate (archive reviews/master_20260922) can be completed. It was dropped from the ledger.
