<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit:c13-residual

## Summary

# xaudit-c13-residual: non-author adversary of worker c13-residual (Team A, run 20260923-01)
(The harness refused REPORT.md, so REPORT.txt carries the report. No TeX engine and no Lean.)

**Scope.** Claims TEAM-A-R03-C13R-RS, -AREA, -T12 and -WIT; ten statements plus the witnesses W-RS and W-H. The producer's files are untracked (worktree HEAD 350180e); SHA-256 prefixes are in REPORT.txt.

**Result.**
- All 10 statements are SOUND, and both witnesses are SOUND.
- NO-ORTH, AH-CONST, T12 and T12-C are correctly labelled CONDITIONAL:
  - on TEAM-A-R03-C13-AREA-RC;
  - on TEAM-A-R03-C14P-BGA/-PAT, i.e. the lemmas BGA, BGA-CURVE, HOME and LINE. These are adversary SOUND but not master-accepted.
- There is no GAP and nothing is REFUTED. Nothing here proves G or changes 73/16.

**Disclosure.** I imported no producer code and ran no producer script. All checkers are my own (xk.py, xa_*.py). The following were read only as data:
- the certified step functions in ../c14-hole-placement/*.json (their tan enclosures re-checked exactly);
- the producer's witness and table JSON files.

**Re-derived by hand:**
- Lemma RS, and TOK-eg (e), (g) with N(c) = 4 - m_l on the open band.
- The sorted monotonicity C13-TOK (a) used by MRS, in three lines.
- BARRIER (at most k cores to the left, at most 2-k to the right).
- NO-ORTH. I checked in both certificate kernels that HOME's hypothesis includes the empty set.
- Necessity of AH-CONST (a Hall inequality from the areas f(i,B)).
- T12 logic and D4 symmetry.
- B12 from the certified mu table: 3.017 > 3 and 3.008 > 3.

**Independent exact computations (own design):**
- **RS-CERT** (joint tilt x height branch-and-bound, NL = 64, packed-integer test, container clipping):
  - B12: PASS for all 8 classes, with exact tiling (111 s).
  - The 8 reversed profiles, certified directly: PASS.
  - D2 and D3: PASS.
  - Negative control: 0120 FAILS, as it must.
- **AH-CONST:**
  - Orbit counts 77 = 40 H + 23 d + 6 c + 6 a + 2 b.
  - The orthant exclusions hold on all 560 hole sets.
  - All 402 ah_tables rows re-certified; quoted rows and examples reproduced.
- **C2D-B12** (tries plus joint search, exact integer separating-axis test, tilt refinement):
  - B12: PASS. 20.4M checks; 28,838 complete tuples, all refuted by 125,974 refinement nodes.
  - D1, D2 and D3: PASS with 0 complete tuples.
  - Controls: the certifier FAILS on a nonempty level-A relaxation around W-H; the separating-axis test agrees with exact clipping area; inner bodies lie inside the actual squares.
- **W-RS:** the slacks equal the producer's rationals, and 2 atan(1/10) lies in (11.18, 12).
- **W-H:** exact geometry verified; the violations match (labels -0.01988, RS rows -0.03265).
- **E1 control:** Team B's exact E1 at V satisfies RS on every line, with exact minimum slack 0.032580.

**Notes (not load-bearing):**
- **N1.** The producer's "E1 RS min slack 0.0748" is a minimum over sampled lines only; the exact minimum over all lines is 0.0326 at V.
- **N2.** The statement text of claim_c13r_area.json labels NO-ORTH and AH-CONST as "PROVED". Its dependency list and C13_RESIDUAL.md say they are CONDITIONAL on C14P-BGA/-PAT, and the text should say so too.

**Replay** (in the audit directory):
- `python3 xk.py`, `xa_selftest.py`, `xa_witness.py`
- `python3 xa_rs_batch.py OUT 559/50:12,87/10:12,31/5:12,89/100:12 0003,0012,0021,0030,0102,0201,1002,1011 6`
- `python3 xa_hall.py`
- `python3 xa_c2d.py '[[1,1],[1,2],[2,2]]' 559/50:12,87/10:12,31/5:12,89/100:12 4 12`
- `python3 xa_c2d_control.py`, `xa_c2d_negctl.py`

**Remaining gap (as the producer states):**
- XY patterns;
- X/Y patterns with a hard profile;
- t1 > 12, apart from the AH tables and the diagonal boxes;
- the HOME class with t1 > 28, which is eps-tight.

The full text, including the derivations, the per-profile node counts and the checker hashes, is in REPORT.txt.

### C13R-RS — SOUND

Re-derived: the open chords of the 17 squares are disjoint in (0,L), and each near-axis core crossing the line contributes >= 1 (Lemma 0.1 with H = 1, s < ell(1/64 rad)). Exact continuum control: Team B's E1 at V satisfies RS on every horizontal and vertical line, min slack 0.032580 (the producer's 0.0748 is a sampled minimum; note N1).

### C13R-RS-CONST — SOUND

TOK-eg re-derived. (e): p lies in [ks, ks+d] iff the core contains every probe a+ks. (g): sum_i k_i = 24 - sum K, and nonincreasing summands with a constant sum are each constant. A row-constant core contains C_l and misses C_{l-1} and C_{l+1}. Row l holds exactly 4 - m_l tokens, so N(c) = 4 - m_l on the whole open band and the cap is gamma + m_l.

### C13R-RS-CERT — SOUND

Own independent certificate: joint branch-and-bound over (tilt cell, height cell), 63 interior lines per band, integer lower bounds rounded down, packed 37-bit fields, container clipping per tilt sub-cell. B12: PASS for all 8 classes, with exact tiling (111 s). The 8 reversed profiles, certified directly: PASS. Uniform D2 and D3: PASS. Negative control: the hard profile 0120 FAILS. The producer's rs_T12.json tiling was also re-checked with own code.

### C13R-NO-ORTH — SOUND

Conditional on BGA and HOME, as labelled. S(T) is a king clique; without an orthogonal pair it is empty, one box or a diagonal pair. HOME's hypothesis includes the empty set (checked in both kernels, in_diag_pair and in_one_or_diag), so each such T with tilt <= 28 has a box of area >= 0.0603. Four such squares need 0.2412 > 3h^2 = 0.18103. Note N2: the statement text of claim_c13r_area.json says PROVED and should say CONDITIONAL.

### C13R-BARRIER — SOUND

Re-derived. The segment PP' lies in int T and in the strip R x C_l, so it avoids every row-l-constant core. Those cores have disjoint x-intervals of length s: at most k fit left of P_x < (k+1)s, and at most 2-k fit in [P'_x, V], whose length is < (3-k)s.

### C13R-AH-CONST — SOUND

Conditional on BGA-CURVE, HOME and LINE. Hall's inequality is necessary (areas f(i,B)), which suffices for exclusion. Own replay: 77 orbits of the 560 sets, types H 40, d 23, c 6, a 6, b 2. On all 560 sets, {all <= 12} and {all <= 12.5} are excluded exactly for c, d and H, and {all <= 28} exactly for H. All 402 table rows re-certified on every member of the type. Types a and b: the uniform orthants from 11.18 to 13 are feasible. All bin tan enclosures re-verified.

### C13R-T12 — SOUND

Conditional on C13-AREA-RC and the C14P lemmas. B12 re-checked from the certified mu table (Mbar(12) + 3 Mbar(8.7) = 3.017 > 3; 2 Mbar(12) + 2 Mbar(6.2) = 3.008 > 3), and 0.89 deg < 1/64 rad. The 20 profiles form 10 reversal classes, 2 of them hard. The type classification is exhaustive. Straight trominoes and non-central L-trominoes have a non-hard profile. The central L-tromino is one D4 orbit.

### C13R-C2D-B12 — SOUND

Necessity of R2D re-derived. Own independent certificate: tries of RS-feasible tuples, joint search with exact integer separating-axis tests, own inner-body variant, refinement of positions and tilts. B12: PASS (20.4M checks; 28,838 complete tuples all refuted by 125,974 refinement nodes). [11.18,12]^4, [12,12.25]^4 and [12.25,12.5]^4: PASS with 0 complete tuples. Controls: the separating-axis test agrees with polygon and clipping tests; inner bodies lie inside the squares; the certifier FAILS on a nonempty level-A relaxation.

### C13R-T12-C — SOUND

Conditional, as labelled. It follows from T12 (3) and C2D-B12, using D4 symmetry (R2D contains both signs; row and column caps swap). Corollary DIAG follows from the own RS certificates on D2 and D3, the own Hall replay on {t <= 12.5}, and the own C2D runs on D1, D2 and D3.

### C13R-PW-MRS — SOUND

PW re-derived: the left limit Lambda(b-) and continuity of chords give sum_T ch(b+ls) <= gamma + mult_l, and the multiplicities sum to 3. MRS depends on C13-TOK (a), discharged here: the number of holes in rows >= j is 4(4-j) - #{i : l_i(b) >= j}, which is nondecreasing in b. No exclusion is claimed.

### W-RS — SOUND

Own exact polygon-chord check on closed bands (every vertex height and both band ends). The min slacks equal the producer's rationals: 0111 0.102081, 1110 0.103828, 0120 0.101361, 0210 0.101566. The container holds, and 11.18 < 2 atan(1/10) < 12 exactly.

### W-H — SOUND

Own exact checks: pairwise disjoint interiors, inside [0,V]^2, and all 13 occupied boxes avoided. The stated violations are reproduced: labels -0.01988, RS rows -0.03265. It is a level-A relaxation witness, not a packing.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/audit_verdicts.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xk.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_rs.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_rs_batch.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_hall.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_control.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_negctl.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_witness.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_selftest.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_rs_B12.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_rs_B12.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_rs_B12_rev.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_rs_B12_rev.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_rs_D2.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_rs_D2.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_rs_D3.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_rs_D3.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_hall.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_B12.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_B12.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_D1.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_D1.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_D2.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_D2.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_D3.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_D3.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_control.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_c2d_negctl.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_witness.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xa_selftest.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-c13-residual/xk.log
