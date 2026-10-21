# closure-v2-check: non-author check of FIFTEEN_CORE_CLOSURE_v2 (Team A run 20260923-03)

## Claim or experiment

- Object: documentary revision `teams/team-a/runs/20260923-03/closure-v2/FIFTEEN_CORE_CLOSURE_v2.tex`
  (sha256 `c6eac1a3ce861d96...`), `claim_v2.json`, `CHANGES.md`. Checked against the pinned original
  `teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex` at `7bac6d4` (sha256 `c3809c47c0e61327...`).
  The working-tree v1 is byte-identical to `git show 7bac6d4:` (verified); v1 `claim.json` is also unchanged (`9288aa38...`).
- Claim ID: TEAM-A-R02-FIFTEEN (candidate). I did not author v1, v2 or any route.
- Status of this check: complete. No new mathematical claim.
- Domain of the underlying claim (unchanged in v2): for every L <= V = 11689/2500, no admissible packing of 17 closed unit
  squares in [0,L]^2 (disjoint interiors, contact allowed, unrestricted rotation) has >= 15 unsigned tilts <= 1/64 rad.
  Open chords, empty on supporting lines; closed windows H_m; generic phases avoid core endpoints. Nothing for L > V;
  not a lower bound for s_17 (recorded bound 73/16).
- Dependencies of the claim (unchanged): TKPG and TA1 steps (shared, inherited-audited), SC1, packing => R, T1,
  STRUCT (candidate; Route I-X only), AH1/CF1 (Route III). RP3/RP4, MP6/MP7, CM9 (Team-A-audited SOUND, not
  master-accepted) are not used. WP147, RC1, the admission prototype: not used, not relied on here.
- Tools: no TeX engine. LaTeX checked STRUCTURALLY only, by my own checker (not derived from check_v2.py).

## What I did (own derivations and own code)

1. Full diff v1 -> v2 (`diff`, and `diff_map.py` with difflib): 26 hunks (the V0 author/date change is two hunks),
   every hunk mapped to a listed change, 0 unmapped. All 24 theorem-like environments of v1 (theorem, lemma,
   corollary, proposition, definition, remark) are byte-identical in v2, except lem:gaps whose only difference is the
   D1 braces. The only new environment is Remark rem:F1. The verbatim hash appendix is byte-identical. No fraction of
   v1 disappears; the only "new fractions" are the counts "6/6" and "5/5". Hunk contexts: 3 inside proofs/lists of
   rows (T1-b in proof of prop:R; T1-c, T3 in the rows itemize), all others prose/lists.
2. Own structural LaTeX checker `tex_struct.py`: comments and verbatim stripped; brace balance; first-unbraced-`]`
   rule for optional arguments of `\begin{env}[..]`, `\item[..]`, `\section[..]`, and `\\[` pitfalls; environment
   nesting; `$`/`\[ \]` math balance per paragraph; bare `_ ^ # &` in text outside `\path`/math/alignments; label
   uniqueness; every `\ref` defined. v1: FAIL with exactly one error (line 184, the D1 bracket; positive control).
   v2: STRUCT OK (1505 lines, 38 labels, 29 distinct refs, 62 environments, 46 optional arguments checked).
   `struct_controls.py`: 7 mutations of v2 (D1 reverted, dropped brace, dropped \end{itemize}, undefined ref,
   bare underscore, duplicate label, unclosed $) are all detected; the column counts of all 6 tabulars match.
3. Mathematical content of the new wording, re-derived:
   - (C2)/T1: for a convex body, chord length of int Q along parallel lines is lower semicontinuous (a compact
     subsegment of an open chord stays in the open set int Q under small translation), not continuous: Q=[0,1]^2,
     vertical lines, length 1 on (0,1), empty chord at x=1 (supporting line). Correct.
   - Prop. R sketch/T1-b: the gap atom "chord in one H_m" is equivalent (chord is a connected open subset of (0,V),
     [0,V] minus B = union of the closed separated H_m) to "chord misses the open set B"; the violating set
     {lines : int Q_j meets B on the line} is a projection of an open set, hence open. Sum-atom violations
     {sum > c} are open by lower semicontinuity of a finite sum of lsc functions. An open nonempty set of probe
     positions contains a generic one (finitely many excluded). Correct, and continuity is indeed not used.
   - T1-c: at a strict poke (p <= gamma K < min(sin t, cos t)) nearby lines cut the same two edges, so chord endpoints
     are affine in the line position; limits of chords in closed, pairwise separated windows lie in one H_m. Correct.
   - T3: on lines just outside the end, four chords >= 1 force chord sum <= gamma; the strict-poke chord tends to
     p_j/K_j, a non-poking square has an empty chord there; multiplying by K_1K_2 > 0 gives psum. Correct.
   - T4: with m >= sqrt2 max|t - t_m| + sqrt(h_x^2+h_y^2) the inner square (half side 1/2-m) lies in every box square
     and every box square lies in the outer square (half side 1/2+m). Direction now correct (v1 reversed).
   - T2: `t2_pairs.py` enumerates, from the (unchanged) dependency table, all pairs of non-shared failures that break
     every route: exactly 8, equal to v2's list; R's single failure leaves only III; SC1's only I-X.
4. Provenance claims:
   - `own_canon.py` (own implementation of Team B's stated canonical-digest convention): calibration 36/36 on the
     committed X-mode files vs `verify_X.json`; 38/38 local `certs_R` files equal LARGE_CERT_MANIFEST.json; canonical
     digests equal Team B's `regen_R_hashes.json` (ac19a81) 36/36 (gz bytes 0/36 equal, as expected: timing field).
     COMPUTED; provenance information, not a proof.
   - pin-route2 (061367e): 24 files; certs/ six streams COMPLETE, leaves 80,143+570,641+554,151+1,773,973+22,677+85,042
     = 3,086,627; certs_full five COMPLETE, 2,756,014; certs_patch const11 INCOMPLETE, 230 boxes; verifier unmodified.
     Matches v2. pin-route3 (061367e): 41 files (14/18/9), kernel byte-identical to adversary pins and to 7bac6d4;
     B1 VALID 1,236 / 3,206,184; B0 VALID 7,267 / 16,750,399; 0 repairs, 0 failures; control fails the tree check.
     Matches v2. Replay command strings in v2 item 6 match the scripts' printed lines.
   - Team B AUDIT.md (9bb200c, unchanged at ac19a81; review commit 3952f75 has v1 bytes = 7bac6d4): all numbers quoted
     in v2 (20,716/128/755,924; 60,230/128/920/2,494,612; 756,004; 15/15; 8,400; 36/36 X hashes; pdflatex after D1
     only: 0 errors, 0 undefined refs) and verdicts (JX SOUND + F1; JX-R SOUND; statement SOUND on Route I; document
     SOUND-WITH-REPAIR D1-D4; Routes II, III not audited; SC1 not re-audited) match.
   - `commit_cites.py`: every (worker dir, commit) cited in the audit record has its RESULT first added at the cited
     commit (16/16). Verdicts re-read from RESULT.json: audit-shared-deps 16/16 SOUND; mp-audit-analytic SOUND;
     xaudit-joint-x-decide 5 SOUND; xaudit-joint-lp-decide 6 SOUND + 1 GAP (C2 near-miss); xaudit-core-plus-x 6 SOUND
     (Lemma 7 included); resolver f0 states "Theorem J (F<=D) is unaffected"; fifteen-core-sanity HEURISTIC search,
     FCUB 4+1/sqrt2 PROVED (candidate).
   - CONSTANTS: v2 text = the resolver's replacement text (RESOLUTION.md) plus the retained true caveat on cited
     margins. For information I ran an unmodified copy of the resolver's `rs_constants.py` (info_copies/):
     "RS-CONSTANTS PASS (228 checks)"; it reads v1 TeX (sha c3809c47...), as v2 says.
5. claim_v2.json: fields id, family, status (candidate), label, statement, domain, dependencies, routes,
   certificate_set_digests, input_commit, route_audits are identical to v1; changed: producer_commit 7bac6d4,
   independent_audit (array, 11 entries incl. a "pending" entry for v2's non-author check), dependency_robustness
   (8 pairs), evidence, replay, coverage_gain (D4), remaining_gap (pending items reported); new: version,
   version_note, supersedes (v1 claim sha 9288aa38... = git blob, v1 TeX sha), cross_team_findings_F1 (not adopted).
6. Status scan of all added lines: no label, status or scope upgrade; Route I-X stays CONDITIONAL on STRUCT; F1 is
   recorded, not adopted; "not master-accepted" preserved.
7. Negative control `e1_outside.py` (exact Fractions): E1 has L < V and 7 squares with certified tilt > 1/64, so it
   lies outside the fifteen-core class; nothing in v2 excludes it (no exclusion claimed here).

## Verdicts per finding

| id | verdict | note |
|---|---|---|
| V0, V1 (version identification, compile note) | SOUND | accurate; Team B's compile claim matches AUDIT.md sec. 6 |
| D1 | SOUND | exact brief text; no other unbraced `]` in any optional argument (own checker + positive control) |
| D2 = T1 (a,b,c) | SOUND | false continuity sentence removed at 93-94 and 276; lsc argument correct; continuity kept only at strict pokes |
| T2 | SOUND | 8 pairs re-derived; claim_v2 matches |
| T3 | SOUND | limit from lines just outside the end |
| T4 | SOUND | inclusion direction corrected |
| CONSTANTS (a,b) | SOUND | resolver text; replay item 2 extended; 228 checks reproduced (info) |
| CERT-PROVENANCE (PROV-I/II/III/III-b/R/A) | SOUND | all numbers and pins match; see note (i) |
| D3 (claim_v2.json) | SOUND | producer_commit 7bac6d4, audit array, status candidate; see notes (ii),(iii) |
| D4 | SOUND | TeX and claim_v2 wording; cosmetic note (ii) |
| F1 (F1-a, F1-b) | SOUND | recorded as Team B's finding for master; no label changed |
| Audit record (AUD-a..d, STAT) | SOUND | commits and verdicts verified; see note (iv) |
| No mathematical change | SOUND | 24/24 environments identical (mod D1), constants/fractions/appendix unchanged |
| No status upgrade | SOUND | |
| LaTeX structure | SOUND (structural only) | no TeX engine; v2 not compiled |

Notes (none load-bearing, none blocks the verdicts):
- (i) The adversary's CERT-PROVENANCE repair also asked to correct the manifest note "Adversaries pinned the same
  hashes" (false for Route II) in `teams/team-a/runs/20260923-01/LARGE_CERT_MANIFEST.json`. That file is outside
  v2's brief and write scope; v2 does not repeat the false note and states the true pins. Residual bookkeeping for
  the spawner or master.
- (ii) claim_v2 `coverage_gain` reads "with separate producers and non-author verifiers and separate non-author
  adversaries" (redundant). Optional exact fix: "with separate producers and separate non-author verifiers".
- (iii) The `independent_audit` array lists the audits of the claim, its routes and its certificate provenance; the
  fresh audits of inputs (chain-audit-tkpg-ta1, sc1-audit at f505750; adversary-struct and its resolver at 8a8f82d;
  verify-x5-repair at f505750) appear in `dependencies` and in the TeX audit record, not in the array. Optional:
  add them for completeness.
- (iv) The audit record lists xaudit-joint-lp-decide's five SOUND statements and its GAP but not its sixth SOUND item
  (the s' control witness). Harmless omission.

## Reproduction (run from the worktree root; /opt/homebrew/bin/python3; never -O)

- `python3 teams/team-a/runs/20260923-03/closure-v2-check/tex_struct.py <v1> <v2>` -> v1 1 error (line 184), v2 `STRUCT OK`
- `python3 .../closure-v2-check/struct_controls.py` -> `CONTROLS PASS`
- `python3 .../closure-v2-check/diff_map.py` -> `hunks 26 unmapped 0`, `DIFF MAP PASS` (writes out/diff_map.json)
- `python3 .../closure-v2-check/t2_pairs.py` -> `T2 EIGHT PAIRS MATCH`
- `python3 .../closure-v2-check/commit_cites.py` -> `COMMIT CITES OK`
- `python3 .../closure-v2-check/own_canon.py` -> `OWN CANON PASS` (needs local certs_R; ~1 min; writes out/own_canon.json)
- `python3 .../closure-v2-check/e1_outside.py` -> `E1 OUTSIDE CLASS`
- information only: `cd .../closure-v2-check/info_copies && python3 rs_constants.py` -> `RS-CONSTANTS PASS (228 checks)`
Disclosure: I read but did not import or run closure-v2's check_v2.py, make_v2.py, canonical_compare.py; I ran only an
unmodified copy of the resolver's rs_constants.py for information.

## Adversarial checks

Positive control (v1 D1 bracket found), 7 mutation controls, E1 exact control, calibration of the canonical-digest
convention on committed files. Vulnerable steps examined: whether T1-b's openness argument really avoids continuity
(yes: gap atom = meeting open B; sum atoms via lsc); whether "full SHA-256 pins exist for Route I only" is right
(yes: Route II adversary pins are prefixes; Route III adversary pinned only checkers, no cert files).

## Coverage gained and exact remaining gap

No new coverage. v2 is a faithful documentary repair of v1: VERIFIED at the structural and textual level, with
every listed repair applied and no mathematical change. Remaining: compilation with a real TeX engine (not
available here), the optional bookkeeping notes (i)-(iv), master review of TEAM-A-R02-FIFTEEN, the master's decision
on F1. G remains unresolved; the recorded lower bound stays 73/16; E1 (actual packing at U < V) is untouched.
