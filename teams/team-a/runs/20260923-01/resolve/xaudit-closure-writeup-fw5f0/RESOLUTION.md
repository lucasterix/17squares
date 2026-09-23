<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/xaudit-closure-writeup-fw5f0

- resolution: **repair**
- severity_if_defect: cosmetic
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-closure-writeup-fw5f0/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-closure-writeup-fw5f0/rs_constants.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-closure-writeup-fw5f0/out/rs_constants.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-closure-writeup-fw5f0/info_copies/closure_constants.copy.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-closure-writeup-fw5f0/info_copies/xc_constants.copy.py

## Derivation

Resolver report: objection CONSTANTS (xaudit-closure-writeup) -- worker resolve/xaudit-closure-writeup-fw5f0
(The harness refused a REPORT.md write; REPORT.txt is the report and equals this text.)

RESOLUTION: repair. SEVERITY: cosmetic. The defect is an overclaim about what a script checks. No stated inequality is false, and no theorem statement or proof step changes.

# Claim or experiment
- Object: FIFTEEN_CORE_CLOSURE.tex (candidate TEAM-A-R02-FIFTEEN; untracked; sha256 c3809c47c0e61327..., equal to the auditor's pin).
  - Lines 80-85 say that closure_constants.py "re-checks exactly, in 52 checks, every constant of this setting and every elementary inequality used in the proof sketches below".
  - Replay item 2 (lines 975-976) relies on the same claim.
- Objection (GAP): the 52 checks miss three families:
  - the X-mode component-end orderings;
  - the G_{k+-1} end identities;
  - the chord >= 1 threshold identity.
  The check labelled "Taylor" only evaluates the polynomial.
- Domain:
  - Constants: V=11689/2500, s=3937/4000, gamma=V-4, d=V-4s, D=s+d, h=s-d, iota=(1-s)/2, sigma0=1-d/64, delta0=sigma0-s; also s'=12303/12500.
  - Tilt t in [0,pi/4], with a=sin t, c=cos t, w=a+c, K=ac.
  - Chords are open, generic phases are used, squares are closed and interiors disjoint.
- Dependencies:
  - My proofs use only the TeX's definitions and the calculus of sin and cos.
  - The orderings sit inside Route I X-mode, which is CONDITIONAL on TEAM-A-R01-STRUCT (candidate). I check their arithmetic and re-derive the W3/W4(iii)/W5 chain identities from W1 and W2; I do not re-audit W1-W5.
  - Not used: RP3/RP4 (Team-A-audited, not master-accepted), MP6/MP7 (unaudited), RP4O1 (candidate) and M1.

# Proof
S0. The objection is factually correct.
- closure_constants.py has no E_L/E_R, no P^+-_k and no chord threshold. Its "Taylor" check only evaluates 1-x-x^2/2-x^3/6 at x=1/64.
- TOKEN_STRUCTURE (lines 405-411) only cites "elementary Taylor inequalities".
- The script also misses: that l is nonincreasing; f_z; w*l<=1; (w-f)/2=gamma*K; the poke chord p/K; the concavity identity for (w+f)/2; the unimodality of w(m); the W3/W4 chains; and h<s.

So the sentence is false as a statement about the script. Every missing fact is true, as P1-P5 show.

P1. For x, y >= 0, each bound's derivative is the previous bound:
- (i) sin y <= y;
- (ii) cos x >= 1-x^2/2;
- (iii) sin x >= x-x^3/6.

At x=1/64 this gives l(1/64) >= 1548095/1572864 = s+451/196608000. Continuing the induction gives the exact enclosure l(1/64)-s in (7.3824e-6, 7.3825e-6). The auditor's ">7.38e-6" is correct. W2 uses (i) as sin(1/64) <= 1/64.

P2. l' = (c-a)-2(c^2-a^2) = (c-a)(1-2w) <= 0. Since 2ac = w^2-1, l = w-(w^2-1) and 1-wl = (w-1)^2(w+1). Hence s <= l <= 1/w, and the open core lies inside int Q.

P3. Chord profile (t>0), from the two slabs: the chord is 1/c on |e| <= (c-a)/2, (w/2-|e|)/K up to w/2, and 0 beyond.
- Threshold: w/2-K = l/2, and l/2-(c-a)/2 = a(1-c) >= 0. So {chord>=1} = [-l/2, l/2], with the chord equal to 1 at the ends.
- At t=0 the set is (-1/2,1/2). The auditor's "exactly on |e|<=l/2" holds only for t>0. This is harmless, because the core is open, so |e| < s/2 <= l/2.
- Superlevel sets: w/2-zK-(c-a)/2 = a(1-zc) > 0, so the length is f_z = w-z(w^2-1).

P4. Define:
- E_L(k) = ks+iota+(k-1)delta0;
- E_R(k) = (k+1)s+d-iota-(2-k)delta0;
- P^-_k = ks+iota+k*delta0;
- P^+_k = ks+d-iota-(3-k)delta0.

Identities:
- W3 chain: iota+k*sigma0 = P^-_k, and V-s-iota-(3-k)sigma0 = P^+_k.
- P^-_{k-1}+s = E_L(k), which equals the W4(iii)/W5 lower bound plus s.
- P^+_{k+1} = E_R(k), which equals the W4(iii)/W5 upper bound.

Orderings, with their smallest margins at s:
- (k-1)s+d < E_L(k) <= ks+d; margins >= 10141/40000 and >= 115569/160000.
- (k+1)s <= E_R(k) < (k+2)s; same margins.
- Pin: P^+_k < ks+d, and P^-_k+s > (k+1)s.
- Prop G': P^+_{k-1} < ks, P^-_k+s > ks+d, and the covered lengths are positive.

Why this suffices: A_j is an interval containing a point ks+a strictly between the two ends. The adjacent parts of X_4 are nonempty and lie in X_4, and A_j avoids X_4. The same checks hold at s' and in R-mode. The margins are large.

P5. Further facts used in the sketches:
- Poke: (w-f)/2 = gamma*K < min(a,c), and the chord at depth p is p/K.
- Boundary columns: (w+f)/2 is concave, equals 1 at w=1, and sqrt2-gamma/2 > 1.
- f' < 0.
- dw/dm has numerator -2(m^2+2m-1), and MMAX > sqrt2-1.
- 64(1-d) > 16 > V.
- h < d < sqrt2-gamma, D-2d = h, h < s, and 2*7071^2 < 10^8.
- Lemma 6: 2+gamma-2s = 2s+d-2 = (gamma+d)/2, and sqrt2(gamma+d)/2 < 1.
- At s': (gamma+d')^2 > 2 and d'-iota' < sqrt2-gamma.

Sufficiency: each fact is either checked exactly by rs_constants.py (228 checks, PASS; every identity is evaluated at more points than its degree bound, so the checks are proofs) or proved analytically in P1-P2. All hold.

Replacement text for lines 80-85: "closure_constants.py checks the constants and the numerical inequalities between them (52 checks). The series bounds, the monotonicity of l, the chord profile and threshold, the poke identities, the G_{k+-1} identities and the X-mode orderings are proved in RUN/resolve/xaudit-closure-writeup-fw5f0/REPORT.txt and checked by its rs_constants.py (228 checks)." Replay item 2 should add that script.

# Reproduction
/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/xaudit-closure-writeup-fw5f0/rs_constants.py
- Expected last line: RS-CONSTANTS PASS (228 checks).
- It uses Fraction only and imports nothing from the author or the auditor.
- Disclosure: for information only, I ran unmodified copies of closure_constants.py (52 checks, pass) and xc_constants.py (53 checks, pass). Neither is used as evidence.

# Adversarial checks
- The auditor's repair is correct for the three families it lists, with three weaknesses:
  - it states the series bounds without proving them (P1 supplies the proof);
  - two of its three threshold sample points have c<a, so its ordering test is vacuous there (P3 proves it);
  - it omits the monotonicity of l, f_z, the poke identities, the unimodality of w(m) and h<s.
- E1: V-L_E1 lies in (6.99e-5, 7.00e-5). E1 is an actual packing at U<V, and this resolution excludes nothing.

# Remaining gap
- The closure-writeup owner must apply the text change; I cannot edit that file.
- TEAM-A-R02-FIFTEEN stays a candidate, and Route I X-mode stays CONDITIONAL on STRUCT.
- G is unresolved, the recorded lower bound is 73/16 = 4.5625, and Lean is untouched.
