<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit:joint-lp-decide

## Summary

Adversarial audit of joint-lp-decide (TEAM-A-R02-JOINT-TILE). The producer files are uncommitted, so I pinned them by sha256: JOINT_BUDGET.md 63ba0e4c, verify_certs.py b6c4510f, certs/const11 18174..., certs_patch 9ff2a357. The harness would not let me write REPORT.md from this subagent, so this output is the audit report for the spawner to put into the directory. My checkers and their outputs are in xaudit-joint-lp-decide/.

What I did:
1. Re-derived every step by hand from TOKEN_STRUCTURE (cor:packing, lem:gaps, cor:pin), xaudit-C sec. 1 and SAME_CELL:
   - R's atoms as used by the LP;
   - Lemmas 2.1-2.4, including the extreme-vertex normals for all four sides and both signs;
   - Lemmas 3.1-3.5 for arbitrary kappa;
   - the symmetries and the tilt reduction.
2. Wrote my own Fraction verifier (xv_verify.py). It imports nothing from the producer, derives its own rows (poke normals from sign logic, not a table), uses its own enclosures (K=(w^2-1)/2, sqrt2 bound 1414213563/10^9) and its own tree and partition checks. It replayed every certificate:
   - weak run: six classes COMPLETE, 3,086,627 Farkas leaves;
   - no-pruning run: five classes COMPLETE, 2,756,014 leaves;
   - const11 patch: 2822 boxes and 1,774,752 leaves verified, 230 uncovered, all inside F>D boxes.
   Leaf counts and minimum bounds match the producer's. Disclosure: my first uncentred bound was too weak (it lost the correlation through the shared normal n) and rejected 3 leaves. I replaced it with the valid centred bound; the certificates were never at fault.
3. Tamper tests (xtamper.py) show my verifier is not vacuous:
   - swapping the lo/hi normals or flipping sigma fails 150/150 records in each class tested;
   - dropping an option or claiming a false regime is always rejected.
4. Exact controls (xcontrols.py): 40,800 checks of the chord and poke-row semantics; separation rows against exact clipped overlap area (500 pairs, 167 exact contacts); 600 pokesum pairs; family C's s' witness satisfies every row of its type; PAIR-WITNESS fails only pokesum B (3734787/24389000, which is its known R excess times K1K2); E1 has 7 tilts above 1/64, 10 at or below, and is not excluded.
5. Own exact replay of the C2 near-miss (xc2_replay.py).

pkill check: two core-plus-x processes (PIDs 17813 and 18462, both 'bb2_search.py 1 jb cert2/r1_jb') are hung. All 16 of their pool workers were respawned at the same second, 02:33:21, and have used almost no CPU since, so the parents are waiting on lost tasks. The r1_jb log shows that search was re-run to DONE at 02:34:10. I found no other hung Team-A processes. I did not kill anything; the spawner can terminate those two process trees once core-plus-x confirms its output.

Minor documentation issues:
- JOINT_BUDGET sec. 5 gives the finest boxes as MMAX/128, but the files show MMAX/256 for weak const11 (sec. 5c has it right) and MMAX/512 for the patch.
- The producer's REPORT.md is stale (still IN PROGRESS, only switch0 logged).
- claim.json has producer_commit null.

Replay (from xaudit-joint-lp-decide/, python /opt/homebrew/bin/python3):
- xv_verify.py certs|certs_full|certs_patch CLASS 4
- xcontrols.py (expected last line: ALL CONTROLS PASS)
- xc2_replay.py (expected: C2 REPLAY OK)
- xtamper.py CLASS 150 (expected: TAMPER CONTROLS PASS)

### JB-COVER — SOUND

Re-derived all steps.
- Fat containment: open-piece extension of the gap atom; for a=0 the open projection contains generic probes.
- p <= gamma*K < min(a,c) holds because gamma*max(a,c) < 1. The limit chord at X lies in a closed H_M with M in 0..4, and the poke rows are equivalent to M <= y_lo and y_hi <= M+gamma. Extreme vertices: L (e1,e2)=(-1,sg), R (1,-sg), B (-sg,-1), T (sg,1); these reproduce POKE_NORMALS.
- Pokesum: sum atom at the limit, and p/K <= chord also when p <= 0.
- Lemma 3.1 components: kappa(s-) >= k and kappa(d+) <= k make both probe neighbourhoods full.
- Lemma 3.3: sup A_j >= (w+f)/2 >= 1 > s.
- Prop 3.4: M_1 and M_2 both nonempty force d < a_2 < s.
- Switch pieces: (s+a_2, 2s) and (2s+a_1, 2s+a_2) are full.
- Reflections: H_m <-> H_{4-m}, kappa~(phi) = 3 - kappa(s+d-phi), r <-> 3-r.
- MMAX^2 + 2 MMAX - 1 > 0.
All rows are non-strict, so boundary contact is allowed. Exact controls A-C found 0 failures.
The dependency on R's derivation (TKPG, xaudit-C sec. 1) is inherited-audited; I re-checked the parts the LP uses.

Repair / counterexample: No counterexample. Tried exact random rational squares and pairs on every side and both signs, and exact boundary contacts.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xcontrols.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xcontrols.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xv_verify.py

### JB-TILE-WEAK (Theorem J, candidate TEAM-A-R02-JOINT-TILE) — SOUND

My own verifier replayed certs/ for all six classes: COMPLETE.
- Leaves: 22677, 85042, 80143, 570641, 554151, 1773973.
- Minimum certified bound 3.087e-7 (const01/const10). It is exact and positive, so its size does not matter.
- The partition covers every cell pair (unordered pairs for const) with exact quadrant splits.
- 1742 regime boxes were re-checked with my own f enclosure (f1_lo + f2_lo > s+d).
The result is a statement about R; it combines with JB-COVER.

Repair / counterexample: Documentation only: JOINT_BUDGET sec. 5 should say the finest const11 weak boxes are MMAX/256, not MMAX/128.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xv_results/, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xv_run_all.log, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xtamper.py

### JB-TILE-STRONG5 — SOUND

certs_full/ replayed COMPLETE for switch0, switch1, const00, const01 and const10.
- Leaves: 32801, 100978, 247877, 1205544, 1168814.
- The 32 empty variable boxes in each switch class are proved empty: A_1 lies in [s, s+a_2], which has length at most s, but f_1 >= f_lo > s.
- The const11 patch is INCOMPLETE as the producer states: 230 LP-feasible boxes at width MMAX/512, all sub-boxes of weak-run F>D boxes.

Repair / counterexample: None needed. const11 with F>D stays undecided by R.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xv_results/

### JB-COR — SOUND

Sound as a CONDITIONAL statement. The chain is: a packing at L <= V is a packing in [0,V]^2; cor:packing applies at delta=1/64, s=3937/4000 <= ell(1/64); after transposition it satisfies R (xaudit-C sec. 1); JB-COVER puts it in one of six classes; JB-TILE-WEAK then forces F > D, which SC1 excludes. The fresh sc1-audit of this run says SOUND, conditional on TKPG and TA1, pending master.
The reformulation 'at least three tilts > 1/64 rad' follows directly. M1 is not needed, because Q_1 and Q_2 in R have arbitrary tilts.
E1 control: 7 tilts above 1/64 and 10 at or below, so E1 is not excluded.
It does not close G.

Repair / counterexample: Wording: drop 'with M1'. Name the dependencies as TKPG, xaudit-C sec. 1 and SC1.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xcontrols.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/RESULT.json

### RUN01-W-BUG — SOUND

Exact check: on the box [41421/100000, 41422/100000], w(m0) - w(m1) = 5.92e-11 > 0, so the old w_lo is not a lower bound there, and the old f_hi = f(w(m0)) is not an upper bound.
The jlp.py fix, min(w(m0), w(m1)) with the sqrt2 upper bound SQRT2_HI, is correct.
Run-01 used non-point boxes only in its timing scripts: [0,MMAX], [3/10,4/10], [38/100,40/100], [0,1/10], [0,1/20]. On each of these w(m0) is the true minimum, so the bug was harmless there too.

Repair / counterexample: Wording: 'not a lower bound on SOME boxes with m1 > sqrt2-1, exactly those with w(m1) < w(m0)'. On [4/10, MMAX], w(m0) IS a lower bound.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xcontrols.json

### witness: s' control (gap type) — SOUND

Family C's exact R witness at s'=12303/12500 satisfies every row of its gap type, using my own rows at s'.
- Largest always-row value: -3.2e-6.
- Every poke disjunction has a true option; pokesum B and separation hold.
So the LP of one branch is feasible on the point box. At the official scale the gap type is empty exactly, because f >= sqrt2-gamma > d (7071^2 < 2*5000^2).

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xcontrols.json

### witness: C2 near-miss — GAP

My own exact evaluator confirms the numbers: 7 violated atoms, largest violation 1.379e-5, total 7.2607e-5, below 2 eta_lo = 0.031514; F - D = 0.01576.
Both fat intervals meet C_1 in both axes; Q2 only by 6.7e-6 / 6.9e-6. So C2 as literally stated is refuted.
Two overstatements in 'what_it_shows':
- It is an exact configuration VIOLATING R, not an R configuration.
- Q2's fat interval overshoots [s, 2s+d] by 6.9e-6, so it fails const11's fat rows.
'SC1 is still needed' is HEURISTIC: the witness only bounds the achievable margin, it does not show R is feasible there.

Repair / counterexample: Exact rewording: 'an exact configuration eps-close to R (total atom excess 7.26e-5 < 2 eta) whose fat intervals meet C_1; it refutes C2 as literally worded, not the containment variant; heuristically, R-only certificates cannot decide const11 F>D with margin above ~7e-5'.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xc2_replay.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xc2_replay.log

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xv_verify.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xcontrols.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xc2_replay.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xtamper.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xv_run_all.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xcontrols.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xcontrols.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xc2_replay.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xv_results/
