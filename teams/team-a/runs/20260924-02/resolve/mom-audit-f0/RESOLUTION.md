<!-- Materialized by the Team A spawner from the worker's structured final output (wf_fffa3a56-bc4). -->

# Objection resolution — resolve/mom-audit-f0

- resolution: **counterexample**
- severity_if_defect: fatal

## Derivation

mom-audit-f0: resolution of mom-audit item 3 (full-square common-angle continuation at the designated targets). The harness refused REPORT.md, so the report is REPORT.txt.

RESOLUTION: counterexample. I uphold the objection's FAILED verdict with my own exact certificate. Severity for item 3 at the (0101,0202) targets: fatal. Two corrections to the finding's wording and one scope note follow in the verdict section. None changes the conclusion.

Object: the FAILED verdict that no moment certificate or consistent-angle cut can exclude the five (0101,0202) R14X+ points, because 16 disjoint full squares realize them.
Resolver: I authored none of MOM, the finding, the rev5 points, the orbit20-2 point or the adversary-rks1 points. I read check_item3.py only to learn formats; I did not run or import it.

Conventions:
- Closed unit squares, disjoint interiors, boundary contact allowed; C=[0,V]^2 with V=11689/2500.
- T frame: u=(C(m), sg*S(m)), v=(-sg*S(m), C(m)), where C=(1-m^2)/(1+m^2) and S=2m/(1+m^2). Unsigned tilt is 2 atan m (the o20_verify convention).
- A near-axis square has rotation tau in [-1/64,1/64]. Its s-core is centred at the square's centre.

Dependencies:
- D1: Bessel (proved below).
- D2: R14X+ membership of the rev5 points. It is COMPUTED_RIGOROUS by c14-rev5-lemmas and adversary-rks1. I name it and do not re-derive it.
- D3: the rank cut [1/128,r]^2 with r=54310919/2^30 (H16-R3, accepted, class C14).
No exclusion is claimed, so no exclusion depends on any candidate.

1. The logical step (PROVED)
- Lemma A: if the R_i lie in C with positive area and pairwise null intersections, then the functions A_i^{-1/2}1_{R_i} are orthonormal in L^2(C). Hence sum_i (int_{R_i} f)^2/A_i <= int_C f^2 for every f. This gives (1) and (2) for every polynomial family, and also for subsets such as cores.
- Lemma B: suppose a parameter set Omega contains a point (P, tau*) at which the modelled pieces are interior-disjoint and contained in C.
  - Then no moment certificate of any degree excludes Omega, under any angle parametrisation that admits tau*.
  - Every cut that is a necessary condition of "R14X+ rows plus a consistent-angle disjoint realization" also holds at (P, tau*), given D2.
  - A near-axis tilt box must be covered for all tau in [-1/64,1/64]^14, so one realizable tau* suffices.
- Scope: this covers the 16 modelled pieces only. Arguments that use the 17th square are not covered.

2. Exact realizations (COMPUTED_RIGOROUS, own Fraction code)
The 14 near-axis squares are placed axis-parallel at the core centres, together with the two exact T squares. All vertices lie in [0,V]^2. For each of the 120 pairs, some edge normal n satisfies |n.D| - h_a - h_b >= 0, with h=(|n.u|+|n.v|)/2. Minimum gaps:
- P1 exact_pp_rplus: 0.109591
- P2 pp_rplus_m64: 0.109591
- P3 pm_rplus_m64: 0.109591
- P4 pp_8_8: 0.015184
- P5 orbit20-2 (1/128,1/128): 0.125937
The frozen inputs match their sha256 at 00eafc0.

Tilt robustness (PROVED):
- |cos x|+|sin x| is sqrt2-Lipschitz. A rotation by |Delta|<=1/64 therefore changes h in a fixed direction by less than K=1415/128000.
- P1, P2, P3 and P5 stay disjoint for every tau in [-1/64,1/64]^14. They also stay packings if every centre moves by at most 1/64 and every T angle by at most 1/64, which puts P1's T2 into the exceptional range.
- For P4 the crude bound fails, and tau=0 suffices.

Class and rank-cut status (tan(1/128) <= 256/32767; tan(1/128) > 1/128):
- P2, P3 and P4 have two exceptional T squares and lie outside the cut. They are the class-interior survivors.
- P1 has m2=1/128, so its T2 tilt is below 1/64. It is a survivor only in the closed box.
- P5 lies inside the rank cut, and both of its T tilts are below 1/64.

Supplement: I checked the five adversary-rks1 pack16 points myself. They are exact 16-square packings, with gaps between 0.002 and 0.1096. With them the no-go covers all four sign pairs, including the wide-wide box. Their relaxation membership rests on adversary-rks1 only.

3. Verdict
- The FAILED conclusion is correct: item 3 cannot exclude any domain containing P2, P3 or P4. The certified counterexamples are the realizations above.
- S-1: P5 is not a survivor of the relaxation with the rank cut. The survivors are the four rev5 points P1-P4, with P1 surviving only in the closed box; P5 is an R14X+ point only.
- S-2: the "four points for all tilts" are P1, P2, P3 and P5, and that computation is correct. Only P2 and P3 among them are class-interior survivors.
- Scope: orbit20-2's (0101,0101) open boxes, also named in the brief, were not tested. The no-go is proved for the (0101,0202) cross pair only. The route reopens only on a domain with no disjoint 16-piece realization.

Replay:
/opt/homebrew/bin/python3 teams/team-a/runs/20260924-02/resolve/mom-audit-f0/check_f0.py
The last line should be "F0 ITEM3 NO-GO CHECK PASS". It runs in under 1 s and writes f0_result.json.

Negative control: no exclusion is claimed, so E1 cannot be excluded. The 16-square configurations are not 17-square packings.

Coverage gained: none; this is a no-go. Only arguments that use the 17th square can close (0101,0202): triple jobs with E'_3, or H16-type or exact empty-disk room arguments. G remains unresolved: 147/32 <= s_17 <= U.
