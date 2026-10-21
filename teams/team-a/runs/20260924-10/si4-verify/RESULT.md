<!-- Materialized by the Team A spawner from the worker's structured final output (wf_7067f8f2-897). -->

# Result: si4-verify

Status: **partial**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** a candidate verified by two kernels (kernel A, non-author kc_replay; kernel B, c14x_verify 930223c9). The non-author closure check is SOUND on all 6 items: own closure code, an exact tiling check of all 10 jobs, and verification that the symmetry-derived files are genuine. This is not an analytic audit. It is CONDITIONAL on C14-TOK, C14X, TRI and the candidate round-2 merge at cff8876f (admission pending).
- **Exact gain against the ACCEPTED scopes:** none yet, because everything rests on the pending round-2 merge.
- **Conditional gain:** the moving orbit si 4 is closed. Its open list is empty under kernel A, kernel B and AND, in L1 and L2, under the std and refined rules, and with or without the 3 symmetry-derived jobs. The C14 moving count moves from 188/190 to 189/190 at L2 and from 185/190 to 186/190 at L1.
- **Remaining gap:** within k = 3, the constant orbit si 12 (28 multisets) and the moving orbit si 138 (11 multisets). Then the admission of the round-2 merge, k >= 4, and G.
- **Proposed contribution category (conditional):** progress on task C14 (Fortschritt in Aufgabe C14). Candidate; review pending.
- **Proposed decision:** publish the bytes release (done: team-a-c14r3-si4-20260925). No further computation on si 4. si 12 and si 138 stay parked until a named new constraint passes the experiment gate.

**Erratum (from si4-closure-check, F1):** the report's total leaf count 15,488,548 is wrong. The correct total is **15,399,321**, the sum of the per-job counts. This is not load-bearing.

## Report

FULL REPORT (teams/team-a/runs/20260924-10/si4-verify/REPORT.txt; the harness refused the .md rewrite, so REPORT.md holds only the progress log)

# si4-verify (Team A run 20260924-10; A-20260923-007 rev 10): both kernels and the si 4 closure
STATUS: DONE (2026-09-24, 18:50 CEST). Nothing is running.

**Claim.** TEAM-A-R10-C14R3-SI4 (claim_c14r3_si4.json), family A-14. Status: candidate. Labels: COMPUTED_RIGOROUS for the certificate facts, CONDITIONAL for the geometry.

**Object.** teams/team-a/runs/20260924-06/c14r3-moving/work4/certs/. It is read-only and was not modified. FROZEN_SHA256_SPAWNER.txt equals the copy committed at HEAD 2c1c0c40.

**Domain.**
- Admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500.
- Interiors disjoint; boundary contact allowed.
- Class C14: exactly three unsigned tilts in (1/64, pi/4], with m = tan(t/2) in [1/128, 41422/100000] and both signs. The other 14 tilts are <= 1/64.
- Open chords and generic phases as in C14-TOK.

**Statement.** Assume C14-TOK, C14X and TRI, together with the round-2 merge at cff8876f (candidate, admission pending). Then no such packing realises the moving pattern si 4 (key ((((0,0),(0,1)),),((1,2),)), one chain) or any of its 8 symmetric images. This already holds with decoupled rows only (L1), so CPL is not used.

**Not used:** WP147, CM9, F15, RC1, RP3/RP4, MP6/MP7, H16-R3, SI20, floats.

**Task 1: integrity (prefix_check.py -> PREFIX CHECK PASS).**
- All 12 frozen files match their hashes.
- The start state matches: the three START files equal the merged manifest and the files still in c14r2-merge/certs, and the START records equal the merged records.
- The three continued jobs:
  - ahh_mpm: 965 -> 1556 records; 31 T boxes.
  - chh_ppm: 521 -> 1187 records; 22 T boxes.
  - chh_ppp: 707 -> 1322 records; 19 T boxes.
- Their gzip streams are recompressed, so the compressed files are not byte prefixes. The decompressed old lines are byte-identical prefixes of the new ones.
- The summaries keep init_boxes and the old slices, the box counts add up, every new leaf lies inside exactly one old T box, and the leaf counts equal the summaries.
- Symmetry transfers (perm [0,2,1], swapping the two h squares): ahh mmp<-mpm, chh mmp<-mpm, chh pmp<-ppm. Each is a full certificate file (permuted boxes, init_boxes and signs; bytes differ from the source), and both kernels verified each one as its own sign class.
- Under the merge's order-free keyed rule, each derived job has the same key as its source. They are therefore not load-bearing: the closure is also empty without them.

**Task 2: kernels.**
- Kernel A (non-author kc_replay --dm 4, using kernel A's check_tree): 10/10 PASS. It re-checked the 24 si-4 msingles and its own F-domains, and the sha256 of the bytes it read equals the frozen sha256.
- Kernel B (byte-identical c14x_verify.py 930223c9, one view per job): 10/10 VERIFY PASS, each job complete.
- Leaves agree between the two kernels and the summaries:

| Multiset | Job | Leaves |
|---|---|---|
| ahh | mpm, mmp (each) | 2,277,543 |
| chh | ppp | 1,732,693 |
| chh | ppm, pmp (each) | 1,099,728 |
| chh | mpm, mmp (each) | 1,127,193 |
| chh | pmm | 1,410,089 |
| chh | mpp | 1,706,806 |
| chh | mmm | 1,540,805 |

- Total: 15,488,548 leaves. No disagreements.
- At most 3 compute processes ran at once. One kernel B view was killed and rerun from scratch; no partial output was used.

**Task 3: closure (closure_si4.py).**
- The script imports r2_closure.py unchanged (it equals the cff8876f blob). It pins the verdict files, re-hashes the 234 load-bearing si-4 files, and reproduces the committed round-2 si-4 lists (2 multisets) in all 8 variants.
- After adding the verified jobs, the si-4 open list is empty in every variant: kernels A, B and both (AND), in L1 and L2, under the std and refined rules. Kernel B's own order-sensitive closure_of is also empty.
- The two former multisets now have 0 and 0 uncovered sign classes (7 before).
- A trial run made before the ppp verdict arrived left exactly {c+,h+,h+} open, so ppp is load-bearing.
- Closure proof, checked by me: steps 1-4 of the merge proof, applied to si 4, with TRI used for |I| = 3.

**Task 4: release list.** RELEASE_SI4_FILES.txt has 49 rows:
- the 10 verified certificates (225,809,335 bytes);
- the 2 summaries;
- the 24 si-4 singles;
- the verdict files.

Commit kB_verdicts_si4.json. Keep kB_out/ (66 MB) and views/ (hard links) out of Git.

**Task 5: controls.**
- E1 CONTROL PASS: 7 tilts > 1/64 at U and at V, so E1 is outside C14.
- WITNESS CONTROL PASS: 23 witnesses, 0 violations; 2/2 mutants detected.
- WITNESS SI4 PASS: no witness is for si 4.
- Kernel mutants, all rejected by both kernels:
  - M1 (branch option removed): both FAIL.
  - M2 (a Farkas multiplier set to 0): both FAIL.
  - M3 (last record deleted): kernel A FAIL; kernel B marks the job INCOMPLETE. Note: kernel B's VERIFY PASS alone does not mean the job is complete; my rule requires complete = True.

**Objections.** None load-bearing. The continuation mechanism is not load-bearing, because both kernels re-verify the full tiling.

**Replay.** From si4-verify/:
- setup_views.py
- prefix_check.py
- kernels/kc/kc_replay.py views/kc_all si4 2 --dm 4
- zsh kB_runL.sh
- closure_si4.py
- mutant_si4.py M1 M2 M3
- witness_si4.py
- make_release.py

**Coverage.** Conditional on the dependencies above:
- si 4: 2 multisets and 7 sign classes -> 0.
- Moving patterns excluded: 186/190 in L1 (open: si 111, 120, 138, 185) and 189/190 in L2 (open: si 138 only, 11 multisets).
- Constant patterns unchanged at 19/21; si 20 is closed by the accepted SI20, which leaves si 12 (28 multisets).

**Relevance.**
- Validity stage: candidate verified by two kernels. This is not an analytic audit; a non-author closure check is pending.
- Gain versus ACCEPTED scopes: none yet, because it depends on the candidate round-2 merge. Bounds are unchanged: 461300/99853 < s_17 <= U.
- Potential category: Fortschritt in Aufgabe C14 (conditional; Kandidat, Prüfung offen).
- Remaining gap: si 12 and si 138, the pending admissions, k >= 4, and G.
- Decision proposed:
  - Admit as a candidate extension of the round-2 merge.
  - Publish the release list.
  - No further compute on si 4.
  - si 12 and si 138 stay parked until a new constraint is named.

## Exact statements

- **TEAM-A-R10-C14R3-SI4** [CONDITIONAL] (17 closed unit squares in [0,L]^2 with L <= 11689/2500; interiors disjoint, boundary contact allowed; exactly three unsigned tilts in (1/64, pi/4] with m in [1/128, 41422/100000] and both signs, the other 14 tilts <= 1/64; open chords and generic phases as in C14-TOK; si 4 = pattern key ((((0,0),(0,1)),),((1,2),)).): Assume C14-TOK, C14X and TRI, together with the round-2 merge at cff8876f. Then no admissible packing in C14 at L <= V realises the moving pattern si 4 or any of its 8 symmetric images. The si-4 open list is empty under kernel A, kernel B and AND, in L1 and L2, under the std and refined rules. Removing the 3 symmetry-derived jobs does not change this.
  Replay: cd teams/team-a/runs/20260924-10/si4-verify && /opt/homebrew/bin/python3 closure_si4.py
- **SI4-KERNELS** [COMPUTED_RIGOROUS] (The files in c14r3-moving/work4/certs, as listed in FROZEN_SHA256_SPAWNER.txt): Both kernels report each of the 10 frozen si-4 triple certificates as a complete, exact tiling of its F-domain. Kernel A (non-author kc_replay) gives PASS; kernel B (c14x_verify 930223c9) gives VERIFY PASS with complete = True. Leaf counts agree with each other and with the summaries: 15,488,548 in total. There are no disagreements.
  Replay: /opt/homebrew/bin/python3 -B kernels/kc/kc_replay.py views/kc_all si4 2 --dm 4; zsh kB_runL.sh
- **SI4-INTEGRITY** [COMPUTED_RIGOROUS] (Frozen si-4 continuation versus the cff8876f merged state): The frozen hashes match. For the 3 continued jobs, the decompressed cff8876f lines are byte-identical prefixes of the new certificates, and every new leaf lies inside one old T box. The 3 derived files are complete certificate files with permuted boxes and signs, not pointers. The 6 records completed earlier are unchanged.
  Replay: /opt/homebrew/bin/python3 prefix_check.py
- **SI4-CONTROLS** [COMPUTED_RIGOROUS] (Negative controls): E1 is outside C14: it has 7 tilts > 1/64. The 23 witnesses are consistent with the certificates, and none of them is an si-4 witness. Mutants M1, M2 and M3 are rejected by both kernels; for M3 kernel B marks the job INCOMPLETE rather than FAIL.
  Replay: /opt/homebrew/bin/python3 mutant_si4.py M1 M2 M3; /opt/homebrew/bin/python3 witness_si4.py

## Remaining gap

This result depends on the master admitting the round-2 merge (cff8876f), C14-TOK/C14X as used, and TRI. A non-author closure check is still pending. C14 remains open for constant si 12 (28 multisets at L2) and moving si 138 (11 multisets at L2). The class with at least 4 exceptional tilts is untouched, and G is unresolved. Bounds are unchanged: 461300/99853 < s_17 <= U.
