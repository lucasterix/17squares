# WORDING_FIX_F1: F1/N1/N2 wording repair of TEAM-B-R02-H16W

- **Author:** h16w (producer). Task `teams/team-b/runs/20260924-03/prompts/h16w-f1.md`, 2026-09-24. No git mutations.
- **Scope:** wording only. The theorem, the certificate, the verifier and every non-tex file are unchanged.
- **Triggers:**
  - F1 of the internal adversary `h16w-adv` (AUDIT.md at `a8a2e15`).
  - Item 3 and notes N1, N2 of Team A's cross-audit (`8603ff1`, `teams/team-a/runs/20260924-04/xaudit-b-h16w/RESULT.md`, `REPORT.txt`).
  - Both audits are SOUND and saw the same .tex bytes (cfe8ee4 = b80738a under `h16w/`).

## The number behind F1

The threshold is t(21/20) = 2 arctan((20 − √359)/41), the root of 41m² − 40m + 1 = 0 with m = tan(t/2).

- Team A's `own_constants.py` gives the rigorous bracket (2.94157493°, 2.94157494°).
- My scratch check (exact `Fraction`: Machin π bounds and alternating Taylor bounds for cos + sin) prints `T BRACKET PASS`. It confirms t(21/20) ∈ (2.94157°, 2.94158°) and 2.9416° > t(21/20).
- So "τ₃ > 2.9416°" overstates M3. The safe forms are "τ₃ > t(21/20)" and "τ₃ > 2.9415°".

## Changed lines (before at cfe8ee4 → after; line numbers of the new file)

**1. F1: H16W_results.tex, old line 104 → new lines 104–107**

Before:
```
$\tau_1>9^\circ$, $\tau_2>5.79^\circ$, $\tau_3>2.9416^\circ$ (the last one candidate).
```
After:
```
$\tau_1>9^\circ$, $\tau_2>t(\frac{5479}{5000})$ ($>5.79^\circ$), $\tau_3>t(\frac{21}{20})$ (the last one
candidate), where $t(\frac{21}{20})=2\arctan\frac{20-\sqrt{359}}{41}\in(2.94157^\circ,2.94158^\circ)$;
a safe decimal form of the last condition is $\tau_3>2.9415^\circ$ (the form $\tau_3>2.9416^\circ$
would overstate M3, since $t(\frac{21}{20})<2.9416^\circ$).
```
This was the only flat "τ₃ > 2.9416°" in the .tex sources. The "≈ 2.9416°" and "≈ 2.942°" approximations stay: H16W.tex:27 and :33, and H16W_results.tex:5, :45 and :70.

**2. N1 (exact sets), part (ii) of 𝒩: H16W_results.tex line 93**

Before:
```
 t(\frac{21}{20})$ with $\tau_1>9^\circ$, $\tau_2>5.79^\circ$.
```
After:
```
 t(\frac{21}{20})$ with $\tau_1>9^\circ$, $\tau_2>t(\frac{5479}{5000})$.
```
The old wording "τ₂ > 5.79°" made part (ii) larger than 𝒩 outside C14, because it also admitted τ₂ ∈ (5.79°, t(5479/5000)], which H16-R3 already excludes.

**3. N1: H16W_limits.tex, old lines 72–74 → new lines 72–79**

Before:
```
\item The certified M3 excludes only packings with $\tau_3\le t(\frac{21}{20})\approx2.94^\circ$
 (the new part is the set $\mathcal N$ of Section~\ref{sec:results}); packings with
 $\tau_1>9^\circ$, $\tau_2>5.79^\circ$, $\tau_3>2.94^\circ$, inside or outside C14, are untouched.
```
After:
```
\item Covered and uncovered sets at $L\le V$ (exact thresholds, $t(w)=\arcsin\frac w{\sqrt2}-\frac\pi4$).
 \emph{Covered by M3:} exactly the packings with $\tau_3\le t(\frac{21}{20})$, where
 $t(\frac{21}{20})=2\arctan\frac{20-\sqrt{359}}{41}\in(2.94157^\circ,2.94158^\circ)$; the part not
 already excluded by CM9, F15, H16-R3 or the C14 pair-rank corollary is the set $\mathcal N$ of
 Section~\ref{sec:results}. In particular every packing with $2.94^\circ<\tau_3\le t(\frac{21}{20})$
 is excluded. \emph{Uncovered:} the set $\{L\le V:\ \tau_1>9^\circ,\ \tau_2>t(\frac{5479}{5000}),\
 \tau_3>t(\frac{21}{20})\}$ (note $t(\frac{5479}{5000})>5.79^\circ$), inside or outside C14, is
 untouched by M3 and by these accepted tilt conditions.
```

**4. N2: H16W_rules.tex, Proposition RS⁺ (E), old lines 114–117 → new lines 114–119**

Before:
```
 open $R^{t'}$, $t'<t$. Then all $\overline R^t$ lie in one narrow square $N$, and for every
 $h_N\in[-h_1,h_1]$ and every two corners $P,P'$ of these rectangles the point $q$ of
 Lemma~\ref{lem:EN} (at $\theta_N=2\arctan h_N$ equal to the true orientation of $N$) avoids
 $D\cup\operatorname{int}Z$. In particular: there is no finite cover of $[-h_1,h_1]$ by intervals
```
After:
```
 open $R^{t'}$, $t'<t$. Then all $\overline R^t$ lie in one narrow square $N$. Let $\theta_N$ be
 the true orientation of $N$ and $h_N=\tan(\theta_N/2)$, so $|h_N|\le h_1$ (Lemma~\ref{lem:EN}).
 For every two corners $P,P'$ of these rectangles the point $q$ of Lemma~\ref{lem:EN}, evaluated
 at this true $\theta_N$ (and at no other angle), avoids $D\cup\operatorname{int}Z$. Since only
 $|h_N|\le h_1$ is known, the next sentence quantifies over all of $[-h_1,h_1]$. In particular:
 there is no finite cover of $[-h_1,h_1]$ by intervals
```

**5. N2, consistent use of h_N: H16W_cert.tex, old line 80 → new lines 80–81**

Before:
```
 parameter of the cell and every $h_N\in H_\nu$: violates (E). The setup checks
```
After:
```
 parameter of the cell and every $h=\tan(\theta/2)\in H_\nu$, in particular at the true $h_N$
 whenever $h_N\in H_\nu$: violates (E). The setup checks
```

The proof of RS⁺ and the "in particular" sentence are unchanged. They already use only the true orientation.

## SHA-256 of the changed files (LF bytes)

| File | cfe8ee4 | Now |
|---|---|---|
| H16W_results.tex | 0c6a658774f47428… | 9c96e833da8c996caa18545c10d22b11aa4911613e13756dfefaa7dd62ce6d40 |
| H16W_limits.tex | d7654075fdccd6c6… | de76fd3858c3ea6cedd92d142e008fc28a4110ac2402951ce8c6232ada020468 |
| H16W_rules.tex | a017d966da4a5fb2… | a00a90a930e7cb9ce0413265f9766bf634d5fcbcde9a25c2362393a5e359690c |
| H16W_cert.tex | 7193429c85ce443a… | 43d393c1ee6ac2fc952a09fd5f5d562263a7fa818d0688248f98ed15d0985f4e |

- H16W.tex and H16W_lemmas.tex are unchanged.
- checkpoint.json is also updated (bookkeeping). Its final hash is in the final reply.

## Byte identity (scratch script, run from the repository root)

The script `byte_identity.py` compares every file tracked at cfe8ee4 under `h16w/` with `git show cfe8ee4:<path>`. Result:

- 68 files are tracked at cfe8ee4. **62 are byte-identical**, including `cert/cert_w1050.json.gz` (sha256 `f8f5c465de87acb48c1de8fa2024731e46e202509a9e29b7b8fd58c355a64df5`, the value Team A quotes), `h16w_certificate.py` and all other code and data.
- 5 files changed as allowed: the four .tex files above and checkpoint.json.
- **claim.json** differs from cfe8ee4 but equals its HEAD blob. The spawner changed it in a8a2e15/165bda57, and this task did not touch it.
- No untracked or ignored file in the directory was modified during this task (mtime check).
- The script prints `BYTE IDENTITY PASS`.

## Build

- Built with MiKTeX pdflatex (twice) in `%TEMP%\tb_tex_h16w_f1`: 14 pages, no undefined references.
- A baseline build of the cfe8ee4 sources (`%TEMP%\tb_tex_h16w_f1_base`) gave 13 pages.
- Both builds have the same 20 overfull-box warnings with identical widths; only the line numbers shift. No build product is in the repository.

## Not changed (outside this task's write set; for the spawner)

- **REPORT.md** still contains the old wording in two places:
  - Line 11 says "τ₃ > 2.9416°", the flat F1 form. Replace it with "τ₃ > t(21/20)" or "τ₃ > 2.9415°".
  - Line 111 lists as open "… complement with τ₃ > 2.94°". This is N1; use τ₃ > t(21/20) together with τ₂ > t(5479/5000).
  - Line 7 ("≈ 2.9416°") is an approximation and is fine.
- **claim.json** `remaining_gap` says "tau1 > 9, tau2 > 5.79, tau3 > 2.94 deg … untouched". This is N1; use the set of H16W_limits.tex lines 77–79. The `statement` and `coverage_gain` fields use "~ 2.9416 deg", which is fine.
- The commit subject of cfe8ee4 also says "tau3 > 2.9416 deg". That is immutable, so record the correction instead.
