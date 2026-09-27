# g2-sixtilt-charge — RESULT

Directory: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
Attempts: 1 (26.9. 18:39–21:05), 2 (22:57–02:30), 3 (27.9. 03:53–). Both earlier stops were caused by the account
usage limit. CPU used in total: about 9.6 CPU-h of the 20 CPU-h cap (estimate; attempt 3 about 1.9 CPU-h; see
STATE.md).

## gate_report
SIX-TILT via charging: alpha = 20 deg (also 1/64 rad, 10, 15 and 25 deg). Best surplus (12Gs+5Ga-M)/M = -0.019 (FLOAT,
column generation at 20 deg). For every weight vector on Kleddamag's orbits the surplus is <= -0.028 at 15-25 deg
(EXACT dual certificates: lambda = 0.97201 at 20, 0.97193 at 15, 0.97133 at 25, 0.97377 at 10, and 0.98096 at 1/64 rad).
Certificate verified = NO for SIX-TILT: none exists in the design space we searched.
Obstruction: the LP dual is a fractional E1/Burns-like frame. It puts its 12 conditioned units on near-axis cores at
corners (3.0), walls (6.6) and the interior (2.4), and its 5 free units at 20-45 deg (interior 3.3, walls 1.7).
A class certificate needs at least 98.25 % of the cap 57/56 (proved, Prop. cap); the local LP relaxation reaches
about 96.4 % (0.9808 x 56/57).
Instead, PROVED (VERIFIZIERT-EXAKT: paths A and B on all 2048 intervals, a path-B class checker and negative controls):
- FOUR-TILT(8727/100000 rad; V): every packing with L <= V has at least four tilts > 5.0002 deg (surplus 14Gs+3Ga-M =
  +0.057 % M).
- FOUR-TILT(349/5000 rad; V) (+0.268 % M) and FOUR-TILT(1/64 rad; V) (+0.47 % M). The last one closes the repo class k=3.
- Corollary: in class k=4 every exceptional tilt is > 5.026 deg.

## Claims (status labels)
1. BEWIESEN (tex, Lemma lem:class and the remark on general counts): the class-conditioned reduction. Take the
   Kleddamag charge (D4-invariant sites and rule orbits, integer weights, strict cores on rational half-angle
   intervals). If n_s*Gamma_s + (17-n_s)*Gamma_a > M, then every packing of side <= T has at least 18-n_s squares with
   unsigned tilt > alpha. Hypotheses: closed unit squares, contact allowed, and one D4 normal form. A diagonal
   reflection sigma sends phi mod pi/2 in (pi/4, pi/2) to tau = pi/2 - phi, and sigma maps cores to cores with the same
   charge. Disjoint cores then give the budget argument. The written check of the argument (task step 0) is done;
   n_s = 12 is exactly the SIX-TILT argument of the task.
2. BEWIESEN: the profile inequality sum_i m(tau_i) <= M (lem:profile), the complementary class (lem:classB), and an
   LP-dual obstruction lemma for a fixed orbit set (lem:dual).
3. BEWIESEN (prop:cap): the universal cap. For ANY charge of this type at T >= U,
   n_s Gamma_s + (17-n_s) Gamma_a <= (102+n_s)/112 M (a mixture of E1 and the 4x4 grid). The caps are 57/56 (SIX),
   115/112 (FIVE) and 29/28 (FOUR). SIX-TILT needs at least 98.25 % of its cap.
4. VERIFIZIERT-EXAKT: Theorem FOUR-TILT(8727/100000 rad; V). Every packing of 17 closed unit squares (disjoint
   interiors, contact allowed) in a square of side L <= V = 11689/2500 has at least four squares with unsigned tilt
   > 8727/100000 rad > 5 deg.
   - Certificate: certs/fourtilt_5deg_V.json, sha256 0d5ad2da35247851d5ecace2cb1145470799425872f4e4755464e7192ea47888.
     It has 15704 sites, 1976 point orbits and 144 rule orbits (1120 images).
   - Exact values: M = 999999999424, Gs = 60305960904 (interval 0), Ga = 52094525520 (interval 1495), 216 conditioned
     intervals, u_alpha = 10757627321/246273618523.
   - Surplus: 14Gs + 3Ga - M = 567029792 (0.057 % M).
   - Path A (src/verify_class_a.py): exit 0 in 62.6 s.
   - Path B (S8 pathb.py): all 2048/2048 minima equal to path A (pathb_compare exit 0).
   - Class check (src/pathb_class_check.py, elementary bound tan x <= x/(1-x^2/2)): PASS, exit 0.
   - Controls: all 8 required tamper rejections by both paths (certs/controls_5deg/controls_report.json). Re-targeted to
     T=5 (lhs 0) and to T=4.7072 (lhs 571980622900 <= M), the certificate is rejected by both paths
     (src/retarget_check.py, exit 0).
5. VERIFIZIERT-EXAKT: FOUR-TILT(349/5000 rad; V).
   - Certificate: certs/fourtilt_4deg_V.json, sha256 79a03ebab9c3bbb4...
   - Values: M = 999999999496, Gs = 60512114802 (interval 0), Ga = 51838157029 (interval 1513); surplus 0.268 % M.
   - Paths A and B agree on 2048/2048 intervals; controls pass.
6. VERIFIZIERT-EXAKT: FOUR-TILT(1/64 rad; V). This closes the repo class k=3 ("exactly three tilts > 1/64 rad");
   F15 gave k >= 3.
   - Certificate: certs/fourtilt_164_V.json, sha256 12173fffc31ad494...
   - Surplus: 4695417102 (0.47 % M); paths A and B agree on 2048/2048 intervals; controls pass.
   - Implied by claim 4, but certified independently.
7. VERIFIZIERT-EXAKT: Corollary for class k=4 (exactly four tilts > 1/64 rad). Each exceptional tilt satisfies
   tan(tau/2) >= b_216 = 44942219/1024000000, so tau > 5.026 deg. This comes from the profile inequality on the path-B
   minima of the 5 deg certificate (src/cor_k4_check.py, J = 216, exit 0).
   With repo C13-T135, the open part of k=4 is: all four exceptional tilts > 5.026 deg and at least one > 13.5 deg.
8. VERIFIZIERT-EXAKT: exact LP-dual obstructions at T=V for the transported Kleddamag v1.1.0 orbit set (dual_cert.py
   plus the independent check_dual.py, exit 0, tampered copies rejected; certs/dual/*.json). No weight vector
   certifies any of these:

   | statement | lambda |
   |---|---|
   | SIX-TILT(1/64 rad) | 0.980960 |
   | SIX-TILT(10) | 0.973771 |
   | SIX-TILT(15) | 0.971925 |
   | SIX-TILT(20) | 0.972011 (<= 0.971925 by monotonicity) |
   | SIX-TILT(25) | 0.971328 |
   | FIVE-TILT(1/64) | 0.989345 |
   | FOUR-TILT(20) | 0.975617 |
9. FLOAT: column generation (points, vertex-exact points, 2-of-3 triangles, 2-of-5 cycles, clique rules).
   - SIX-TILT(20;V): 0.9715 -> 0.9808 in 4 rounds; the gain per round fell from 0.0041 to 0.0016.
   - FIVE-TILT(1/64;V): 0.9893 -> 0.99868 on sampled intervals, then saturated. The fractional solution escapes each
     new rule by shifts of about 1e-4. On all 2048 intervals the same orbit set converges to 0.99824 (exact
     separation). One more CG round priced against this full LP (+66 orbits) gives at most 0.99829. The best surplus
     is about -0.0017.
   - FOUR-TILT(5 deg;V): 0.99990 before the last CG run, then 1.000567 after it, which gave claim 4.
   - FOUR-TILT(6 deg;V): the LP value over the generated rows is at most 0.99943 after one pricing round (upper bound for
     that orbit set). About 5 deg is the limit of this design family.
10a. FLOAT data, exact tables: the orientation-profile filter (src/profile_filter.py, out/profile_filter_basins.json).
    Lemma profile with the three exact tables was applied to the 194 KKT basins of phase 1. It excludes 15/194 basin
    tilt profiles at L <= V: every basin with <= 3 tilts > 1/64 rad, and the three k=4 basins with only three tilts
    > 5 deg (among them the cross family 4.7071). No basin with >= 5 tilts > 1/64 rad is excluded (largest ratio
    0.99655); E1 has 0.968. The per-square charge carries essentially the FOUR-TILT information and nothing more.
10. FLOAT: T-threshold. The SIX-TILT(20) class LP converges to 0.99971 at T=4.645 and stays < 0.999 at 4.65. The class
    gains only about 0.004 in T over the universal LP (T_c about 4.644, against a true class minimum of about 4.7071
    from S6, FLOAT). The complementary class behaves like the universal LP, so there is no new s17 bound.
11. OFFEN: SIX-TILT(alpha; V) for every tested alpha (1/64 rad, 10, 15, 20, 25 deg), and FIVE-TILT(1/64; V)
    (repo k=4 and k=5).
    VERMUTUNG: no charge built from local capture rules of Kleddamag type reaches the SIX-TILT threshold at V. The
    blocking fact is non-local: a ring of twelve squares leaves a hole of side V-2 < s(5) = 2+1/sqrt2. The fractional
    LP relaxation cannot see this.

## Files
- tex/sixtilt_charge.tex and tex/sixtilt_charge.pdf: LaTeX in English, with the reduction, the cap, the dual lemma,
  the three theorems, the corollary and the obstruction tables.
- Certificates: certs/fourtilt_5deg_V.json, certs/fourtilt_4deg_V.json, certs/fourtilt_164_V.json.
- Exact per-interval minima (paths A = B): certs/fourtilt5_profile.json, certs/fourtilt4_profile.json,
  certs/fourtilt_profile.json.
- Negative controls: certs/controls_5deg/, certs/controls_4deg/, certs/controls_fourtilt/.
- Exact dual obstructions: certs/dual/.
- Path A and path B minima: out/verA_*.jsonl, out/verB_*.jsonl.
- Code: src/verify_class_a.py (path A), src/pathb_class_check.py (path-B class checker), src/retarget_check.py,
  src/cor_k4_check.py, src/dual_cert.py and src/check_dual.py, src/cg.py, src/fullpass.py, src/make_cert.py,
  src/s8copy/ (a copy of the S8 engine).
- MANIFEST.json: SHA-256 of every file.

## Summary
Goal: prove SIX-TILT(alpha;V), with target alpha = 20 deg: every packing of 17 unit squares with L <= V = 11689/2500
has at least 6 squares with unsigned tilt > alpha. The tool is a class-conditioned Kleddamag charge with
12Gs + 5Ga > M.

Written check (BEWIESEN, tex/sixtilt_charge.tex). The reduction holds as stated, with:
- one D4 normal form (a diagonal reflection maps orientation mod pi/2 in (pi/4, pi/2) to the tilt);
- closed squares, contact allowed;
- general counts;
- the profile inequality;
- an LP-dual obstruction lemma;
- a universal cap: n_s Gs + (17-n_s) Ga <= (102+n_s)/112 M for every such charge at T >= U. So SIX-TILT needs at
  least 98.25 % of its cap.

SIX-TILT is not certifiable in the searched space.
- Exact dual certificates, checked on two code paths, show that no weights on Kleddamag's transported orbits reach 1
  at V: lambda = 0.9810 (1/64 rad), 0.9738 (10), 0.9719 (15), 0.9720 (20), 0.9713 (25).
- Column generation over points, vertex points, 2-of-3, 2-of-5 and clique rules raised 20 deg only to 0.9808
  (FLOAT, surplus -0.019), with shrinking gains.
- The obstruction is a fractional E1/Burns-like frame. Its 12 conditioned units sit on near-axis cores at corners
  (3.0), walls (6.6) and the interior (2.4). Its 5 free units sit at 20-45 deg, mostly in the interior.
- The reason SIX-TILT should hold at V is non-local (S6: the class minimum is about 4.7071): a ring of 12 squares
  leaves a hole of side V-2 < s(5). A sum of local capture rules does not see this. In T the class LP gains only
  about 0.004 over the universal LP.

Proved instead (VERIFIZIERT-EXAKT), with these checks:
- path A = S8 engine; path B = S8 pathb.py; 2048/2048 minima equal;
- a path-B class checker;
- 8 tamper controls rejected by both paths;
- re-targeting to T=5 and to T=4.7072 is rejected.

The theorems:
- FOUR-TILT(8727/100000 rad; V): four tilts > 5.0002 deg at L <= V (surplus 0.057 % M).
- The independent certificates FOUR-TILT(349/5000 rad; V) and FOUR-TILT(1/64 rad; V).
- Consequences: the repo class k=3 is closed. In class k=4 all four exceptional tilts are > 5.026 deg.

What stays open or failed:
- FIVE-TILT(1/64;V), the repo class k=4, stays open (full-chain LP 0.99824, FLOAT).
- FOUR-TILT at 6 deg is out of reach with this design (at most 0.99943).
- The profile filter excludes 15 of the 194 KKT basin profiles, and none with >= 5 tilts.

Verdict for M1: class-conditioned local charging is not a route to SIX-TILT at V. It is a sound tool for classes with
few tilted squares. SIX-TILT needs a non-local ingredient.

## Open issues
- SIX-TILT(alpha;V) is open for every alpha. FIVE-TILT(1/64;V) (repo k=4) and the class k=5 are open.
- The VERMUTUNG that no local charge suffices is not proved. The exact dual obstructions cover only Kleddamag's orbit
  set; the ceilings for CG-extended designs are FLOAT.
- CPU numbers are estimates from wall times of single-thread jobs.

## Next steps
- SIX-TILT needs a non-local component. Options:
  - branch on wall/corner occupancy patterns, conditioning the charge on region and tilt, and add a hole lemma
    (s(5) = 2+1/sqrt2 > V-2) for the ring configurations;
  - level-2 (pair) charges or a Lasserre/Sherali-Adams lifting of the capture LP.
- FIVE-TILT(1/64;V) (0.17 % gap): try finer half-angle intervals near 0 (larger cores for near-axis squares), pair
  rules, or conditioning on C13 structure (pinned corners).
- Use FOUR-TILT(5 deg;V), the k=4 corollary and the exact profile tables in the far-field layer A and in the repo's
  C13 programme (open part of k=4: all four > 5.026 deg, one > 13.5 deg).
- An adversarial review of the three certificates and of the reduction (a different model).

## Corrections to prior work
- Attempt 2 quoted FIVE-TILT(1/64;V) = 0.99868 from sampled intervals. The full-chain LP value of the same orbit set is
  0.99824, so the sampled value overstated feasibility.
- Attempt 2 recorded FOUR-TILT(5 deg;V) as not certifiable (fullpass 0.99990). A column-generation round priced
  against the converged full LP certified it (1.000567).
- Tooling: S8 pathb.py needs an explicit --only list. The path-B class checker needs u_alpha > x/(1-x^2/2), so
  make_cert.py now places u_alpha above that bound. Neither affects earlier certificates.
