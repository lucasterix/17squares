# WORDING_FIX_V2: TEAM-B-R05-TLS, versioned corrections (B-20260924-009 rev 5, queue revision 17)

Worker `tls` (producer), 2026-09-24. Inputs:
- non-author audit `teams/team-b/runs/20260924-05/tls-adv/AUDIT.md` (committed at ec6d3f2);
- the master's review, `origin/main` 5b7ff74, `research/master/spatial-structure-20260924/REPORT.md`, section "TLS session 1".

Scope:
- Wording, proof-step and attribution corrections only.
- No new search, no new scan and no mathematical extension.
- No result, statement or classification changes; the outcome stays **inconclusive**.
- `TLS.tex` (v1) is unchanged: sha256 `67b8a20ca6a7610f2b0b4ddf59effbcdcf3c8e420a65f8476bfb0a642d82773e`, byte-identical to ec6d3f2.

## Changes in TLS_v2.tex (v1 line -> v2 line)

Every corrected passage carries the mark `[v2]` in the PDF.

| # | v1 lines | v2 lines | Item | Change |
|---|---|---|---|---|
| 1 | after 11 | 12 | - | `\vtwo` marker macro. |
| 2 | 13, 15 | 14, 16 | - | Title and date say "version 2 (wording corrections)", v1 = ec6d3f2. |
| 3 | - | 21-52 | all | New section "Version 2: what changed" (V1-V6). |
| 4 | 41 | 74 | 5 | EXT461 labelled "master-accepted". |
| 5 | 43-45 | 76-81 | 3 | Attribution: CM9 and FC1-RANK are the master's; H16-R3 and H16W105 are Team B's H16 lineage; no Team A C13 result is admitted. PIN' becomes "Team A candidate lemma, reported by its producer to be valid up to 17.45 deg, not admitted, premise not used". This replaces "PIN' is valid only up to 17.45 deg". |
| 6 | after 81 | 118-121 | audit | Record correction: the pilot-2 addendum said "no further scan", yet the method control, the positive control and the exact refinement followed. Each was written down before it ran, but none was pre-planned. |
| 7 | 134 | 174-180 | 5 | Explicit status: 461300/99853 < s_17 is master-accepted (EXT461, accepted-master-audited, external attribution preserved), not pending. The label `EXT461` in scripts names this L. No 17-packing exists at that L itself, so statements there concern obstacle configurations only. |
| 8 | 198 | 244-259 | 3 | Exact H16 citation. At 370fcae the chord lemma has source label `lem:C` and prints as **Lemma A**. Interval hitting has `lem:I` and prints as Lemma B. The printed Lemma C is grid covering, which TLS does not use. Checked from the compiled `.aux`. Both lemmas are verbatim Lemmas A and B of `H16_v2.tex`, the H16-R3 evidence. |
| 9 | 204 | 265 | 3 | "H16's Lemma C" becomes "H16's chord lemma". |
| 10 | 220 | 281 | 3 | Lemma header: "370fcae label lem:I, printed Lemma B". |
| 11 | 270-271 | 331-332 | 3 | "Lemmas C and I (admitted with H16-R3/H16W105)" becomes "chord and interval-hitting lemmas (printed A and B; admitted as part of the evidence for H16-R3)". |
| 12 | 383-384 | 444-454 | 1 | Lemma W proof, detailed below. |
| 13 | 422-423 | 492-495 | 3 | Domino numbers are marked "at V", with general formulas 1/sqrt2-(1+delta-sqrt2) and 3/sqrt2-delta and values at 461300/99853. |
| 14 | 432 | 504-510 | 4 | E1 contacts: kfield prints 24, but E1 has 22 closed contacts. The pairs (1,9) and (12,14) are support-line equalities without contact, with vertical distance L-2. Sources: e1-contacts, b401b576; the audit reproduces 22. Not load-bearing. |
| 15 | 480 | 558-559 | audit | L = 4.9 evaders: maximal tilts are 21.3-44.6 deg (41.26, 42.57, 44.64, 21.31), not 22-45. |
| 16 | 486-487 | 565-576 | 2 | Thinness example, detailed below. |
| 17 | 497 | 586-592 | audit | Evaders are known only at L = 4.9. The searched domain was widths > w_design (tilt > ~0.015724 rad, float), whereas C13 is widths > w0* (tilt > 1/64). Tilts in (1/64, ~0.015724] rad were never searched. The audit's "about 0.01566" is recomputed as 0.015724. |
| 18 | 510 | 605-608 | 3 | 45-deg pair numbers are marked "at V", with general formulas. The range length is exactly 1/4 for every L and is < T at all three L. |
| 19 | 537 | 635-638 | 3 | Existence threshold w_T(L) = (5+sqrt(25-16 delta))/8, with exact brackets (1.095876, 1.095877) at V, (1.095895, 1.095896) at U_- and (1.110465, 1.110466) at 461300/99853. v1's "1.0959" holds at V and U_- only. |
| 20 | 545-548 | 646-654 | 3, 5 | Gain section: the accepted list is as of 833d690. Attribution fixed; PIN' unadmitted; T12-RC, T14, PIN' and HOME are absent from `control/claims.json` at 5b7ff74; EXT461 accepted. |
| 21 | 550 | 656 | 3 | "H16's admitted Lemmas C/I" becomes "chord and interval-hitting lemmas (printed A and B)". |
| 22 | after 567 | 674-684 | - | Records the master decision (stop, inconclusive; the reopening conditions) and the audit's three calibration conditions. Starts nothing. |
| 23 | after 580 | 698 | - | Replay line `python tls_v2_checks.py`. |

**Row 12 (Lemma W proof).** The proof now derives the needed inequality from the hypotheses:
1. A <= 1 and l <= 1 give g = L-2A-2l >= delta.
2. The hypothesis sqrt2-delta > g then gives delta < sqrt2/2 < 2sqrt2-2, because 3sqrt2 > 4.
3. Therefore phi(sqrt2) = sqrt2-delta/2 > 1.
4. phi is concave, so phi >= 1 on [1, sqrt2]; also m = A-T < 1.

**Row 16 (thinness example).**
- **Withdrawn:** the centroid scaling by 1.001 with float loss (8,9). It is inadmissible: S5 leaves the box already at r = 10001/10000, with margin -1.28e-4.
- **Replacement:** dilate the centres of the seven tilted squares about (L, ybar), orientations fixed, by r = 10001/10000 and by r = 1001/1000.
- **Exact result:** both configurations are admissible, and the loss rises from (6,6) to (7,9) at w_test and at w_design.

## Other changed or new files

| File | Status | Change |
|---|---|---|
| `claim.json` | changed | Only fields named `*_as_repaired` were appended: statement, dependencies, evidence, producer_commit, independent_audit, replay, coverage_gain, remaining_gap. The original fields are unchanged; the only edited byte is the comma after `remaining_gap`. |
| `checkpoint.json` | changed | A `v2_corrections` block was appended. The session-1 content is unchanged. |
| `tls_v2_checks.py` | new | Exact Fraction checks A-D. It imports the unchanged `tls_exact.py` and `tls_evader.py`. |
| `v2/v2_checks_result.json`, `v2/v2_checks_log.txt` | new | Output of `python tls_v2_checks.py`, which ends in `TLS V2 CHECKS PASS`. |
| `TLS_v2.tex` | new | Compiled twice with pdflatex in `%TEMP%\tb_tex_tls_v2`: 12 pages, no errors, no overfull boxes, no undefined references. No build products are kept. |

sha256 (LF bytes on disk):
- TLS_v2.tex `57f67e2234fa6df13f830f4d366d827c4cf15048d8f2fc2a98e3ed62f955d913`
- tls_v2_checks.py `935e0adb711e9826c688db701e839c3afeb33b2a4877024d567221fb06bc26e1`
- v2/v2_checks_result.json `4dc849ad4dbfeb2d3849cc27e369ae545aee9e5a0a35b026d5bdd90bc2f0f088`
- v2/v2_checks_log.txt `4ca5d8c09263622f3e67271440fab4c2cee878e4c239d687664331da35fa708f`
- claim.json `c8986171926a472888d18fec61c0c2ba8b00279ca183653090843cff48f1b318`
- checkpoint.json `0674455179a12cc06e5ec48eedbc11bb6763e7541659a08577798ad74527d8a6`

**Byte identity.** All other 74 of the 76 files committed at ec6d3f2 under `tls/` are byte-identical to ec6d3f2 (sha256 of `git show ec6d3f2:<path>` compared with the working copy). This includes TLS.tex, REPORT.md, every script, input and scan output.

## Notes for the master

1. **Item 3 as worded is only half right.** The instruction says the chord lemma "is Lemma C of H16.tex at 370fcae, not Lemma A". That holds for the *source label* only.
   - As printed, the chord lemma is Lemma A, because H16 uses `\renewcommand{\thelemma}{\Alph{lemma}}` and the chord lemma comes first.
   - The printed "Lemma C" is the grid-covering lemma, and there is no printed "Lemma I".
   - H16_v2.tex, the admitted H16-R3 evidence, also has chord = Lemma A.
   - So v1's "Lemma C / Lemma I" citations were label names. v2 cites label, printed letter and title together.
2. **No "EXT461 pending" label** exists in v1 TLS.tex, claim.json or REPORT.md. v1 already listed EXT461 as accepted. v2 only makes the status explicit.
3. **Process deviation.** At the start of this task one `git fetch origin` was run by mistake. It updated remote-tracking refs only. There was no other git mutation.
