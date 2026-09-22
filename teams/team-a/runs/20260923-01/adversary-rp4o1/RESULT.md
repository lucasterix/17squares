<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — adversary-rp4o1

## Summary

Non-author adversarial audit of TEAM-A-R01-RP4O1 (Theorem O1, producer commit dc6dba0, upstream CHORD_CORE_THEOREM.tex c91f22d4, sha256 pinned). I re-derived lem:chain, lem:chord, the pins, the window and Steps 1-6 myself, and I wrote an independent exact kernel: pi from Euler's arctan(1/2)+arctan(1/3), sin and cos from Taylor polynomials with the Lagrange remainder, and the tables parsed straight from the tex. I read the producer's JSON only as data for comparison. Its W' endpoints and widths match mine exactly. No producer code was imported or run.

Verdict: O1 is SOUND, CONDITIONAL on lem:chain and lem:chord from the RP3/RP4 file (Team-A-audited, not master-accepted). I re-derived both lemmas.

New result, Lemma R (PROVED, with exact constants in the certificate). Hypothesis (O1-extra) is redundant. Under thm:main's hypotheses one may replace E by E'=max(0,e_H(w(delta))). The covering condition then forces w(delta)<109/100, so E'<81/20000<=(5-V)/5=811/12500. That bound implies max(L1,L2)<(V-3S)/2. So thm:main's hypotheses alone exclude up to four T squares. On all twelve C rows W'=W, and the extra bound never binds. Filed as candidate TEAM-A-R02-O1R (claim.json). It needs its own adversary.

The harness blocked writing REPORT.md and AUDIT.md in this subagent ("Subagents should return findings as text"). The audit text is therefore in this object, and the proof of Lemma R is in the docstring of lemma_R(). The spawner should transcribe these into REPORT.md.

Replay commands, run from the worktree root with PYTHONDONTWRITEBYTECODE=1 set:
- `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.py` should end with "AUDIT CERTIFICATE: ALL CHECKS PASS".
- `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-rp4o1/o1_exact_geometry_search.py` should end with "EXACT SEARCH: 0 violations".

_e1_rational_at_V.json is a copy of Team B's file, taken with `git show 49d4f23:...`, and its sha256 is checked.

## Overall

SOUND (CONDITIONAL on lem:chain/lem:chord of CHORD_CORE_THEOREM.tex, i.e. RP3/RP4 master acceptance); non-load-bearing hygiene repairs; new candidate TEAM-A-R02-O1R (Lemma R: O1-extra redundant).

## Verdicts

### 1. Step 1: chain, interior T, pins — SOUND

Re-derived. Inscribed boxes of side 1/w lie inside the squares. The interval-graph dichotomy gives a 5-chain. If any interior member were A, the chain cost would be at least 2+a+2b>V; this uses tilt<=beta for the other two interior members. The end contributions (w+1/w)/2>=1 hold for either type, and p1>=w1/2 in [0,V]^2 gives P_k^- and P_k^+ as displayed. Only the count 'at least 13 A' is used.

Evidence: research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex

### 2. Step 2: W' nonempty; (eq:phase3) implies (eq:pinnear3) — SOUND

Checked with my own enclosures: every hypothesis from (eq:bounds1) to (eq:zonecond) holds for C1-C12, so the nine-digit constants err in the safe direction. W widths equal the displayed ones exactly. W' is nonempty, and W'=W on all 12 rows (binding bound U2 on C1-C7, U1 on C8-C12). The smallest W' width is 2.2464e-5 (C12). S>=b is in (eq:chaincond). I checked exactly that L2=max_k(P_k^+ - Z - kS) and U2=min_k(P_k^- + Z - kS).

Evidence: teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.json

### 3. Step 4: reflected pinned square — SOUND

The reflection is exact: V-[P1-,P1+]=[P3-,P3+]. The reflection can also be replaced by a direct argument: V-q3-p2<Z is equivalent to c>P3^+ - Z - 3S, which holds because c>L2; and V-q3-p2>-Z is equivalent to c<U2. For a T square, distance <Z<=ell_R(w(beta))/2<=ell_R(w)/2 gives a chord >R. The square is T, so it is distinct from the counted A squares.

Evidence: teams/team-a/runs/20260923-01/adversary-rp4o1/o1_exact_geometry_search.json

### 4. Step 5: every A interval containing q0 also contains V-q3 — SOUND

omega=p+ell_H(w)/2>=w-H(w^2-1)/2=1-e_H(w)>=1-E, using p>=w/2 and convexity of e_H with e_H(1)=0. The inequalities alpha<c<V-q3<1-E<=omega are strict exactly where needed, and no genericity is needed for V-q3. The margin is at least c-L1: tight near the lower end of W'.

Evidence: teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.py

### 5. Step 6: count — SOUND

On the line x=V-q3, four A chords >=H plus a T chord >R would exceed 4H+R=V, so n(V-q3)<=3. Step 5 gives n0<=n(V-q3). Each A square hits at least one q_j, and multiple hits only increase the sum, so 13<=12, a contradiction.

### 6. Fourth T unused; the F-row remark — SOUND

O1 uses nothing about T squares beyond the three pinned ones: no visibility, no Z_H and no Q*. On all 13 F rows every thm:four hypothesis holds with my kernel, and 2c_+ + 3S<V with a margin of 0.079 to 0.128. The O1 argument runs inside the F windows: Z_R serves at k=3, and Z_H chords are >=H>R.

Evidence: teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.json

### 7. Certificate replay, coverage, corollaries, E1 — SOUND

12/12 rows are certified with my own kernel. The gains over thm:four hold as stated: (4.4,8.20), (4.5,8.14), (4.6,7.99), (4.7,7.85) and the new rows (4.8,7.73), (4.9,7.60), (5,7.46). There is also an unmentioned gain of +0.01 deg at delta=4 (C5 vs F6). O1 does not cover F5 (3.5, 8.23). The corollaries from C12 and C7 are strict and correct. In both E1 sources, 7 tilts are certainly >8.28 deg. PAIR-WITNESS, s', N1 and NCORE_r1 each have a tilt >8.28 deg, so none of them lies in any O1 domain.

Evidence: teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.json

### 8. Counterexample attempts — SOUND

I made 43,200 exact polygon-chord checks with rational rotations, biased toward the extremes: squares touching the left wall, tilts at delta and beta, pins at the endpoints, and c at 1e-9 from each end of W'. There were 0 violations; this is COMPUTED sampling, not a proof. The coarse abstraction of thm:main does admit (n0..n3)=(4,3,3,3) and n(V-q3)=0 using the interval (0,S), but that interval is not realisable (it needs w=1 and S=1). So Step 5's refined endpoint bound is essential, and it is correctly used. A W' that is empty while W is nonempty occurs only with an inflated E. An exact example is delta=0, beta=1 deg, E=1/5. Lemma R removes this case.

Evidence: teams/team-a/runs/20260923-01/adversary-rp4o1/o1_exact_geometry_search.py, teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.py

### 9. Statement hygiene — REPAIRABLE

None of these issues is load-bearing. (a) (O1-extra) is redundant (Lemma R). (b) The nonemptiness step of W' also uses S in (1/2,1] and E>=0, through thm:main's own argument. (c) a>=b and n0<=4 are unused. (d) claim.json gives producer_commit c91f22d4, which is the upstream commit; the candidate itself is at dc6dba0. (e) The dependencies should state that lem:chain and lem:chord are CONDITIONAL on RP3/RP4 master acceptance.

Repair / gap: State O1 under thm:main's hypotheses alone, citing Lemma R. Set producer_commit to dc6dba0 and list c91f22d4 as the upstream dependency. Name lem:chain and lem:chord explicitly as conditional dependencies.

Evidence: teams/team-a/runs/20260922-01/rp4-audit-adversary/claim.json

## excluded_domains_if_sound

At L<=V=11689/2500, no packing has all tilts<=beta and at most four tilts>delta, for (delta,beta) = (1/64 rad, 8.28), (0.5, 8.28), (2, 8.27), (3, 8.24), (4, 8.21), (4.4, 8.20), (4.5, 8.14), (4.6, 7.99), (4.7, 7.85), (4.8, 7.73), (4.9, 7.60) and (5, 7.46), with delta in degrees unless marked and beta in degrees. By Lemma R (candidate), the same exclusion holds for every parameter set satisfying thm:main's hypotheses. This is a restricted-angle result only. The bound 4.5625 and G are unchanged, and E1 lies outside every domain.

## adversary_should_attack

For TEAM-A-R02-O1R, attack three things. (1) The E-reduction: does E' really satisfy every hypothesis, and is the reduction legal for real, non-rational parameters? (2) The bound w(delta)<109/100: the derivation from S<=ell_H and 4S>V-1+E', H>V/5, and the exact value g(109/100)>0. (3) The claim b>(V-3)/2, which uses a<=1/w(delta)<=1. For O1 itself, the remaining conditional inputs are lem:chain (the interval-graph colouring) and the lem:chord strict-R case, both awaiting master acceptance.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-rp4o1/o1_kernel.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-rp4o1/o1_exact_geometry_search.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-rp4o1/o1_exact_geometry_search.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-rp4o1/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-rp4o1/_e1_rational_at_V.json
