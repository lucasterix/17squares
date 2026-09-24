<!-- Materialized by the Team A spawner from the worker's structured final output (wf_5a908fe4-94c). -->

# Result — xaudit-b-h16w

## Summary

Non-author Team A cross-audit of Team B H16W(21/20) at b80738a (queue A-20260924-011). The theorem and Corollary M3 are SOUND. My own exact checker passes on the full grafted certificate: all 113,923 leaves, with exact coverage of the whole domain, and a second independent Bernstein-quartic check of every D-target Lemma-E pair also passes. There are no load-bearing objections. One gap has an exact repair: the displayed "tau_3 > 2.9416 deg" rounds in the unsafe direction, because t(21/20) = 2.941575 deg; the safe statement is tau_3 > 2.9415 deg. The controls are consistent. One of the master's pack16 packings (mp_rplus_m64_rot180) is a genuine case where H16-1 and H16W apply, and I proved exactly that it has no free unit disk. No release commit exists; the audited bytes are b80738a.

FULL REPORT TEXT: see teams/team-a/runs/20260924-04/xaudit-b-h16w/REPORT.txt (sha256 prefix 53ed3070e8e867ca, 3,737 words; written successfully as .txt because the harness refused .md). Summary of the report's content: (1) The statement, the grid lemmas O/comp/P/G/W/FL, Prop. RS, the new Lemmas CL and FLL, Lemma EN, Prop. RS+ (O, K, E), Theorem PR (L -> V and D4 normalisation, the M3 and H16-1 reductions), the disk implication and all boundary cases were re-derived: SOUND. (2) own_h16w_verify.py uses an exact int-Z test (quadratics in h at the c-box corners) and a parallelogram enclosure in (s^2, sc) for the Lemma-E point. Result: PASS; witness counts equal the producer's claim; leaf volumes sum exactly to the root volume. The graft provenance is consistent: 113,301 + 622 leaves, 13 residual cells of share 985059/2^46. The self-test passes and all 19 mutations are rejected. (3) t1 = 2 arctan((20 - sqrt359)/41), in (2.94157493, 2.94157494) deg and (0.0513401678, 0.0513401679) rad. The value r3 is verified exactly, and M3 contains the F15 conclusion. (4) E1 and E1V each have 7 widths > 21/20. FCUB best_forced (L = V + 0.0315) has only 2, which shows that L <= V is essential. Eight pack16 packings are vacuous cases. The one applicable pack16 packing is confirmed exactly and also exercises CL/FLL/EN. The lemmas were further tested on 30 random exact 15+Z configurations. The method-limit witness A was re-verified. (5) There is no h16w commit on origin/codex/team-b, and WIP 846535b is identical under h16w/.

## Overall

SOUND (cross-audit, not master acceptance): H16W(21/20), Corollary M3 (tau_3 > t(21/20) at L <= V) and Corollary H16-1, on the bytes at b80738a. They depend only on the H16.tex foundations that master accepted with H16-R3, and I re-derived those as well. One presentation gap has an exact repair: the displayed bound 'tau_3 > 2.9416 deg' must read 'tau_3 > 2.9415 deg'. Release bytes remain to be confirmed when B releases.

### 1. Exact quantified statement, grid lemmas (O, comp, P, G, W, FL, RS), new rules (CL, FLL, EN, RS+ O/K/E), packing-to-rule theorem PR(a,b,c), disk implication, boundary cases (contact, walls, width exactly 21/20, Z orientation incl. +-45 deg, cell faces) — SOUND

Every step re-derived from PROBLEM.tex conventions and H16.tex (370fcae) definitions. The proof of Lemma CL holds: partner offsets at the endpoints of the closed box, the fifteen narrow points are exactly g minus {P}, and the connectedness argument goes through. For Lemma FLL: a forced line is non-full, so compatible lines are full by W(iv), and full lines contain A_m. For Lemma EN: |h_N| <= h1 holds with exact margin 48358511/20013186166580. The disk cannot replace Z (witness A re-verified exactly), and the certificate does use Z's full body. Lemma NC was re-derived and is SOUND; Lemmas K, NC and DC are not used by the certificate.

Repair / gap: none load-bearing; wording note N2 (RS+(E) 'for every h_N')

### 2. Whole-domain grafted certificate cert_w1050.json.gz (sha256 f8f5c465...a64df5): own full exact replay, coverage, graft seams — SOUND

own_h16w_verify.py (no producer code imported or copied): PASS on all 113,923 leaves. Witness counts: E 58907, V2 30202, G 14517, O 6975, S 1872, OQ 940, K 477, V1 33. It rebuilt 348,212 C-rectangles and 71,360 F-rectangles, and the exact leaf-volume sum equals the root volume. The --quartic rerun also passes: 60,864 D-target Lemma-E pairs certified by an independent Bernstein kernel. The graft is consistent: the final file equals the partial tree with its 13 f-cells replaced by their subtrees. There are no seams, since the file is one bisection tree verified from the root. Selftest: 19 mutations rejected.

Repair / gap: none

### 3. Corollary M3 width > 21/20 for >= 3 squares -> third-largest tilt bound — REPAIRABLE

Theorem level SOUND: tau_3 > t1 = 2 arctan((20 - sqrt359)/41) = arcsin(21/(20 sqrt2)) - pi/4, rigorously in (2.94157493, 2.94157494) deg and (0.0513401678, 0.0513401679) rad. Safe forms: tau_3 > 2.9415 deg; > 0.05134 rad; C14 half-angles m_i > r3 = 110276394/2^32 (exact). M3 contains F15 (cos(1/64) + sin(1/64) <= 1.0155023). H16W_results.tex states 'tau_3 > 2.9416 deg' in its combined-conditions line. This is UNSAFE, because 2.9416 > t1.

Repair / gap: Replace 'tau_3 > 2.9416 deg' by 'tau_3 > 2.9415 deg' (or 'tau_3 > t(21/20)'). Also note N1: the limits text says 'tau_3 > 2.94 deg untouched', which understates coverage.

### 4. Controls: E1, Team B E1V, FCUB, nine master pack16 packings, own random 15+Z, method-limit witness — SOUND

E1 (U) and E1V (exact at V, admissible by own SAT) each have 7 widths > 21/20. FCUB best_forced (exact, L = V + 0.0315) has only 2, so M3 fails just above V (L <= V is essential). P_h at 4 + 1/sqrt2 gives an actual H16W configuration above V. All nine pack16 packings are exactly admissible at V. mp_rplus_m64_rot180 has exactly one width > 21/20, so H16-1/H16W apply, and an exact box certificate proves it has no free unit disk. For the other eight, H16W and H16-1 are vacuous. Lemmas P, W, CL, FLL and EN hold exactly on 31 configurations (the actual pack16 one plus 30 random); a mutation of the loose sets is detected in 9 of 10.

Repair / gap: none

### 5. Final release bytes — UNVERIFIED

git log origin/codex/team-b (47b91f8) shows no h16w commit. The newest WIP snapshot 846535b has no diff under h16w/ against b80738a. The audited bytes are b80738a (hashes in the REPORT). claim.json and checkpoint.json are byte-identical to the master's copies at 180c04d.

Repair / gap: When B pushes a formal release, diff it against b80738a. The verdicts transfer only to identical theorem and certificate bytes.

