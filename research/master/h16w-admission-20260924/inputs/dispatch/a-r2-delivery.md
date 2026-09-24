<!-- Materialized by the Team A spawner from the worker's structured final output (wf_4170cbe7-b0b). -->

# Result — c14r2-merge (round-2 two-kernel merge)

## Summary

Round-2 C14 merge is done and both kernels agree on every job. I hard-linked the cbdaffe base (6490 files, bytes identical to its manifest at start and end) and all six round-2 shards (1642 new files) into c14r2-merge/certs/, with 0 conflicts. Kernel A (non-author) and the non-author coupled/triple extension from c14r2-kernelA-coupled had 0 FAIL and 0 UNSUPPORTED. The producer verifier (kernel B), run in 9 restartable views, gave VERIFY PASS on all 9 with 0 failures. 0 of 8606 jobs differ in complete status between the kernels. Exact leaf counts are equal on all 1497 new or changed complete jobs (40,042,052 leaves), and the open sets are identical in both modes. Conditional on C14-TOK and C14X, results are: (i) decoupled only, 19/21 constant orbits (110/120 hole pairs) and 185/190 moving orbits; (ii) with the non-author coupled verdicts, 19/21 constant and 188/190 moving. si 12 drops from 165 open multisets to 34 decoupled / 28 coupled. si 4 drops from 59 to 2, because mov-d's unverified {b,c,h} and {c,h,e} triples now verify in both kernels. The cbdaffe disagreement on si 20 is resolved: both kernels now give 88 open without and 72 with coupled certificates. The moving_orbits_excluded field below is the decoupled count (185); with coupled certificates it is 188. Unchanged base results and the coupled kernel's earlier verdicts were reused only on byte-identical files, and fresh random re-checks found them identical (926 kernel-A and 932 kernel-B base jobs, 18 coupled/triple jobs). The E1 control, the 23-witness consistency control and the witness mutants all pass. E1 has 7 tilts above 1/64, so it is outside C14. G is unresolved and the interval 147/32 <= s_17 <= U is unchanged.

- constant_orbits_excluded: 19
- moving_orbits_excluded (decoupled): 185
- kernels_agree: True
- disagreements: ['No kernel disagreement at job level. 0 of 8606 jobs differ in verified-complete status, exact leaf counts are equal on all 1497 new or changed complete jobs, and the open sets are identical in both modes.', 'The cbdaffe disagreement on si 20 (kernel A 88 vs kernel B 72 open) is resolved. The non-author coupled kernel passes the 8 si-20 cpairs, so both kernels now leave 88 open without and 72 with coupled certificates.', "This is not a kernel disagreement. The producer's own closure program (closure_of, which looks jobs up in cell-enumeration order) leaves si 12 with 85/75 open multisets instead of 34/28, because const12 has same-cell pm jobs but no mp jobs. The order-free lookup is proved sound in REPORT.txt, step 3, and is also kernel A's own convention. No count of excluded orbits changes."]
- remaining_open: "Everything is conditional on C14-TOK and C14X. Constant si 12 has 28 open multisets with coupled certificates (34 decoupled only) and si 20 has 72 (88). Moving si 4 has 2 open multisets in both modes: {0e001e11, 0e111e22, 0e111e22}, which lacks one sign class (mov-d's mpm job), and {0e111e11, 0e111e22, 0e111e22}. Moving si 138 has 11 open multisets with coupled certificates (39 decoupled only), all containing the hole cell 1e220e22. With decoupled certificates only, si 111 (1 multiset), si 120 (6) and si 185 (9) are also open. Exact decoupled relaxation witnesses mean decoupled jobs can never close si 111 and si 120. The si-20 closure of c14-orbit20-2 uses the strengthened W+/S1/S2 relaxation and is a separate candidate, not merged here. Master acceptance of C14-TOK, C14X and the coupled rows is still pending. C14 covers only the exactly-three-tilts class, G is unresolved and 147/32 <= s_17 <= U is unchanged."

## Report

# c14r2-merge -- round-2 merge of the C14 certificate set, verified by two kernels
(Team A, run 20260923-04; the harness refused REPORT.md, so this is REPORT.txt)

STATUS: DONE (2026-09-24, 15:20 CEST). Nothing is running.

- Claim ID / family: TEAM-A-R02-C14X-MERGED-R2 (claim.json), family A-14. It supersedes, as a certificate set,
  TEAM-A-R02-C14X-MERGED (c14-merge, cbdaffe) and merges the round-2 shards const12, mov-a, mov-b, mov-c,
  mov-coupled and mov-d, using the non-author coupled verdicts of c14r2-kernelA-coupled.
- Producer inputs:
  - c14-merge/certs @ cbdaffe: 6496 files, all equal to MERGED_CERT_MANIFEST.json, both at the start and at the end;
  - c14r2-shards/*/certs: working-tree files, uncommitted. Every file is pinned by sha256 in
    MERGED_R2_CERT_MANIFEST.json (sha256 18af8575...a77d). None changed during this run (logs/stability.log).
- Status: candidate. Label COMPUTED_RIGOROUS for the certificate facts, and CONDITIONAL.
- Domain:
  - admissible packings of 17 closed unit squares in [0,L]^2, L <= V = 11689/2500 (container [0,V]^2);
  - interiors disjoint, boundary contact allowed, open chords, generic phases (C14-TOK);
  - class C14: EXACTLY three unsigned tilts in (1/64, pi/4], with m = tan(t/2) in [1/128, 41422/100000] and
    both signs; the other fourteen tilts are <= 1/64;
  - constant hole structures (21 orbits, 120 hole pairs) and Lemma-M moving patterns (190 orbits).
- Dependencies:
  - TEAM-A-R02-C14-TOK, the parts the producers cite ((c),(e),(g) constant; (c),(d),(e) moving). Candidate,
    audited SOUND, NOT master-accepted.
  - C14X.md ss1-4 and s6 (TEAM-A-R03-C14X-W14/-CONST/-MOVE). Candidates, audited SOUND, NOT master-accepted.
  - Mode C results only: the coupled rows (ch, coupled tc, pk lc/hc), derived independently in
    c14r2-kernelA-coupled/DERIVATION.md. Candidate.
- Not used: WP147, CM9, F15, RC1 (master-accepted but not needed); RP3/RP4; MP6/MP7; C13-TOK; RD-EXT; H16-R3;
  S1/S2/W+. Floats are not used anywhere.

## Result (identical under both kernels)

| mode | constant orbits excluded | hole pairs | moving orbits excluded | one-chain / two-chain |
|---|---|---|---|---|
| (i) decoupled only, kernel A (non-author) | 19/21 | 110/120 | 185/190 | 76/80, 109/110 |
| (i) decoupled only, kernel B (producer) | 19/21 | 110/120 | 185/190 | 76/80, 109/110 |
| (ii) with coupled, non-author coupled kernel | 19/21 | 110/120 | 188/190 | 78/80, 110/110 |
| (ii) with coupled, kernel B | 19/21 | 110/120 | 188/190 | 78/80, 110/110 |

Change from cbdaffe (175/190 moving):
- Decoupled, both kernels: +10 moving orbits: si 8, 30, 112, 123, 136, 155, 166, 168, 182, 186.
- With coupled rows: +3 more: si 111, 120, 185.
- Constant: unchanged at 19/21. si 12 goes from 165 open multisets to 34 (decoupled) / 28 (coupled).
  si 20 is 88 / 72.
- The cbdaffe disagreement on si 20 (88 vs 72) is RESOLVED: the non-author coupled kernel now passes the 8 si-20
  cpairs, so both kernels give 88 without and 72 with coupled jobs.

Exact open set (OPEN_SET_R2.json, and open_signs.json per sign class). It is the same in both kernels.
Cells are written ix lx iy ly.
- Constant si 12, holes {(0,1),(1,2)}:
  - with coupled, 28 open: 0001-0002-0102, 0001-0002-0B02, 0001-0102-0102, 0001-0102-0B02, 0002-0101-0102,
    0002-0101-0B02, 0002-0102-0102, 0002-0102-010B, 0002-0102-0B02, 0002-010B-0B02, 0101-0102-0102,
    0101-0102-0B01, 0101-0102-0B02, 0101-0102-0B0B, 0101-0B01-0B02, 0101-0B02-0B0B, 0102-0102-0102,
    0102-0102-010B, 0102-0102-0B01, 0102-0102-0B02, 0102-0102-0B0B, 0102-010B-0B01, 0102-010B-0B02,
    0102-010B-0B0B, 0102-0B01-0B02, 0102-0B02-0B0B, 010B-0B01-0B02, 010B-0B02-0B0B (137 uncovered sign classes);
  - decoupled only, 6 more: 0001-0002-0101, 0001-0002-010B, 0001-0101-0102, 0001-0101-0B02, 0001-0102-010B,
    0001-010B-0B02.
  - This equals const12's own refined lists.
- Constant si 20, holes {(1,1),(2,2)}: 72 with coupled, 88 decoupled only (as at cbdaffe).
- Moving si 4: 2 multisets in both modes.
  - {0e001e11, 0e111e22, 0e111e22}: ONE uncovered sign class, (0e001e11 -, 0e111e22 -, 0e111e22 +). This is
    mov-d's unfinished mpm job.
  - {0e111e11, 0e111e22, 0e111e22}: 6 sign classes.
  - mov-d's {b,c,h} and {c,h,e} triples were complete but unverified at the shard; both kernels now verify them.
    That takes si 4 from 4 to 2.
- Moving si 138: 11 open with coupled, 67 sign classes. With A=1e110e11, B=1e110e22, C=1e120e22, D=1e220e11,
  E=1e220e22 (the hole cell), G=1e220e12 and H=1e120e11, they are AEE, BDE, BEE, BEG, BEH, CDE, CEE, DEE, EEE,
  EEG and EEH. CDE lacks 3 sign classes. Decoupled only: 39 open.
- Decoupled only, also open:
  - si 111: {0e000e11, 0e001e22, 0e110e00};
  - si 120: {x, 0e001e22, 1e220e00} for x in 0e000e00, 0e000e11, 0e000e01, 0e110e00, 0e010e00, 0e010e01;
  - si 185: {a, x, 0e220e00} for a in {0e110e00, 0e110e11, 0e110e01} and x in {0e111e22, 0e221e22, 0e121e22}.
  - Exact decoupled relaxation witnesses exist for si 111 and 120 (mov-coupled), so decoupled jobs can never
    close those two.

Kernel disagreements: NONE at job level.
- 0 of 8606 merged jobs differ in verified-complete status.
- The exact leaf counts are equal on all 1497 new or changed complete jobs (40,042,052 leaves: pairs 1,941,628;
  cpairs 2,915,559; mpairs 8,871,040; mtriples 21,128,822; mcpairs 384,521; mctriples 4,800,482).
- The smallest normalised Farkas margin is 2.95e-9 in both kernels (mpairs_111_0e000e01-0e110e00_mp, depth 28).
  The arithmetic is exact.
- The two non-author drivers (xa_replay 2-D and kc N-D) agree on all 1359 decoupled pair jobs they both checked.
- One closure-PROGRAM difference, which does not change any count of excluded orbits:
  - The producer's own closure_of, run on kernel B's union report, leaves si 12 with 85 (decoupled) / 75
    (coupled) open multisets instead of 34 / 28.
  - Cause: it looks jobs up in cell-enumeration order. const12 ran the same-cell pairs as pp, pm and mm only,
    with no mp, and closure_of does not let pm stand for mp.
  - The order-free lookup is sound (Proof, step 3). It is also kernel A's own convention: xa_closure stores both
    orders of every pair.
  - On every moving pattern and on si 20, closure_of equals my rule.
  - Clarification for const12's report: its 75 -> 34 step comes entirely from this order-free matching. On this
    data the refined sign-wise rule gives the same open sets as the order-free std rule.

## Proof (why verified complete jobs exclude structures; my derivation)

Setting. P is an admissible packing of 17 closed unit squares in [0,L]^2, L <= V (so in [0,V]^2),
interiors disjoint, boundary contact allowed, lying in C14 (exactly three unsigned tilts in (1/64, pi/4]).
By C14-TOK and C14X ss1-3, 6 (candidates; not re-audited here), after one of the 8 symmetries the fourteen
A squares realise the tokens of one constant structure si (hole orbit) or one Lemma-M moving pattern si, and
each T square k = 1, 2, 3 lies in exactly one cell c_k of si (x-component with sub-label, y-component with
sub-label), has a sign s_k and an unsigned tilt parameter m_k = tan(t_k/2) in [1/128, 41422/100000].
For every nonempty I in {1,2,3}, the core centres together with the T squares k in I give a point of the
relaxation R14 ^ X14 of the job (si; (c_k, s_k), k in I) at tilts (m_k)_{k in I}: decoupled rows by C14X s3,
coupled rows (ch, coupled tc, pk lc/hc) by DERIVATION.md of c14r2-kernelA-coupled (candidate).

Step 1 (singles). If the single job (si, c_k, s_k) is complete, its certified leaves cover [1/128, MMAX] and
each certifies infeasibility on its closed tilt box: contradiction. Otherwise m_k is not in a certified leaf,
so it lies in an open leaf, i.e. in the F-domain F(c_k, s_k).

Step 2 (pairs, triples). A job with |I| >= 2 has initial boxes equal to the product of the F-domains of its
slots (each kernel recomputes this from ITS OWN single results); a complete job's certified leaves tile every
initial box (kernel A: pairwise interior-disjoint leaves inside exactly one initial box with exactly the box
volume; kernel B: its bisection check covers()). By step 1 the tilt vector lies in an initial box, hence in a
certified leaf: contradiction.

Step 3 (order-free keys). The rows of a job are per T square or per unordered pair of T squares (tt:i:j with
options o in {i,j}; tc, pk, lc/hc per square; ch between cores). Hence if T squares with (cell, sign) pairs
{(c_k, s_k)} occupy a job's slots in ANY order that matches cells and signs, the configuration is a point of
that job's relaxation, and the tilt vector lies in the permuted product of F-domains, i.e. in the job's domain.
So a job is keyed by the multiset {(c_k, s_k)}; e.g. a same-cell job (c, c; +, -) also covers (c, c; -, +).
This is the convention of kernel A's own closure program (it stores both orders of every pair); the producer's
closure_of looks jobs up in cell-enumeration order and therefore does not use pm for mp (see Disagreements).

Step 4 (closure). For the actual sign vector s of P, no nonempty sub-multiset I can have a complete job
(si; (c_k, s_k), k in I), by steps 1-3. The refined rule excludes a multiset {c1,c2,c3} when EVERY sign vector
s has such an I with a complete job; the std rule (C14X s4, both kernels' own programs) requires a single
sub-multiset S closed for all its sign vectors, which implies the refined condition. Every packing of the class
yields one of the combinations_with_replacement(cells(si), 3) multisets; if all of them are excluded, no packing
of C14 realises si or any of its symmetric images. (The two rules give identical results on this data.)

Boundary conventions are those of C14X (closed squares, open chords, generic phases in C14-TOK); nothing here
uses them beyond the certified rows. Floats are not used anywhere in this merge.

## Reproduction (from teams/team-a/runs/20260923-03/c14r2-merge/, python = /opt/homebrew/bin/python3, stdlib, never -O)

| step | command | result |
|---|---|---|
| integrity | `python3 r2_integrity.py` | INTEGRITY PASS: base 6496/6496 = manifest; 0 base files changed through a hard link; 0 cross-shard inodes |
| merge | `python3 merge_build.py` (empty certs/ only) | 6490 base + 1642 shard hard links, 0 conflicts, 6 base records replaced (merge_log.json) |
| kernel A seed | `python3 seed_kA.py` | 6922 unchanged base results reused (hash/inode-pinned); 1169 jobs left to check |
| kernel A | `python3 kA_run.py pairs 2`, `python3 kA_run.py mpairs 2` | 97 + 1072 jobs, failures 0 (97 s + 560 s) |
| coupled/triples | `python3 seed_kc.py`, then `python3 kc/kc_replay.py certs merged 2 --dm 4,111,138,155` | 269 checked here, 1341 reused on equal bytes; PASS 1602, INCOMPLETE 272, FAIL 0, UNSUPPORTED 0 (~38 min, resumable per job) |
| kernel B | `python3 kB_views.py`, then `zsh pipeline.sh` (runs `C14X_VERIFY_PROCS=2 python3 kernelB/c14x_verify.py kB_views/<v>` per view) | 9 views, each VERIFY PASS with 0 failures, each <= 19 min (13:22-15:09) |
| closure | `python3 r2_closure.py`; `python3 make_open_set.py`; `python3 open_signs.py` | table above; r2_closure.json sha256 07e9f17e...; OPEN_SET_R2.json |
| leaves | `python3 compare_leaves.py` | LEAVES AGREE (1497 jobs, 0 differences) |
| drivers | `python3 xcheck_A.py` | XCHECK A PASS (1359 jobs) |
| spot checks | `zsh spot_run.sh`; `python3 spotc.py build`; `python3 kc/kc_replay.py spot/viewc spotc 2 --dm 155`; `python3 spotc.py compare` | SPOT CHECK PASS (fresh kernel A on 926 and kernel B on 932 sampled unchanged base jobs, identical to the reused cbdaffe results); SPOTC PASS (18 reused coupled/triple verdicts re-checked, identical) |
| controls | `python3 e1_control.py`; `python3 witness_control.py`; `python3 witness_control_mutant.py` | E1 CONTROL PASS; WITNESS CONTROL PASS (23 witnesses); 2/2 mutants detected |
| manifest | `python3 manifest_r2.py` | MERGED_R2_CERT_MANIFEST.json: 8140 files, 1,258,646,249 bytes |

- Code:
  - kernelA/ holds xa_lib, xa_math and xa_replay, byte-identical to xaudit-c14-struct-decide.
  - kc/ holds kc_replay, kc_coupled, xa_lib and xa_math, byte-identical to c14r2-kernelA-coupled
    (CODE_SHA256.txt there).
  - kernelB/ holds c14x_verify.py and w14_patterns.json from `git show 08b11ad` (930223c9..., 657cd980...).
  - Hashes are in CODE_SHA256.txt; the hashes of the verdict files are in HASHES.txt.
- Package note for the compressed release:
  - The round-2 delta is 1650 files and 745,091,087 bytes; the base is already in team-a-c14-merge-certs-20260923.
  - 7995 files (1,037,818,907 bytes) are load-bearing: complete jobs, singles and summaries. The manifest marks
    them `load_bearing`.
  - kB_views/ and spot/ are hard-link views that can be rebuilt; they are not needed in the package.
  - Keep certs/, kB_views/ and spot/ out of Git: they are local hard-link trees, like the cbdaffe certs/.

## Adversarial checks and disclosures

- **Reuse of earlier verdicts** (a disclosed shortcut; the 2-process limit made a full re-run of ~90M leaves per
  kernel impractical).
  - Kernel A and kernel B verdicts for UNCHANGED base jobs come from the cbdaffe runs of the same byte-identical
    kernels. The bytes are re-checked against the cbdaffe manifest at the start and at the end.
  - The coupled verdicts of c14r2-kernelA-coupled are reused only where kc_replay's own rule finds the
    certificate sha256 and the summary-entry sha256 equal.
  - Fresh random re-checks found no difference:
    - kernel A on 926 base jobs (836 singles, 90 pairs/mpairs);
    - kernel B on 932 base jobs (the same plus 6 cpairs);
    - kc on 18 reused coupled or triple jobs.
- **Fresh checks of new or changed jobs** (1642 jobs, 1497 of them complete).
  - Kernel B checked all 1642 fresh.
  - Kernel A checked fresh all 1169 new or changed pairs and mpairs (xa_replay) and 269 coupled or triple jobs
    (kc), including every job changed since c14r2-kernelA-coupled's 00:05 snapshot.
  - The other new coupled or triple verdicts are c14r2-kernelA-coupled's, on identical bytes: mov-c's mcpairs,
    mov-coupled's mcpairs and si-155 mtriples, and mov-a's earlier mctriples.
- **Views.** Kernel B ran on 9 hard-link views instead of one 100-minute run. A job's check depends only on its
  file, its summary record and its singles' F-domains, all identical in the view. The union report covers every
  job, and every view reran its structures' singles.
- **Wrappers and helpers.**
  - kA_run.py rebinds only the PROD and OUT globals of the unchanged xa_replay.py, as in cbdaffe.
  - My own code: r2_closure.py, witness_control.py, compare_leaves.py, xcheck_A.py, spot_check.py, spotc.py,
    open_signs.py, merge_build.py, the seed scripts and manifest_r2.py. It re-implements no kernel arithmetic.
  - r2_closure.py imports the structure builders of BOTH kernels and checks that the 21 orbit representatives,
    the 190 pattern keys and every cell list are identical.
- **Hard-link fragility.** certs/ shares inodes with the shard files. A resumed shard that appends to an
  INCOMPLETE job's file (the const12, mov-a and mov-d resume commands do this) changes the linked file here too.
  Incomplete jobs are never used, and the summaries here are separate files. Check the load-bearing hashes in
  MERGED_R2_CERT_MANIFEST.json before packaging.
- **Processes.** At most 2 kernel worker processes ran at a time. Short single-process analysis scripts (seconds)
  ran alongside them.
- **Negative controls.**
  - E1 at U and Team B's rational E1 at V each have 7 tilts > 1/64 (exact), so neither lies in C14, and no
    exclusion here contains E1.
  - The 23 exact relaxation witnesses (const-0 si 20, the const12 coupled si-12 witness, mov-coupled's si 111, 120
    and 155 witnesses) are consistent with the certificates: no complete job contains a restriction of any of them.
  - The PAIR-WITNESS, N1, s' and NCORE_r1 witnesses belong to other relaxations (fifteen-core and chord budgets)
    and were not re-checked.
- **Limits of the audit.** Both kernels are arithmetic kernels. The analytic content is:
  - the relaxation's validity (C14-TOK, C14X, the coupled rows), audited elsewhere but not master-accepted;
  - the closure argument, proved above.
  A second kernel alone is not an independent analytic audit.
- **Not merged.** The c14-orbit20-2 SI20 closure uses the strengthened relaxation with W+, S1 and S2, a different
  certificate format and its own verifier. It is a separate candidate with its own non-author audit. If it is
  accepted, the constant count would be 20/21 with only si 12 open. That is not claimed here.

## Coverage gained and exact remaining gap

Gained, CONDITIONAL on C14-TOK and C14X, and verified by both kernels:
- 185/190 moving orbits with decoupled certificates;
- 188/190 with the coupled rows (also conditional on the coupled-row derivation);
- constant 19/21 (110/120 hole pairs);
- si 12 reduced to 34/28 multisets and si 4 to 2 multisets.

Remaining:
- si 12: 28 multisets, 137 sign classes. The const12 obstacles are loose tilt-box enclosures and an exact
  coupled 0102-0102 mm witness.
- si 20: 72 in this relaxation; see SI20 above.
- si 4: 2 multisets, 7 sign classes. {a,h,h} needs only the mpm job.
- si 138: 11 multisets, 67 sign classes, all containing the hole cell E. The cost is compute, not LP
  feasibility.
- Master acceptance of C14-TOK, C14X and the coupled rows.

C14 covers only packings with exactly three tilts > 1/64. G is unresolved, the interval 147/32 <= s_17 <= U is
unchanged, and E1 is untouched.
