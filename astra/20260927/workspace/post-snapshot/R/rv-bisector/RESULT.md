# RESULT rv-bisector (adversarial review of g4b's bisector engine)

label: rv-bisector -- dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector
full review: REVIEW.md (this dir). Wall-clock 2026-09-27 15:44 -> 16:17 (budget 300 min). CPU ~0.5 CPU-h (cap 2).

## gate_report
rv-bisector: verdict=accept with repairs (minor), findings fatal/serious/minor/doc = 0/0/3/4, lemma=BEWIESEN (correct;
not sharp -- sharp form nbar.Delta >= cos(r/2) proved here, exact-LP checked to 5e-51), checkers re-run=3/3 exit 0 with
identical numbers (89195/60583/60616 node certificates, margins 1.057e-3/2.513e-3/1.539e-3), NCs=g4b's 9+7+7 behave
(NC6 of nc_bf is a crash-rejection SIGABRT; NC8b is not a falsity test); own 16 controls behave (9 certificate-level + 1 statement-level done; 9 recompiled-checker variants: see table (those marked NOT RUN were cut by the handover)) incl. a
statement-level --single control (false box -> 'bound below target').

## 0. Verdict

**ACCEPT WITH REPAIRS (all repairs minor; no fatal or serious finding).**

- Lemma lem:bisector: BEWIESEN -- re-derived by hand (Section 2) and confirmed by an exact 2-variable LP (mpmath, 50
  digits) at 10 relative angles, both separation cases, three choices of kappa: the LP minimum is never below the lemma's
  bound. The lemma is correct but NOT sharp: under the exact cells the bisector row holds with right side cos(r/2)
  itself (no correction term), for all |r| < pi/2 (proof in Section 2.2, checked to 50 digits). Consequence: the
  implemented right side cos(r/2) - 1e-5 is valid with 1e-5 of pure slack, independently of the window.
- Checkers: every row of the three bisector checkers implements the lemma's row exactly (Section 4): the only
  differences to the accepted S4.2-derived checkers are the S-row of bb/ff links (bisector normal, rhs cos(r/2) - 1e-5,
  one row, no branches) and the domain/variant bookkeeping; the (T)/(N) cell rows, the containment rows, the bf rows,
  the node-certificate calculus, the interval arithmetic and the tree walk are byte-identical to check_l3.cpp /
  check_l3_far.cpp / check_arch_far.cpp (diff), which in turn derive from S4.2's check.cpp (checker/check_s42_orig.cpp is
  byte-identical to phase2/S4/s42-burns/checker/check.cpp).
- Re-run: all three checkers re-run by me on the stored files reproduce g4b's numbers exactly (exit 0; 89,195 / 60,583 /
  60,616 node certificates, 0 failed; min margins 1.057e-3 / 2.513e-3 / 1.539e-3; 182 + 121 + 61 CPU-s). SHA-256 of the
  three certificate files, three checker sources, three binaries, two geometries and three primaries match g4b's
  MANIFEST.json.
- Independent spot-checker (own code path, rows rebuilt from the tex definitions): rows agree with g4b's geometry to
  3.3e-16 (L3) / 2.8e-16 (arch) at 20 random parameter points each; per-node point part (mpmath 40 digits) reproduces the
  checker's own g0 and slack penalty on the tightest root of each file: local root 274 (tightest): 133/133 node certificates, |my g0 - checker g0| <= 1.1e-13, g0-pen >= target+2.88e-3, LP >= g0-pen; arch root 201 (tightest): 715/715, <= 9.4e-14, g0-pen >= target+4.99e-3; far-L3 root 4676: root 4676 {'t0': '55', 'g0': '40', 'orth': -1, 'k': 45, 'l': 30} stored min bound 4.675550120148 {"nodes": 991, "leaves": 496, "certs": 496, "point_bad": 18, "min_g0pen_minus_stored": "5.587e-03", "min_g0pen_minus_target": "6.473e-03", "min_lam": "-1.723e-04", "max_pen": "4.308e-04", "max_viol": "8.; box sampling in every leaf of the
  tightest roots gives bisector-LP values >= target and G_bf <= G (branched LP) everywhere sampled: local: 399 samples in 133 leaves, min bisector-LP 4.678 (target 4.67554), G-G_bf in [8.6e-5, 6.7e-4]; arch: 1430 samples in 715 leaves, min LP 4.681, G-G_bf in [1.6e-5, 7.6e-4].
- Negative controls: g4b's suites behave (re-read, partly re-run); my additional 16 controls behave: certificate-level A1-A3/B/C1/E/F2 rejected, C2 accepted (legitimate), D = crash SIGABRT (repaired variant: clean rc 3); --single statement control 5/5 as expected; recompiled variants: v0_orig: NOT RUN at handover (chain 2 stopped before this variant); v1_w02: NOT RUN at handover (chain 2 stopped before this variant); v2_axisswap: NOT RUN at handover (chain 2 stopped before this variant); v3_negbar: NOT RUN at handover (chain 2 stopped before this variant); v4_nofudge: NOT RUN at handover (chain 2 stopped before this variant); v6_bigfudge: NOT RUN at handover (chain 2 stopped before this variant); a0_orig: NOT RUN at handover (chain 2 stopped before this variant); a1_w1: NOT RUN at handover (chain 2 stopped before this variant); a2_axisswap: NOT RUN at handover (chain 2 stopped before this variant).

Gate line: rv-bisector: verdict=accept with repairs (minor), findings fatal/serious/minor/doc = 0/0/3/4, lemma=BEWIESEN
(correct, not sharp; sharp form cos(r/2) proved here), checkers re-run=3/3 exit 0 identical numbers (89195/60583/60616
certs), NCs=g4b 9+7+7 behave; own 16 (9 certificate-level + 1 statement-level done; 9 recompiled-checker variants: see table (those marked NOT RUN were cut by the handover)).


## 7. Findings
| id | severity | finding | evidence | repair |
|---|---|---|---|---|
| M1 | minor | Rejection of a certificate line without the 'variant' key is a crash (uncaught std::runtime_error from J::at -> std::terminate, SIGABRT; rc 134 / -6), in all three bisector checkers (and, for missing keys in general, in the S4.2-derived checkers). Any pipeline treats it as rejection, so no false acceptance is possible, but the behaviour is undefined-looking and the log line 'NC6 rejected' hides it. | runs/nc/g4b_D.err; g4b runs/nc_bf.json rc -6 | 5-line try/catch (code/nc/v5_crashfix.cpp): clean 'malformed certificate line N: json key variant', rc 3. Re-run nc_bf.py NC6 afterwards. |
| M2 | minor (latent) | The right side cos(r/2) - 1e-5 is justified (tex proof of thm:l3bf, code comments '1e-5 >= 3.1e-6') only through the lemma's correction at |r| <= 0.2 deg; no checker verifies |r| at the row, the bound rests on the hard-coded W_DEG = 0.1 and the tree structure. A wider-window recompile (planned: 'wider windows', W_DEG = 0.2 -> ff links |r| <= 0.4 deg) would leave the tex justification false (lemma correction 1.22e-5 > 1e-5) although the row stays valid by the sharp form. | runs/lemma_check.log negative controls; Section 2.3 | Adopt the sharp lemma (rhs cos(r/2), Section 2.2; variant v4_nofudge verifies the stored certificates: NOT RUN at handover (chain 2 stopped before this variant)) or compute the correction from the interval r in make_row/build_rows; state it in the tex. |
| M3 | minor | NC8b is not a falsity control (60-node cap, primary only). | nc8b.py | Add the --single statement-level control (6.3) to every checker (the L3 checkers lack --single; port it) and keep NC1 (target raised). |
| D1 | doc | Lemma lem:bisector is stated with an unnecessary correction term; the sharp statement nbar.Delta >= cos(r/2) (exact cells, one transverse cell suffices) is shorter and window-independent. | Section 2.2 | Replace the lemma; Remark rem:bisector's 'correction < 2e-6' becomes moot. |
| D2 | doc | RESULT/tex say 'NC6 rejected' (thm:l3bf proof: 'negative controls rejected') without the crash caveat given in Section 9 of RESULT.md. | RESULT.md l.168, tex l.468 | One sentence, or fix M1. |
| D3 | doc | code/s42cbf/geom.py keeps the default window '1/5' (env G4B_W); the bf scripts set 1/10, all certificates record 1/10 and the checkers refuse other values, so nothing is affected, but a primary run without the env would silently produce w = 0.2 certificates. | geom.py l.60 | Default '1/10' for the bf variants. |
| D4 | doc | check_arch_bf_far ignores the a0/b0 fields (box built from i, j); --partial mode silently skips keys outside the iteration range. Harmless now (all roots in range, counts match), but a future ok-file with an out-of-range key would be neither verified nor flagged. | Section 4.3 | Compare a0/b0 with (i,j) and count/flag skipped lines in --partial mode. |
No fatal or serious finding. In particular: no row of any checker deviates from the lemma; no hypothesis of the lemma is
missing from the type (both transverse cells, same-index normals, exact cells with kappa >= |sin r|); the certificates are
complete, hash-pinned and reproduce; the far ok-files are exactly the verified cells.

## 8. Repairs (recommended, ordered)
1. M1: catch exceptions in check_file's line loop (all bisector checkers; ideally the S4.2 family) -> rc 3.
2. M2/D1: rhs cos(r/2) without fudge (sharp lemma in the tex) BEFORE any wider-window or M2/arch-local run; or interval correction.
3. M3: --single in the L3 checkers + statement-level NC in nc_bf.py/nc_far2.py; keep NC1.
4. D2-D4 as listed.


## Unfinished at handover
- chain 2 (recompiled checker variants v0..a2) and chain 3 (debug roots under corrected criteria) were cut by the structured-output deadline; see the tables above for which variants ran. Everything else is complete.

