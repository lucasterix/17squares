# REPORT — h16 v2 (versioned wording and explicit-raise revision of TEAM-B-R02-H16-R3)

Provenance: transcribed by the Team B spawner from the final reply of worker `h16` (prompt `../prompts/h16-v2.md`, wave-4 workflow `wf_dd0101e0-3fb`, 2026-09-23). Stored outside `h16/` so the v2 manifest check stays exact.

Spawner replay (2026-09-23, Windows 11, Python 3.12.10): r3/r2 v2 PASS (also under `python -O`), h16_exact_v2 selftest PASS, random_control_v2 PASS, tests/test_v2_raises.py V2 MUTATION TESTS PASS, tests/check_v2_equivalence.py V2 EQUIVALENCE PASS, make_manifest_h16_v2.py --check MANIFEST H16 V2 CHECK PASS; v1 r3_certificate.py still PASS (pinned bytes unchanged).

## Final reply (verbatim)

Version 2 of TEAM-B-R02-H16-R3 is finished: wording and checker fixes only, no mathematical change. The pinned files at `370fcae` are still byte-identical (H16.tex, r3_certificate.py, r2_certificate.py, h16_exact.py, controls/random_control.py and the claim.json statement). All replays pass, the five deliberately broken copies fail with exit 1 under `python -O`, and the manifest check passes.

**New files** (sha256 of LF bytes; directory `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\h16\`):
- `H16_v2.tex` 0851a979587b0c7fcef15e9fbbae324ed94e1c881d0907ab6ab88c14481ffde2
- `r3_certificate_v2.py` 613feb74be995f9c36a318c11bc9e787f0375874109a6165ec417adba96f1056
- `r2_certificate_v2.py` 9a94ba46bf6ff3fb1965267861422ccba942c1a45fedfe7ca6f9a1ae80f7e546
- `controls/random_control_v2.py` 36b69ec4ad4e1b7c89849d6e8670d01e6db498bba8b588a003e0ac8ee611ca7c
- `h16_exact_v2.py` e90eeaa06347639d2e0ce3a51703a9e44aaee4f48c019f3db01847a8c43d2297 (not in the prompt's list: its selftest also used assert, and random_control_v2 imports it)
- `tests/test_v2_raises.py` 79aaacb8785336c48b394aae39868c93acd60cbfa6fe007aeea02508d48765d3
- `tests/check_v2_equivalence.py` e16a5add8866ece4a61077535f41d4eea4713df87296b0d3146668b3dc2ad998
- `make_manifest_h16_v2.py` 782c9f6983ca6a0acc5dd17e7f3fd15d30bf61e91c3424c46d2b2e049283b3ff
- `MANIFEST_H16_v2.json` 8e1d26a02494c799356b1a52b7765f559f4be719e79360f00100a29f34ebdfb9

`checkpoint.json` was also updated; the v1 content is kept under the key `v1_checkpoint`.

**Text changes, source line numbers v1 → v2** (the version note at v2 l.25–43 lists them all, and `diff` shows exactly these hunks):
- **Layout:** `\emergencystretch`, after v1 l.4 → v2 l.5.
- **Author line:** now states "Version 2", v1 l.16 → v2 l.20–21.
- **O1 (lemma letters A–F):**
  - Theorem R3, Corollary M and Proposition R2 now print under those names (v1 printed "Theorem 1 (R3)" and so on): after v1 l.11 → v2 l.13–15, and v1 l.205/248/268 → v2 l.231/275/298.
  - The abstract names Lemma D: v1 l.31 → v2 l.55.
  - A sentence listing the letters opens Section 3: v1 l.83 → v2 l.107–109.
  - Source label keys now match the printed letters: 21 hunks, v1 l.107 … 331 → v2 l.133 … 366.
- **O2 and N3:** in the Remark, "the tilt-0 case of H16 (the H16 consequence of Lemma AX)", and Corollary M is "incomparable with" CM9, with the two tilt profiles that show it. v1 l.258–264 → v2 l.285–294.
- **N2:** exact width margin 61/64291328705000 ≈ 9.5·10⁻¹³, v1 l.221 → v2 l.247–248.
- **O3:** correct timings, random_control about 3 s. v1 l.334 → v2 l.369–372; v1 l.337–341 → v2 l.375–379; new lines at v2 l.381–383 and 385–388.
- **O4:** the chord-threshold remark is limited to the one-parameter family of grids described, v1 l.317 → v2 l.350–352.
- **Replay pointers:** text now cites the v2 scripts and mutations M2 and M4 at v2 l.303, 317–318, 320–321, 328, 331–336. Two v1 claims had no replay in the delivered files (the "mutation test (loose sets enlarged by 0.03)" and the w0 = 1 controls at L = 4.707 and 4+985/1393); both are now replayed.

H16_v2.tex compiles cleanly in `%TEMP%\tb_tex_h16v2` (6 pages, no overfull lines or undefined references).

**Replays** (repository root, Python 3.12.10):

| Run | Result |
|---|---|
| v1 scripts, without -O | all 4 print PASS |
| v2 scripts, with and without -O | R3, R2, H16 EXACT SELFTEST and RANDOM CONTROL print PASS (v2); disk mode prints VALID 16+DISK CONFIGURATION (L > V) |
| `tests/test_v2_raises.py` | V2 MUTATION TESTS PASS |
| `tests/check_v2_equivalence.py` | V2 EQUIVALENCE PASS |
| `make_manifest_h16_v2.py --check` | MANIFEST H16 V2 CHECK PASS |

- **Mutation tests:** no v2 file contains an assert (v1 had 17, 12, 9 and 11). Under -O, M1 (w0 → 10959/10000), M2 (cross at w0 = 1), M3 (w1 → 103/100), M4 (loose sets enlarged) and M5 (g → 7/10) each exit 1 with a FAIL (v2) line and never print PASS. The same mutations of v1, run without -O, fail by AssertionError. The w0 = 1, L = 4.707 control still passes.
- **Equivalence check:** after turning each assert into its explicit check, the v1 and v2 syntax trees are identical, and their output matches except for "(v2)".
- **Manifest check:** the pinned files also match `git show 370fcae`.

I checked that the two test scripts and the manifest check each detect a deliberately broken file.

---

FULL REPORT TEXT

# REPORT — h16 v2: wording and checker-robustness revision of TEAM-B-R02-H16-R3

- **Claim ID / family:** TEAM-B-R02-H16-R3 (Theorem R3, Corollary M, Lemma D), family B-CM9X.
- **Producer:** Team B worker `h16`. Pinned producer commit `370fcae`. Audits addressed: h16-adv (`15ace68`, O1–O4) and Team A (`ef27daf`, N1–N3), both SOUND.
- **Status:** candidate, unchanged. Version 2 changes wording only. The theorem, lemmas, proofs and certificate are unchanged.
- **Domain and statement:** identical to v1 (claim.json statement pinned; its "Lemma S" is Lemma D). Master review is still required.
- **Dependencies:** none.

## What changed

1. **H16_v2.tex:** the changes and line numbers listed in the reply above. The version note at the top lists every hunk. It was generated from a diff against the pinned H16.tex and re-verified.
2. **v2 checkers:** every `assert T, M` became `if not (T): raise CertificateError(M)`. The PASS line gained "(v2)". The `__main__` block prints "... FAIL (v2): msg" and exits 1. The docstring corrects "t0 ~ 5.78" to 5.79.
3. **h16_exact_v2.py:** added for the same reason (N1 applied to the selftest).
4. **tests/test_v2_raises.py:** mutated copies are written only to a temporary directory. v1 is never run with -O.
5. **tests/check_v2_equivalence.py:** mechanical equivalence of each v1/v2 pair (normalised AST plus stdout).
6. **Manifest:** new files; pinned files with their hashes at `370fcae`; claim.json statement hash; five unchanged replay inputs (controls and E1V).

## Reproduction

The commands and outputs are listed above. Timings: r3, r2 and h16_exact about 0.2 s each; random_control about 3 s; each test script about 7 s.

## Adversarial checks

- Two deliberate changes to the logic of scratch copies of v2 were each detected by the equivalence checker: `>=` changed to `>` in `cell_ok`, and one raise removed.
- The manifest check detects a changed pinned hash and a changed new-file hash.

## Coverage and remaining gap

Unchanged:
- H16 for tilts in (5.79°, 9.03°] is open. The method limit is w ≈ 1.0958768, where T_k becomes empty.
- CM9X targets T1 and T2 are not addressed.
- G is unresolved; the lower bound stays 4.5625.

**Attack first:** (1) whether the version note's line list is complete (`diff H16.tex H16_v2.tex`); (2) the equivalence checker's normalisation, which ignores messages, docstrings and the `__main__` block, the last compared against a fixed expected text; (3) the tilt-profile argument for "incomparable with CM9" (Remark, v2 l.285–294).
