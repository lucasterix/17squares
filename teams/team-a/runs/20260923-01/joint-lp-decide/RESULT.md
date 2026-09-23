<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — joint-lp-decide

## Summary

Worker joint-lp-decide (family A-JOINT). I rewrote run-01's LP relaxation of family C's relaxation R as jlp.py. While doing so I found a real bug in run-01: on tilt boxes with m1 > sqrt2-1 it used w_lo = w(m0), which is not a lower bound there. Fixed. I then wrote an independent verifier, verify_certs.py. It imports nothing from jlp.py, derives every row itself from the geometry, has its own interval code and uses no LP. It lower-bounds each Farkas combination over the whole tilt box and variable box, and it also checks branch validity, that every disjunction is fully split, that all leaf pairs are certified, and that the boxes partition the domain.

JOINT_BUDGET.md contains:
- Proofs that R implies each row. The rows are fat containment, walls, poke rows (the chord at the band boundary lies in one closed gap, with a table of edge normals), poke sums and separation.
- A coverage proof for arbitrary nondecreasing kappa, built from three lemmas. The component lemma says the fat interval has length >= sqrt2-gamma > d, so it never lies in a gap. The boundary-column lemma is derived from R's own atoms. Reflections and relabelling reduce everything to six classes (const00, const01, const10, const11, switch0, switch1). No other class exists: r in {2,3} is covered by reflection, and distinct columns can only be (1,2).
- A proof of the direction of the linearisation and Theorem 4.1: LP infeasible on a box => no R configuration of that class with tilts in that box.

Results:
- Weak form (F <= D pruning), all six classes tiled: 0 unresolved boxes, 0 witnesses. The verifier reports COMPLETE for every class, with about 2.57M Farkas leaves in total.
- Strong form (no pruning): COMPLETE for switch0, switch1, const00, const01 and const10.
- For const11, a patch run re-tiled its 340 F>D boxes: 2822 are certified and 230 are still LP-feasible at the minimum width. Starting from these, a heuristic local search reached an exact rational configuration with total excess 7.26e-5 and seven violated atoms, each of order eps. That configuration is written up in c2_counterexample.py. So R really is eps-close to feasible in that F>D region, SC1 remains needed there, and family C's conjecture C2 is false as literally stated.
- The expected eps barrier did not appear for F <= D: the component lemma excludes gap hiding exactly, before any LP is set up.

Controls all pass:
- At s', the LP is FEASIBLE on family C's R witness (a gap type).
- PAIR-WITNESS fails only the row 'pokesum B', which matches the atom it violates in R.
- Direction tests: 3056 R-satisfying squares (546 of them poking) satisfy both the jlp rows and the verifier's rows; the var-boundary code path and the pair rows are tested too.
- E1 has 7 tilted squares, so it is outside the class.
- tamper_test confirms the verifier rejects corrupted certificates.

Things you need to know:
(1) REPORT.md is stale. It still holds the early skeleton and log only, because the harness blocked writes to report files. The current content is in JOINT_BUDGET.md, claim.json and this output.
(2) Process incident: at about 02:33 I ran `pkill -f "multiprocessing.spawn" -P $(pgrep ...)` and the pgrep came back empty. BSD pkill then most likely took '-P' as a second pattern and killed every multiprocessing pool worker of this user, including other workers' pools (jx_tile.py, bb2_search.py and others). Their pools respawned, but tasks that were in flight may be lost and those runs may hang. Please check them.
(3) Certificates are large: certs 65M, certs_full 51M, certs_patch 26M. Theorem J needs only certs/.

## Status: theorem

### JB-COVER — PROVED

Every configuration of R(r,kappa) at the official scale, after a relabelling of Q1,Q2 and the reflections x->V-x, y->V-y, satisfies all rows of one of six linear types const(k,r) (k,r in {0,1}) or switch(r) (r in {0,1}, a=a_2 in (d,s)) for any tilt box containing its two tilts. Rows: fat containment, walls, poke disjunction {nopoke | chord at boundary in one closed H_M, M=0..4}, poke sums K2 p1+K1 p2 <= gamma K1 K2 at shared boundaries, 8-way separating axis.

Domain: Two closed unit squares, tilts reduced to (-45,45] deg (m=tan(|t|/2) in [0,41422/100000]), any r, any nondecreasing step kappa on (d,s); boundary contact allowed; R's generic-phase rule

Replay: `cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide && /opt/homebrew/bin/python3 controls.py`

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/JOINT_BUDGET.md

### JB-TILE-WEAK (Theorem J, candidate TEAM-A-R02-JOINT-TILE) — COMPUTED_RIGOROUS

At V=11689/2500, s=3937/4000 there is no configuration of R(r,kappa) with f1+f2 <= s+d.

Domain: official scale; all classes; complete tiling of m in [0,MMAX]^2, both signs

Replay: `cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide && /opt/homebrew/bin/python3 verify_certs.py switch0 switch1 const00 const01 const10 const11`

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/certs/, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/verify_certs.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/explore/verify_const11.log

### JB-TILE-STRONG5 — COMPUTED_RIGOROUS

No configuration of R at all (no F<=D restriction) in classes switch0, switch1, const00, const01, const10.

Domain: official scale

Replay: `cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide && /opt/homebrew/bin/python3 verify_certs.py --dir=certs_full switch0 switch1 const00 const01 const10`

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/certs_full/

### JB-COR — CONDITIONAL

No admissible packing in [0,L]^2, L<=V, has fifteen squares of unsigned tilt <= 1/64 rad; with M1, every admissible packing at L<=V has at least three squares tilted > 1/64 rad.

Domain: all L <= V; E1 (7 tilted squares) is consistent

Replay: `as JB-TILE-WEAK; depends on xaudit-C sec.1 (packings satisfy R) and SC1 (used only for const11 with F>D) and M1`

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/JOINT_BUDGET.md, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/claim.json

### C2-REFUTED — REFUTED

Family C's CONJECTURED C2 (fat intervals meeting missing bands => total excess >= 2 eta = 0.0315) is false as literally stated: exact rational configuration (r=1, kappa==1, Q1 axis-parallel at (s+1/2,s+1/2), Q2 m=414211459/10^9 sigma=-1 at (2337800113,2337799887)/10^9) has exact total excess about 7.26e-5, F-D = 0.0158.

Domain: R at official scale, F > D; a containment variant of C2 is not refuted (Q2 overshoots 2s+d by 6.9e-6)

Replay: `cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide && /opt/homebrew/bin/python3 c2_counterexample.py`

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/c2_counterexample.py

### CONST11-FD-UNRESOLVED — HEURISTIC

In class const11 with F > D, 230 boxes of m-width 20711/25600000 remain LP-feasible (listed with LP points in certs_patch/const11.summary.json); 2822 patch boxes certified; R is eps-close to feasible there.

Domain: const11, F > D only

Replay: `cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide && /opt/homebrew/bin/python3 verify_certs.py --dir=certs_patch const11`

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/certs_patch/const11.summary.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/explore/verify_patch_const11.log

### RUN01-W-BUG — PROVED

run-01 joint_lp.Tilt enclosure w_lo = w(m0) is not a lower bound on boxes with m1 > sqrt2-1 (w is unimodal, max at sqrt2-1); fixed in jlp.py by min(w(m0),w(m1)). Harmless for run-01's point boxes.

Domain: run-01 joint_lp.py @70ac1e4

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/base/joint_lp.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/jlp.py

### Witness s' control (gap type)

LP FEASIBLE on family C's exact R witness at s'=12303/12500; the gap type becomes empty at the official scale because f > d

### Witness C2 near-miss

Exact R configuration with total excess 7.26e-5 in const11, F>D: refutes C2 as stated and shows SC1 is still needed for that region

## Remaining gap

Theorem J closes the F <= D branch of R. The corollary still depends on xaudit-C sec.1 and on SC1, which is needed only for const11 with F > D, where 230 LP-feasible boxes remain and eps-close near-misses exist. Before any promotion, Theorem J needs a non-author adversary and master review. Beyond that, G stays open: packings with at least three squares tilted above 1/64 rad outside FF1/RP3/RP4/MP6/MP7, and the Lean objective. REPORT.md was not updated past its initial skeleton because the harness blocked report-file writes.

## Adversary should attack

Lemma 3.1/3.5: fullness of the probe neighbourhoods (ks)^- and ((k+1)s+d)^+ and of the switch pieces for arbitrary kappa, and the claim that the other square forces d<a_2<s. Lemma 2.4: identification of the two edges at the extreme vertex (p <= gamma*K < min(a,c)), and the POKE_NORMALS table in both codes. Lemma 3.3, the boundary-column lemma derived from R. The symmetry reductions: x/y reflections, label swap in the const classes, and the tilt reduction to [0,MMAX]. The w/f enclosures near 45 degrees, where a run-01 bug sat. The verifier's lower bound and its allowed-row bookkeeping. The inherited derivation of R (xaudit-C sec.1), which is load-bearing. Also check whether the pkill incident hung any other worker's runs.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/JOINT_BUDGET.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/jlp.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/tile.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/verify_certs.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/controls.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/tamper_test.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/c2_counterexample.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/myR.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/regressions.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/regressions.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/base/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/certs/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/certs_full/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/certs_patch/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide/explore/
