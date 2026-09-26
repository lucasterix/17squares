# STATE b1-chain-lemma  (milestone B-M1)
Start 2026-09-25 22:35 CEST; budget 150 min. Status at 23:22: DELIVERABLE COMPLETE (draft), see below.

## Main deliverable
- chain_lemma.tex (English LaTeX draft, ~470 lines). Compiles with `build/mk.sh` (tectonic -C, cached-only) to
  build/try_ot1.xdv without errors/undefined refs; PDF step (xdvipdfmx) fails only because font files are not in the
  offline tectonic cache -> compile elsewhere (pdflatex) for a PDF.

## Results (labels as in the tex)
- BEWIESEN: support/width of unit square (w_u = |cos|+|sin|), container anchors, ordering<->separating line, naive chain,
  separating-axis lemma for two squares (Minkowski difference proof), same-angle dichotomy, vertex-on-face criterion,
  deviation lemma g_u >= cos(eps) g_n - |sin eps| T, bending (conic combination), staircase lemma (tilted, kappa' slopes),
  tilted 2-stack exact formula S, V-shape corollary (with chi(eta)), layered-chain theorem chain(P) <= L (DP potentials
  a,b,a',b',p,p'), equality theorem (tight certificate trees), chain-type proposition f_{Mx,My,k}
  (symmetric types sharp at 45 deg for every psi; (2,3,3) min 5/2+sqrt(17)/2=4.5616 at 31.37 deg),
  local forcing lemmas + LOCAL CHAIN LEMMA AT E1 (Thm 6.4, given margins).
- VERIFIZIERT-EXAKT: E1 chain tight; the 4 link equalities + identity are IDENTITIES in Q(t) (sympy) + 80-digit residuals
  <= 2.6e-80 + DP defect 1.7e-80 (check_e1.py). Forcing margins at E1 (interval arithmetic 1e-70 enclosures +
  independent float recheck): 2-6: 1.0, 6-3: 0.0558 (binding, runner-up 6 <_{e1} 3), 3-8: 0.872, 8-0: 0.724, 0-14: 0.268.
  => admissible radii 2 rho + a(|d|+1) < m: (rho,a) = (0,1.39deg), (0.005,1.14deg), (0.01,0.89deg), (0.02,0.39deg).
- VERIFIZIERT-EXAKT (relative to Burns's EXTERN exact parametrisation q-quintic, W=4+2/q-1/q^2): Burns's chain identity
  (sympy: W-quintic and squared identity vanish mod P_q; sign check) -- burns_exact_identity.py.
- T7 (check_more_lemmas.py): same-angle dichotomy 50000/0, vertex-on-face 50000/0, staircase lemma 40000/0 viol.
- Margins now stated with conservative rounding (m down, |d| up): 0.999999, 0.055799, 0.871948, 0.723573, 0.268158.
- FLOAT: Burns chain = corner sq 3 (BL) -> block 14,1,4 -> 2-stack 6 (right wall) under 8 (TR); type (2,3,3) mirror;
  defect 9.36e-12 = L_F2 - L_B; forced angle 50.36811877244684 deg = block angle to 1e-13 deg. Burns margins: binding
  0.127 (14-1), radii 2.3x E1's.
  Catalogue (194 basins): chain <= L always; 47 of 119 basins below 4.71 chain-tight: (2,3,3)/(3,2,3) x18 incl. E1, Burns,
  4.688103, ...; (2,4,0)/(4,2,0) x14 (near-axis, through ~45deg squares); (4,4,1) x14 at 4+1/sqrt2 and above; (3,3,2) x1.
  Not tight: L3 4.678575 (0.0102), M2 4.678926 (0.0117), Cantrell (0.0486), 4.681690 (3.1e-4).
  Random tests: SAT vs clipping 59992/0; deviation 0 viol; stack 0 viol; V-shape refined 0 viol (156764);
  chain<=L on 299 random packings; negative controls fire (no-correction 60/60, containment 14/15, fake side);
  local forcing 0 failures within radius, 4953/11099 failures of 6-3 at (0.1,0.1) (negative control).
- (f): Stromquist 2003 read in full (unavoidable 10-point set + nonavoidance lemmas + conditional refinement; chain never
  used); s(5) via Friedman DS7 4-point unavoidable set (Goebel original NOT consulted). Chain anchors = unavoidable points
  in s(5); (L3) triangle lemma tight exactly at the critical side. Generalisation discussion labelled VERMUTUNG.

## Files
chainlib.py (DP; API: chain_value(P,L,lib=math,tol=1e-9,grid_deg=0.25) -> (B, cls, psi, info);
  ChainDP(Q,L,tol).bound(psi) -> (B, info); .explain(info) -> certificate list; reflect(P,L) global x->L-x)
check_e1.py, check_burns.py, burns_contacts.py, check_random.py, check_vshape2.py, negctl_types.py (types; ctype()),
local_forcing.py, margins_float_recheck.py, local_chain_check.py, burns_margins.py, make_manifest.py, build/mk.sh
results/*.json|log ; MANIFEST.json (sha256 of all files)

## Unfinished / next (for B2/B3)
- forcing a (2,3,3) certificate globally (L<U) -- open; pocket/MAX-TILT -- open; k-link corridor lemma -- open.
- Burns chain only FLOAT here (judges' exact check EXTERN).
- local lemma does not control relative block rotations at first order (loss |sin eps| T, T~1.13-1.28 vs gain ~|eps|).
- multi-direction DP (Remark 5.8) not implemented; catalogue chain values only float (tol 1e-9).
