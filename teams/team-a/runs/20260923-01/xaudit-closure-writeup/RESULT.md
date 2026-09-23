<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_3258e3ad-8c7). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit:closure-writeup

## Summary

REPORT -- xaudit-closure-writeup (Team A run 20260923-01, wave 4, stage 2). The harness refused a REPORT.md write from this subagent; REPORT.txt in the directory is the report and equals this text.

# Claim or experiment
- Object: non-author adversary audit of the synthesis TEAM-A-R02-FIFTEEN (closure-writeup: FIFTEEN_CORE_CLOSURE.tex, claim.json, CERT_HASHES.json, closure_hashes.py, closure_constants.py, cert2_consistency.py, check_tex.py, make_hash_appendix.py, replay_copies/, replay_out/). Also audited: Route I-X (TEAM-A-R02-JX), CERT-PROVENANCE and CONSTANTS. No new mathematical claim.
- Producer / commits: the closure-writeup files are untracked. The audited bytes are pinned in out/xc_pins.json (FIFTEEN_CORE_CLOSURE.tex sha256 c3809c47c0e61327..., claim.json 9288aa382753771d...). Routes and route adversaries are at c6f8e6f, archive inputs at c317736, STRUCT at 70ac1e4.
- Status: audit complete.
  - TEAM-A-R02-FIFTEEN: SOUND, relative to its named inputs.
  - Route I-X: SOUND, CONDITIONAL on TEAM-A-R01-STRUCT.
  - CERT-PROVENANCE: GAP in the scope of its wording. Exact repair below; not load-bearing.
  - CONSTANTS: GAP in evidence coverage; repaired here.
  - E1 and s'-witness controls: SOUND.
  - The TeX needs four text repairs (T1-T4). None is load-bearing.
- Domain: admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500 (container enlarged to [0,V]^2).
  - Interiors pairwise disjoint, contact allowed, rotations unrestricted.
  - Open interior chords, empty on supporting lines. Open bands C_k, closed windows H_m, open kappa-pieces.
  - Generic phase: no probe at a core endpoint.
  - Nothing is claimed for L > V, and this is not a lower bound for s_17.
- Dependencies of the verdicts:
  - TKPG and the TA1 steps: inherited-audited, fresh SOUND at f505750. I re-derived the parts that are used.
  - SC1: inherited-audited, fresh SOUND at f505750. I did NOT re-verify its 16,120-leaf certificate.
  - Family C's packing => R, and T1 with the boundary-column lemma: re-derived here.
  - STRUCT W1-W5: CANDIDATE. Re-derived here; used only by I-X.
  - AH1/CF1: used by Route III only.
  - Not used: M1; RP3/RP4 (Team-A-audited, not master-accepted); MP6/MP7 (unaudited); TEAM-A-R01-RP4O1 (candidate); Corollary K.

# Own derivations
- D1 Reduction.
  - A packing in [0,L]^2 is also one in [0,V]^2, with the same interiors and tilts.
  - Q1 and Q2 are arbitrary and may have tilt 0. Every route's tilt domain contains tilt 0:
    - Routes I/II use a sign and m = tan(t/2) in [0,MMAX], with (1+MMAX)^2 > 2.
    - Route III uses t in [0,1] for both squares, centres in [1/2,V-1/2]^2, and x1 <= V/2 by the mirror x -> V-x, which fixes r.
  - With 16 or 17 near-axis squares, any 15 may be selected.
  - Transposition is an isometry of the container that preserves tilts.
- D2 Core lemma and chord profile.
  - w*l = 1-(w-1)^2(w+1) <= 1, so the core lies inside the square.
  - The chord is >= 1 exactly for |e| <= l/2.
  - l(1/64) >= 1548095/1572864 = s + 451/196608000.
  - f = w - gam(w^2-1) is decreasing, and f >= sqrt2-gam > d.
- D3 One band.
  - This uses only f > d, the probe count and monotonicity, so AH1/cor:unique is not needed by Route I (footnote e is correct).
  - SC1 uses TA1(c) and eq:box, not AH1 or CF1.
- D4 Types. An interior {kappa=k} would need a component of length < h < d < f. The boundary columns follow from (w+f)/2 >= 1 > s, and k1 < k2 forces SW. This gives 36 classes.
- D5 X-mode component table (under W1-W5), re-derived including Pin with skipped kappa values. It matches the TeX, and all end orderings hold exactly.
- D6 Validity of each row.
  - cont and fat.
  - np | pe & pw: a strict poke has p <= gam*K < min(a,c), so the chord at the end is p/K; the limit chord lies in a closed window H_m.
  - psum: p0*K1 + p1*K0 <= gam*K0*K1.
  - 8 SAT options.
- D7 SC1 interface: in a box with f1_lo + f2_lo > D every configuration has F > D.

# Reproduction
Run from xaudit-closure-writeup/ with /opt/homebrew/bin/python3, no -O.
- xc_jx_verify.py ../joint-x-decide/certs --mode X: 36 OK; 20716 inf + 128 empty; 755924 Farkas leaves; PASS.
- The same with certs_R --mode R --sc1: 60230 inf + 128 empty + 920 SC1 leaves (230 each in C1c:1, C1c:2, C2c:1, C2c:2); 2494612 Farkas leaves; PASS. The minimum slack is 1.79e-9, exact and positive.
- The same with certs_alt --mode X --scale 12303/12500: 756004 Farkas leaves; PASS.
- xc_jx_verify.py is a fourth kernel. It imports nothing from jx_*.py or ax_*.py and has its own enclosures, rows and coverage.
- Other checkers:
  - xc_jx_tamper.py: PASS; all 6 mutations are rejected.
  - xc_rowtest.py: PASS (72,000 exact checks).
  - xc_controls.py: PASS.
  - xc_constants.py: PASS (53 checks).
  - xc_provenance.py: 0 mismatches.
  - xc_cert2_structure.py: PASS.
  - xc_robustness.py: runs to completion.
  - xc_tex_structure.py: PASS (structure only; no TeX engine).
- Disclosure: I ran the author's closure_constants.py once for information (52 checks pass; it writes nothing). Nothing was imported.

# Adversarial checks
Controls:
- E1, legacy file: 10 near-axis squares and 7 others (36.62 deg, and six at 39.80 deg). V - L_E1 is in (6.99e-5, 7.00e-5).
- Team B's rational packing at L = V: exactly admissible (136 pairs checked by SAT), with 10 near-axis and 7 other squares.
- s' witness: the X-kill value is exactly 5179048971/659181620000, and my R rows accept the witness in its gap type.
- PAIR-WITNESS:
  - R-mode: only psum:B fails, with excess 3734787/24389000.
  - X-mode: the fat rows fail.
- Route I C1c r1 open boxes equal Route II's 230 const11 unresolved boxes, box for box.

TeX findings. Each has a derivation and a repair; none changes a conclusion.
- T1. Convention C2 and the Prop. R sketch say "chord lengths vary continuously". That is false.
  - Exact counterexample: Q = [0,1]^2. Its vertical chord has length 1 on (0,1) and is empty at x = 1.
  - Repair: chord length is lower semicontinuous, so the sum budgets extend. Continuity is needed only at strict-poke ends, where K > 0.
- T2. The Section 10 list of pairs that break every route is incomplete.
  - Missing: {R,AH1}, {R,CF1}, and {R, Route III's own lemmas or certificates}.
  - Like SC1, R is a single-survivor dependency: if R fails, only III remains.
  - Repair: list all 8 pairs (xc_robustness.py).
- T3. The psum bullet says "on that line". It should say "on lines just outside the end, then take the limit".
- T4. The Lemma 7 sentence is reversed.
- Also checked and correct:
  - "R not used by III" is right.
  - "T1 not used by II" is right at the citation level, but II proves the same fact by the same argument.
  - Also correct: the component table, the v2 kill-test list (checked against bb2.py), the Route II table sums, the Route III counts (Theorem A: 57,700), and the SC1 and chain-audit numbers.

# Verdicts
- TEAM-A-R02-FIFTEEN: SOUND. This rests on my derivation and my own replay of Route I-R and I-X. Routes II and III were not replayed with my code.
- Route I-X: SOUND, CONDITIONAL on STRUCT.
- CERT-PROVENANCE: GAP.
- CONSTANTS: GAP, repaired.
- E1 control: SOUND.
- s' witness: SOUND.

# Remaining gap
- Not yet done: an own-kernel replay of Routes II and III, the provenance repair, text repairs T1-T4, and master review.
- Regimes R-B to R-E remain on [4.5625, U). E1 lies in R-E.
- G is unresolved, the recorded lower bound stays 4.5625, and the Lean objective is untouched.

### TEAM-A-R02-FIFTEEN — SOUND

Statement: for every L <= V, no admissible packing has at least fifteen tilts <= 1/64. The label COMPUTED_RIGOROUS holds relative to TKPG, the TA1 steps, SC1 and the archived derivations packing => R and T1. All of these are inherited-audited or freshly audited; none is master-accepted. I re-derived the reduction to L = V, the claim that 15 selected squares plus two arbitrary ones are covered by every route, the one-band lemma, the types, the component table and every row type. My own exact kernel replayed Route I-R: 60,230 infeasible + 128 empty leaf pairs and 2,494,612 Farkas leaves. The 920 remaining leaf pairs have f1_lo+f2_lo > D and are excluded by SC1. I did not replay SC1's certificate or Routes II/III with my own code; I checked them against their sources, the adversary reports and the file hashes. Robustness holds: every single failure of a non-shared dependency leaves at least one route. The TeX needs text repairs T1-T4 (see the report), none load-bearing.

Repair / gap: Text repairs:
- T1: chord length is lower semicontinuous, not continuous. Counterexample: Q = [0,1]^2 has vertical chord length 1 on (0,1) and an empty chord at x = 1.
- T2: add {R,AH1}, {R,CF1} and {R, Route III lemmas/certificates} to the list of pairs that break every route.
- T3: in the psum bullet, take the limit from lines just outside the end.
- T4: reverse the Lemma 7 sentence.

Evidence: teams/team-a/runs/20260923-01/xaudit-closure-writeup/REPORT.txt, teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_jx_verify.py, teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_R.json, teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_robustness.json

### Route I-X (TEAM-A-R02-JX) — SOUND

CONDITIONAL on TEAM-A-R01-STRUCT (a candidate). My own kernel replayed all 36 classes: 20,716 infeasible + 128 empty leaf pairs (all empty ones in SW) and 755,924 Farkas leaves. There is no F filter and SC1 is not used. The minimum slack is 2.74e-6, exact. I re-derived W1-W5, Prop G' and the component table, including Pin with skipped kappa values. The s' version replays with 756,004 leaves. Tamper controls: all 6 mutations are rejected. 72,000 exact row-semantics checks gave 0 failures.

Repair / gap: none needed

Evidence: teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_X.json, teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_alt.json, teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_tamper.json, teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_rowtest.py

### CERT-PROVENANCE — GAP

My own hashing found 0 mismatches against every reference that exists; the Route III per-task kill counts match, and the traces form complete trees. But 'byte-identical to the adversary pins' covers only:
- Route I: 108 full SHA-256 pins;
- two Route II files: one 5-hex and one 8-hex prefix.
These files have no adversary pin at all:
- 5 of the 6 Theorem-J certificate files, plus the summaries;
- all of certs_full;
- all 41 Route III cert2 files.
They are tied to the adversaries' replays only by the manifest and the c6f8e6f commit (both made after the audits), by count consistency, and by the author's information-only replays of the current bytes. Those replays cover Route II certs/ and Route III r=1, but not r=0. The manifest note 'Adversaries pinned the same hashes' is false for Route II.

Repair / gap: Exact repair:
- state the per-set reference table from the report;
- correct the manifest note;
- replay Route III r=0 (and ideally all Route II certs/) on the pinned bytes with a non-author kernel, and record full hashes with the results.
Not load-bearing, because Route I is fully pinned and replayed here.

Evidence: teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_provenance.json, teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_cert2_structure.json

### CONSTANTS — GAP

Nothing is false: the 52 checks pass (run for information only). But they do not cover every inequality used in the proof sketches. Missing:
- the X-mode component-end orderings;
- the G_{k+-1} end identities;
- the chord >= 1 threshold identity.
The check labelled 'Taylor bound' verifies only the value of the polynomial; the series inequalities themselves are cited, not checked.

Repair / gap: Repair supplied: xc_constants.py runs 53 independent exact checks and all pass. It includes the missing orderings and states the series bounds, which also give the sharper margin l(1/64) - s > 7.38e-6.

Evidence: teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_constants.py

### E1 negative control — SOUND

Legacy E1: 10 near-axis squares and 7 others (36.62 deg, and six at 39.80 deg), with V - L_E1 in (6.99e-5, 7.00e-5). Team B's rational packing at L = V is exactly admissible (136 pairs pass SAT) and also has 10 near-axis and 7 other squares. It lies outside the class, and nothing excludes it.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_controls.json

### s' R-witness — SOUND

The X-kill value is exactly 5179048971/659181620000, via Prop G'(b). A_x(Q2) is the fat interval and lies inside the gap [3s', 3s'+d']. My own R-mode rows accept the witness in its gap geometry. At s', (gam+d')^2 > 2 while (gam+d'-iota')^2 < 2. The R-based routes therefore depend on the official scale.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_controls.json

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_jx_verify.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_jx_tamper.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_rowtest.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_controls.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_constants.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_provenance.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_cert2_structure.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_robustness.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_tex_structure.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_X.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_X.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_R.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_R.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_alt.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_alt.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_jx_tamper.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_controls.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_provenance.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_cert2_structure.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_robustness.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_pins.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-closure-writeup/out/xc_verdicts.json
