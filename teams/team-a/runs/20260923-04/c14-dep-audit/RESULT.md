<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — c14-dep-audit

## Summary

I finished the C14 dependency audit; it adds no new exclusion. The tables, dependency graph and exact residual are in `teams/team-a/runs/20260923-04/c14-dep-audit/C14_DEPENDENCIES.txt`.

**Decoupled path** (19/21 constant, 110/120 hole pairs; 175/190 moving; cbdaffe):
- Every load-bearing statement has a completed non-author audit with verdict SOUND: foundations F1-F6, C14-TOK counts/(a)/(b)/(c)/(e)/(g), and C14X W14, X14, typing, G14, sub-labels, direction rows, Farkas semantics, closure and Lemma M. The only open objections are textual, each with a repair.
- The master also proved W1/W2 in the F15 acceptance.
- The non-author kernel A replayed 49,950,365 leaves; its closure equals the producer kernel's.
- Remaining gates: master acceptance of C14-TOK and C14X, and the record defects below.
- No Team B audit of C14-TOK or C14X exists.

**No completed non-author audit** (none of these is in the 19/21 + 175/190 statement):
- X12: coupled rows (ch, coupled TC, lc/hc) on moving patterns. For constant holes only xaudit-c14-orbit20 derived them, and it did not check the merge cpairs.
- X13: triple-level certificates. Kernel A has no triple level, and c14r2-kernelA-coupled is interrupted.
- Round-2 decoupled closures, checked by the producer kernel only: 166, 168, 182, 30, 8, 112, 123, 186, 136.
- Round-2 closures that need coupled rows: 185, 111, 120 and possibly 155.

**Record defects:**
- `claim_c14_tok.json` omits the (g) that C14X uses (constant K and Lambda imply every token is fixed). Its own "(g)" is a different statement, enum (ii).
- The only written hand proof of TOK (c) is in the xaudit report, not in `FOURTEEN.tex`.
- Dependency lists cite TOK (d), which is not needed.
- The two round-2 snapshots of si 155 disagree: 19 open multisets versus 0 without coupled rows.

**Own checks:**
- I re-derived the hand proof of (c) step by step.
- `tok_c_enum.py` gives 1520 patterns (drop at most 1) and 3932 (any drop), with 0 violations.
- `e1_class_check.py` confirms E1 has 7 tilts above 1/64, so it lies outside C14.

**Residual** (only within C14, not fractions of the unrestricted problem):
- At the merge: constant si 12 (165 open multisets) and si 20 (88); 15 moving orbits with 1223 open multisets.
- Best case after round 2, if the pending audits pass: constant {12, 20} and moving {4, 138} open.

## Report

c14-dep-audit -- REPORT (Team A run 20260923-04; task A-20260923-007, brief items 1-3)
(REPORT.txt: the harness refused REPORT.md.)

- Claim ID / family: none new. This is a dependency audit of TEAM-A-R02-C14-TOK and C14X
  (TEAM-A-R03-C14X-W14/-CONST/-MOVE, TEAM-A-R02-C14X-MERGED), family A-14.
- Producer and base: worker c14-dep-audit. Worktree codex/team-a, HEAD 26a6f15. Master inputs
  be99299 and 4c58761. Audited evidence is frozen at f5057509 (FOURTEEN.tex, xaudit-fourteen-core,
  chain-audit), 7bac6d41 (resolvers), 08b11ade (C14X.md, xaudit-c14-struct-decide), cbdaffeb
  (c14-merge) and e07cb9d (run-03 partial state). git diff from each commit to HEAD is empty.
- Status: complete. The deliverable is C14_DEPENDENCIES.txt (tables, graph, residual).
- Domain: class C14 = admissible packings in [0,L]^2, L <= V = 11689/2500, with EXACTLY three
  unsigned tilts > 1/64. Interiors disjoint, boundary contact allowed, open chords, generic
  phases. Nothing here concerns the unrestricted problem. E1 is outside C14 (7 tilts > 1/64).
- Dependencies: master-ACCEPTED F15 (used only for the W1/W2 discharge and the window-limit
  mechanism) and inherited TKPG (chord/core/gap foundations). Candidates C14-TOK and C14X are the
  objects of the audit. The orbit-20 lemmas S1, S2 and W+ are reported only as residual context.

## Findings (key output)

1. DECOUPLED path. This path gives the common closure: 19/21 constant orbits (110/120 hole
   pairs) and 175/190 moving orbits, kernel A = kernel B, cbdaffe.
   - Every load-bearing statement has a completed NON-AUTHOR audit with verdict SOUND: F1-F6,
     C14-TOK T0-T3, T6, T7 and C14X X1-X11. All open objections are textual and each has a
     repair. W1/W2 are also proved by the master in the F15 acceptance.
   - The certificates were replayed by the non-author kernel A: 49,950,365 exact leaves.
   - Remaining gates: master review and acceptance of C14-TOK and C14X, and the record
     defects in item 3.
   - No cross-team (Team B) audit of C14-TOK or C14X exists. Git search of
     origin/codex/team-b, origin/codex/team-b-wip and be99299:teams/team-b finds nothing.
2. Statements with NO completed non-author audit (all off the 19/21 + 175/190 statement):
   - X12: coupled rows (ch, coupled TC, lc/hc) on MOVING patterns. Constant holes have only
     the orbit-20 auditor's derivation, which was not applied to the merge cpairs.
   - X13: triple-level certificates (mtriples, ctriples, mctriples). Kernel A has no triple
     level, and the only non-author kernel with coupled rows and triples, c14r2-kernelA-coupled,
     is interrupted.
   - C4: round-2 decoupled closures, producer kernel only (166, 168, 182, 30, 8, 112, 123, 186,
     136).
   - C5: round-2 closures that need coupled rows (185, 111, 120, and 155 in one snapshot).
   - VBC14 (resolver f2): off-path bookkeeping; no non-author audit located.
3. Record defects for master (fix when registering):
   - (a) claim_c14_tok.json lacks the statement that C14X actually uses: FOURTEEN Thm T14-TOK (g),
     "K or Lambda constant => the corresponding indices constant; both => every token fixed".
     The JSON's "(g)" is a different statement (enum (ii), called (h) by the auditor).
     Register T7 = FOURTEEN (g) and renumber the JSON (g) as (h).
   - (b) The only written hand proof of TOK (c) is in xaudit-fourteen-core/REPORT.txt. The
     JSON's remaining_gap ("(c) rests on enumeration") is out of date. Fold the proof (Sec. A1
     below) into FOURTEEN.tex.
   - (c) Dependency lists cite TOK (d), which is not needed; C14X Sec. 6 also cites it.
   - (d) The snapshots for round-2 si 155 disagree (producer: 19 decoupled-open; kc: 0).
     Resolve this in the round-2 merge.
4. Residual: C14_DEPENDENCIES.txt Sec. 3. Constant si 12 and si 20 are open. So are 15 moving
   orbits (1223 multisets) at the merge. Round-2 best case (pending audits): constant {12, 20}
   and moving {4, 138} open. These are NOT fractions of the unrestricted problem.

## A1. Own re-derivation of TOK (c) (the xaudit hand proof, checked step by step) -- PROVED

Setting: T0-T2 (FOURTEEN counts, (a), (b)).
Suppose token i has non-constant column and row indices. Pick generic a1 < a2 with
k = k_i(a1) > k' = k_i(a2), and b1 < b2 with l = l_i(b1) > l' = l_i(b2).

1. Column k is not full at a1. If it were, (b) (transposed) would make i's row index constant.
   The same argument gives k' in K(a2), l in Lambda(b1) and l' in Lambda(b2).
2. Write K(a1) = {k, x'} and K(a2) = {k', y'}.
   - If x' > k, then kappa_1(a1) = k > k' >= kappa_1(a2), which contradicts (a). So x' <= k.
   - Then kappa_2(a1) = k <= kappa_2(a2) forces y' >= k > k'.
   - Then kappa_1(a1) = x' <= kappa_1(a2) = k'.
   So x' <= k' < k <= y', and in the same way Lambda(b1) = {l, x}, Lambda(b2) = {l', y} with
   x <= l' < l <= y.
3. At (a1,b1) the two holes have columns {k, x'} and rows {l, x}. Cell (k,l) is occupied by i,
   and x' != k, x != l. So the holes are (k,x) and (x',l).
   At (a2,b1) the holes have columns {k', y'} and rows {l, x}. Cell (k',l) is occupied by i, so
   the holes are (k',x) and (y',l).
4. Row x at b1 has a fixed token set, because row membership depends only on b. It has exactly
   one hole, since x != l: at column k at phase a1, and at column k' at phase a2. So its column
   sum rises from 6-k to 6-k' > 6-k. But each summand is nonincreasing in a. Contradiction.

The stronger (h) follows. If K(a1) != K(a2), then kappa_1+kappa_2 rises strictly and sum k_i
falls, so some token moves. By (b) that token is never in a full row, and by (c) its row is a
constant l* in Lambda(b) for every b.
Independent computation: tok_c_enum.py (own code).
- drop <= 1 model: 1520 patterns, 320 with both changes, 0 violations of (c) or (h).
- any-drop model: 3932 and 1152, 0 violations. These equal the xaudit's counts.

## A2. Own derivation sketch of the coupled rows (NOT a full audit; no code checked)

- ch: core centres are the A-square centres, so W2 applies to the variables directly. If the
  union of the y-boxes has length <= d, then |Y_a - Y_b| <= d. If the x-boxes are ordered,
  X_b - X_a >= sigma0. This is valid in every configuration.
- coupled TC: these are the eight separating-axis options of F6, with the core centre as one
  shared variable. This is valid because there is one physical core per A square.
- lc/hc: take lines x just outside E, with the same four guaranteed cores for all x close to E.
  - The open core (q, q+s) is contained in its A chord.
  - The four A chords are disjoint and ordered as their cores are, because the y-boxes are
    disjoint.
  - A T chord in window m (m A chords below it) therefore lies above q_{m-1}+s = Y_{m-1}+s/2 and
    below q_m = Y_m - s/2.
  - These bounds do not depend on x. So the limit along a subsequence with fixed m (strict poke,
    two edges at the extreme vertex) gives the two edge-line rows at E, with the same m as the
    lo/hi rows.
  - No poke is the np option.
I found no objection. This agrees with xaudit-c14-orbit20 Sec. 1.3 (constant holes). The
moving-pattern version additionally needs the slider y-ranges (band closures) to be disjoint and
ordered. That is exactly the kc derivation's hypothesis, and it is not checked here.

## Reproduction (from the worktree root, /opt/homebrew/bin/python3, standard library, no -O)

| command | output (recorded) |
|---|---|
| `python3 teams/team-a/runs/20260923-04/c14-dep-audit/tok_c_enum.py` | `TOK_C_ENUM PASS (patterns=1520, both_change=320, violations_c=0, violations_h=0)` (~6 s) |
| `python3 teams/team-a/runs/20260923-04/c14-dep-audit/tok_c_enum.py anydrop` | `TOK_C_ENUM anydrop PASS (patterns=3932, both_change=1152, violations_c=0, violations_h=0)` (~50 s) |
| `python3 teams/team-a/runs/20260923-04/c14-dep-audit/e1_class_check.py` | `E1_CLASS PASS (large=7, small=10, undecided=0)` |

The existing replays are cited, not rerun (per the brief):
- xaudit-fourteen-core: xa_enum, xa_witness, xa_reductions, xa_controls;
- xaudit-c14-struct-decide: xa_math, xa_replay, xa_closure, xa_controls, xa_mutate, xa_lemmaM;
- c14-merge: kA_run and kA_closure, and kernelB c14x_verify;
- certificates: release asset team-a-c14-merge-certs-20260923.tar.gz, sha256
  eb9b82b95e6988d48db1e71ca01bf47ec531bde08cbd33845654748227cb7804, checked with
  A4/cert-release/verify_cert_release.py. It was not downloaded here (no network).

## Adversarial checks

- The negative control is a new exact E1 class count: 7 tilts > 1/64, certified with a tan
  enclosure. Taking the 60-digit (cos, sin) ratio as the tangent of the recorded orientation,
  E1 is not in C14, so no C14 exclusion can contain it.
- This audit imports no producer code, and no producer checker was run.
- I did not author any audited file.

## Coverage gained and exact remaining gap

No new exclusion. Gained:
- a statement-by-statement audit map;
- a third check of TOK (c), with a proof re-derivation and an independent enumeration;
- identification of the unaudited nodes: X12 (moving coupled rows), X13 (triples), C4, C5;
- three record defects.
The remaining gap before master can accept the C14 residual as stated:
1. master review of C14-TOK (with T7 registered) and of C14X;
2. a completed non-author audit of X12 and X13, and a non-author round-2 merge;
3. the open orbits const {12, 20} and moving {4, 138} (plus any coupled-only closures that fail
   the audit);
4. above all, C14 covers only the case of exactly three large tilts. The domain with four or
   more tilts, including E1, is untouched.

