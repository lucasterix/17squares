# WORDING_FIX_W: W1-W4 wording repair of TEAM-B-R03-ER6PLUS

- **Author:** er6-plus (producer). Task B-20260924-006 rev 3, prompt `teams/team-b/runs/20260924-04/prompts/er6-plus-w.md`, 2026-09-24. No git mutations.
- **Trigger:** W1-W4 of the non-author adversary `er6-plus-adv` (AUDIT.md at `55fc512`, verdict SOUND, item 5 SOUND-WITH-REPAIR).
- **Scope:** wording only, in `ER6PLUS.tex`. `claim.json` only gains two new fields (`coverage_gain_as_repaired`, `remaining_gap_as_repaired`); no original field was rewritten. No theorem, proof step, table, checker or output changed. `REPORT.md` is frozen evidence and keeps its original wording. The superseded phrases are REPORT.md:9 ("three or four obstacles are already enough"), :43 ("Every bound is sharp") and :46 ("first exceeds 10 at ρ = 1/120").
- **Deviation from the adversary's literal W1 text (flagged):** the audit proposes "the hypotheses allow 11–17 near-axis squares". By Lemma 4(a) (`lem:sep`), the |T| designated squares are not near-axis. So the hypotheses allow 11 to 17−|T| ≤ 14 near-axis squares, and the part with ≥ 15 is empty (|T| ≥ 3). I used the correct range. The F15 remark is kept in the adversary's form ("within F15's own stated domain").

## Changed lines (before at 55fc512 → after; new line numbers)

**W3a. Abstract, old 29–30 → new 29–32**

Before:
```
(Theorem~B): six label sets of sizes three and four suffice, among them the
three labels $\{0,3,4\}$. Theorem~B implies Theorem~A and ER6. Both theorems
```
After:
```
(Theorem~B) for the six listed label sets of sizes three and four, among them the
three labels $\{0,3,4\}$, and hence for their supersets in $S$. No other subset
is claimed; among the three-element sets, only $\{0,3,4\}$ reaches ten in the
scans. Theorem~B implies Theorem~A and ER6. Both theorems
```

**W3b. Section title, old 310 → new 312**

Before: `\section{Theorem B: three- and four-obstacle sets}`
After: `\section{Theorem B: six three- and four-obstacle sets}`

**W3c. Section 4 intro, old 313 → new 315–318**

Before:
```
strip directions found that capacity ten already holds for smaller sets.
```
After:
```
strip directions found that capacity ten already holds for the six smaller sets of
Table~\ref{tab:B}. Only these six sets, and by monotonicity their supersets in $S$, are
claimed. Among the three-element sets, only $\{0,3,4\}$ reaches ten in the scans; other
subsets are not claimed.
```

**W1. "What is and is not covered", Overlaps item, old 388–390 → new 393–399 (old 391–392 = new 400–401 unchanged)**

Before:
```
\item Overlaps: a packing in $\mathcal D_T(L)$ has between $11$ and $14$ near-axis
 squares (by the accepted F15 at most fourteen) and between $|T|$ and $6$ squares of tilt
 $>1/64$. The domains may therefore overlap regimes that are already excluded or pending
```
After:
```
\item Overlaps: $\mathcal D_T(L)=\varnothing$ is proved, so the counts below describe the
 hypothesis region that the theorems exclude, not packings that exist. Hypotheses (i) and
 (ii) allow between $11$ and $17-|T|\le14$ near-axis squares (the $|T|$ designated squares
 are not near-axis by Lemma~\ref{lem:sep}(a)) and between $|T|$ and $6$ squares of tilt
 $>1/64$. A part with fifteen or more near-axis squares would already be excluded by the
 accepted F15, within F15's own stated domain; here that part is empty because $|T|\ge3$.
 The excluded regions may therefore overlap regimes that are already excluded or pending
```

**W2. Controls, positive-control item, old 428–429 → new 437–440**

Before:
```
 over the phases is $10$. So each bound of ten is attained by an actual packing
 and is sharp. Seven full obstacles with $b=1$ at $\alpha=0$: capacities
```
After:
```
 over the phases is $10$. So each strip-capacity value $10$ is attained by the E1V
 centres, and this method cannot exclude fewer than eleven near-axis cores for any
 phase. This is sharpness of the strip-capacity relaxation, not of any packing
 statement. Seven full obstacles with $b=1$ at $\alpha=0$: capacities
```

**W4. Controls, enlarging-ρ item, old 435 → new 446 and old 439–440 → new 450–460 (old 436–438 = new 447–449 unchanged)**

Before (435):
```
 in all cases. At the stated phase, the first $\rho$ with bound $>10$ is: $\{3,5,7,8,13\}$,
```
After (446):
```
 in all cases. At the stated phase, the first tested $\rho$ with bound $>10$ is: $\{3,5,7,8,13\}$,
```
Before (439–440):
```
 $\{3,4,5,7\}$: $1/64$; $\{5,7,8,13\}$: $1/48$. The radius $1/128$ has almost no slack at
 the stated phase for $\{0,3,4\}$, $\{0,4,8,13\}$, $\{0,3,4,7,8\}$ and $\{0,3,4,7,13\}$.
```
After (450–460):
```
 $\{3,4,5,7\}$: $1/64$; $\{5,7,8,13\}$: $1/48$. These are grid statements on the tested grid
 $\rho\in\{1/128,\allowbreak 1/120,\allowbreak 1/112,\allowbreak 1/104,\allowbreak 1/96,\allowbreak
 1/88,\allowbreak 1/80,\allowbreak 1/72,\allowbreak 1/64,\allowbreak 1/56,\allowbreak 1/48\}$.
 A listed value is not a threshold. The inner squares are nested, so at a fixed phase the
 bound is non-decreasing in $\rho$; the bound is $10$ at the preceding grid value and exceeds
 $10$ from the listed value on. For
 $\{0,3,4\}$, $\{0,4,8,13\}$, $\{0,3,4,7,8\}$ and $\{0,3,4,7,13\}$ the non-author audit
 (\texttt{er6-plus-adv}, \texttt{adv\_out\_mutations.json}) also tested $\rho=1/124$ and
 found $10$. So for these four sets the bound is at most $10$ for every $\rho\le1/124$ and
 exceeds $10$ for every $\rho\ge1/120$: the threshold lies in $(1/124,1/120]$. The radius
 $1/128$ has almost no slack at the stated phase for these four sets.
```

Support for the W4 sentences (no new claim):
- **Grid.** The grid is the `rhos` list of `out_mutations.json`.
- **Preceding grid value.** It gives exactly 10 in all 13 rows.
- **Monotonicity.** K_i(ρ) has side 1−8ρ with fixed centre and frame, so the K_i are nested. Hence E_T and every Y_k grow with ρ, and ν_b is monotone under inclusion.
- **The value at 1/124.** It is `adv_out_mutations.json` (`rho` grid [1/128, 1/124, 1/120, …], and `rho_small`) at 55fc512.
- **Scratch replay (not a deliverable, nothing written to this directory).** It imported the unchanged `erp_check.py` with bytecode writing disabled and ran `run_case(..., both=True)`, that is, methods W and H.
  - At ρ = 1/124, all 13 rows give 10.
  - At ρ = 1/120, the four named sets give 11 and the other nine give 10.

## claim.json

The two new fields are appended after `remaining_gap`. The original fields are untouched and in the same order; a JSON comparison with the 55fc512 file confirms that each of them is equal.

- `coverage_gain_as_repaired` (W3): covers the six listed sets and, by monotonicity in T, every subset of S that contains one of them. 25 such subsets have at most five elements. All seven six-element subsets and S also qualify. No other subset is claimed. Among the three-sets, only {0,3,4} reaches ten in the scans.
- `remaining_gap_as_repaired` (W4, W2): ρ values are grid statements. The threshold for the four low-slack sets lies in (1/124, 1/120]. Sharpness holds only for the strip-capacity method.

`producer_commit` (null) and `independent_audit` (pending) are left as they were. Filling them is for the spawner or master.

## Hashes (sha256 of the LF bytes to be committed)

| file | before (55fc512) | after |
|---|---|---|
| ER6PLUS.tex | 1197718f1d2d9eec17a9d6777f859eca039f30b5fa848eead326cfd87864fe94 | 55d9ec5003529ca7dd838ca1683a06f14aa9f24de01b482924dacb4f0350cb1b |
| claim.json | 10181e4402603fdf915caa69f16ca999b72097d6e169b5112a8bc059980d6288 | a26153c06855ecb48fc3355e9418c2bdeeef063a02af364dbb1dcfb43f2ae18d |

`checkpoint.json` was also rewritten, as a progress file. Its producer-run version stays at 55fc512.

## Byte identity (code and outputs)

`git hash-object <file>` equals `git rev-parse 55fc512:<file>` for these 12 files:
- REPORT.md, erp_check.py, erp_kernel.py;
- out_main.json, out_cross.json, out_controls.json, out_mutations.json, out_probe.json, out_lemma.json, out_explore.json;
- out_all_log.txt, out_explore_log.txt.

For 10 of them the raw working-copy sha256 also equals the committed sha256. `erp_check.py` is 0eb29026…484d23e, `erp_kernel.py` is cca7f1d0…87fa7fb and `out_main.json` is e29a6fab…c154d373.

The two logs are the exception. Their working copies were already CRLF before this task (mtimes 05:04 and 05:14, untouched by me). Git normalises them to the committed LF bytes (01c9db0f…2f91909 and e51011ad…8c949), and `git status` shows no change.

## Build

- Built with pdflatex in `%TEMP%\tb_tex_er6plus_w`, two passes, exit code 0. The result is 8 pages.
- The warnings are the same as for the 55fc512 source: one underfull caption line and one `h`→`ht` float note.
- There are no overfull boxes.
- No build products are in the repository.
