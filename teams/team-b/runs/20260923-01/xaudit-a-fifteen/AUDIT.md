# AUDIT — Team B cross-audit of TEAM-A-R02-FIFTEEN, Route I (joint-x-decide)

Worker `xaudit-a-fifteen` (Team B, run 20260923-01). I did not author any Team A
claim. The review worktree is detached at Team A commit `3952f75`. I did not write
to it and ran no Git mutations; its `git status` is clean.

- **Object.** Team A candidate TEAM-A-R02-FIFTEEN: at `L <= V = 11689/2500`, no
  admissible packing of 17 unit squares has fifteen squares of unsigned tilt
  `<= 1/64` rad. I audited Route I in full depth. This route is
  `teams/team-a/runs/20260923-01/joint-x-decide/`, with claims TEAM-A-R02-JX
  (X-mode) and TEAM-A-R02-JX-R (R-mode). I also checked how
  `closure-writeup/FIFTEEN_CORE_CLOSURE.tex` uses Route I.
- **Producer commits.** Every file is cited at the commit where it first appears;
  none changed up to `3952f75` unless noted.
  - `c6f8e6f`: `JX.md`, `jx_lp.py`, `jx_tile.py`, `certs/*.jsonl.gz` (X-mode),
    `LARGE_CERT_MANIFEST.json` (last changed at `08b11ad`), and
    `xaudit-joint-x-decide/`.
  - `7bac6d4`: `closure-writeup/FIFTEEN_CORE_CLOSURE.tex` (sha256 `c3809c47c0e61327…`
    of the committed bytes, unchanged to `3952f75`), `closure-writeup/claim.json`
    and `xaudit-closure-writeup/`.
  - `c317736`: `archive/.../master-parallel-20260922/TOKEN_STRUCTURE.tex` (TKPG)
    and `archive/.../r3_20260922/family-B/SAME_CELL.tex` (SC1).
  - `70ac1e4`: `teams/team-a/runs/20260922-01/structural-alternative/STRUCT.md`
    and `.../core-row-geometry/cands/PAIRW_nop.json`.
- **Status of this audit.** Complete for Route I. Routes II and III were not
  audited in depth (see §8).

## 1. Route choice and why

I chose Route I, for three reasons:

1. Its X-mode certificates, 38 files with 755,924 Farkas leaves, are committed in
   Git.
2. Its R-mode certificates are local-only, but the committed tiling script
   regenerates them deterministically in about 20 minutes on 8 processes. I
   regenerated them in full (§4.2).
3. Every certificate is a Farkas certificate of one uniform kind, so a single
   independent exact kernel can check all of them.

The other two routes are weaker candidates for a full-depth audit:

- Route II's certificates are all local-only, and there are 3.1M leaves of them.
- Route III has 20M leaves and eleven heterogeneous kill tests (S1–S7, P1–P4, PM).
  Several of those tests carry their own geometric theorems (Theorem A, Lemma 6*/7,
  AH1, CF1), and a full independent re-derivation plus replay of all of them does
  not fit this budget.

## 2. Statement audited, domain, dependencies

**Domain.** All admissible packings in `[0,L]^2` with `L <= V`:
- closed unit squares, pairwise disjoint interiors, boundary contact allowed;
- unrestricted rotations; unsigned tilt `t = dist(theta, (pi/2)Z)`.

**Reduction.** Enlarging the container to `[0,V]^2` preserves admissibility and
tilts. Fifteen selected squares have `t <= 1/64`. The other two, `Q_1` and `Q_2`,
are arbitrary: they may also be near-axis, and `t_j` ranges over `[0, pi/4]`.

**Route I conclusion.** `F15(V)` is empty. Hence at every `L <= V`, every packing
has at least three tilts `> 1/64`.

**Dependencies.**

| id | used by | status | my check |
|---|---|---|---|
| TKPG: chord profile, core lemma, `thm:tokens`, `cor:packing`, `lem:gaps` (repair `E ⊂ [0,L]`), `cor:pin` | I-X, I-R | inherited-audited | re-derived (§3.1) |
| TA1 steps (a), (b) | I-X, I-R | inherited-audited | re-derived (§3.2) |
| packing ⇒ R (atoms R0, R1, R3; R2 and R4 unused) | I-X, I-R | archived PROVED | re-derived (§3.3) |
| T1 segment lemma, boundary columns, 9 types | I-X, I-R | archived PROVED | re-derived (§3.4) |
| STRUCT, only W1–W5 + Pin + X-lines | I-X only | candidate | re-derived (§3.5) |
| SC1 (`F <= D` in the class) | I-R only, on 920 leaf pairs with `f1_lo + f2_lo > D` | inherited-audited; fresh Team A audit SOUND at `f505750` | NOT re-audited; statement and interface checked (§3.8) |

Not used by Route I: M1, RP3, RP4, MP6, MP7, RP4O1, Corollary K, STRUCT X(5)
and STRUCT Prop G. AH1 is also not used (see §3.2).

## 3. Re-derivations (from the definitions, by me)

Constants:
- `s = 3937/4000`, `d = V - 4s = 3693/5000`, `gamma = V - 4 = 1689/2500`, `h = s - d`.
- `iota = (1-s)/2 = 63/8000`, `sigma0 = 1 - d/64`, `delta0 = sigma0 - s = 1347/320000 > 0`.
- `C_k = (ks+d, (k+1)s)` open, `H_m = [m, m+gamma]` closed.

Thin exact facts:
- `gamma + d = 7071/5000`, and `7071^2 = 49999041 < 2·5000^2`, so `gamma + d < sqrt2`.
- `s <= 1 - δ - δ^2/2 - δ^3/6 = 1548095/1572864 <= ell(1/64)` with `δ = 1/64`, by
  `cos δ >= 1 - δ^2/2`, `sin δ >= δ - δ^3/6` and `sin 2δ <= 2δ`. The margin is
  `451/196608000`.

### 3.1 TKPG

**Core lemma.** The corners of the centred square of side `s` satisfy
`|u·p|, |v·p| <= s·w/2 <= 1/2`, because `w·ell = 1 - (w-1)^2(w+1) <= 1`.

**Chord superlevel set.** `{chord >= 1}` has length `w - (w^2 - 1) = ell`. The
vertex-region formula applies because `a >= K = ac`. So every axis-parallel line
through the open core has a chord `>= 1`.

**Probes and counts.** For generic `a ∈ (d,s)`, the points `a + ks`, `k = 0..3`,
are exactly `(a + sZ) ∩ (0,V)`, because `a + 4s > V` and `a - s < 0`. Each open
core interval of length `s` contains exactly one probe. At most four disjoint
chords `>= 1` fit on a line, since `V < 5`. The counts sum to 15, so they are
`4, 4, 4, 3`.

**Token theorem.** I re-proved it:
- `sum_i k_i(a) = 24 - kappa(a)`, and each `k_i` is nonincreasing, so `kappa` is
  nondecreasing.
- If `kappa` is not constant, some token decreases. It cannot lie in a full row,
  because a full row's column sum is 6 and has no increasing summand. So that
  token's row equals `lambda(b)` for all `b`. Its row is nonincreasing and
  `lambda` is nondecreasing, so both are constant.
- With `lambda ≡ r`, all rows are constant, and all full-row columns are constant.

**Index characterisation.** Index `j` at all generic phases holds exactly when
`p ∈ [js, js+d]`: let the phase tend to `s` and to `d`.

**lem:gaps.** An open `E` lies in one closed complementary gap `[e_i, s_{i+1}]`
of the four chords. That gap lies in `[i, i + gamma]`, because `i` intervals of
length `>= 1` lie to the left and `4 - i` to the right. So `cor:pin` holds.

### 3.2 TA1 steps

- **(a)** A full probe carries four selected chords `>= 1`. A chord `> gamma` of
  `Q_j` on it would give a total `> V`, which is impossible.
- **(b), one band.** The complement of the bands in `(0,V)` consists of pieces of
  length `d`, and `|A_j| = f_j >= sqrt2 - gamma > d`. So `A_j` meets a band. If it
  met two, they would be consecutive, forcing `kappa = k` near `s` and
  `kappa = k+1` near `d`, which contradicts monotonicity.
- **(b), rows.** `A'_j` misses every `C_l` with `l ≠ r`, because those horizontal
  lines are full at every `y` and a row has no phase exceptions. Hence
  `A'_j ⊂ [rs, (r+1)s + d]`.
- Only `f_j > d` is used here. AH1 and `cor:unique` are not needed (this matches
  footnote e of the TeX).

### 3.3 packing ⇒ R, in the part Route I uses

- **R1 (horizontal lines in `C_l`, `l ≠ r`).** These lines carry the four cores of
  row `l` at every point.
- **R3 (full column probes, `kappa(phi) ≠ k`).** The line carries 3 full-row cores
  plus the row-`r` core. By `cor:pin` the window atom and the sum atom (`<= gamma`)
  hold at generic phases.
- **Limits.** Route I takes limits only toward a component end, along points of the
  abutting full set:
  - generic probes in R-mode;
  - every point of `X_4` in X-mode, which needs no genericity.
  - The window condition passes to the limit because the windows are closed and
    pairwise separated (gap `1 - gamma > 0`), and the chord endpoints are
    continuous there.
  - Continuity holds because at a strict poke the line crosses exactly two
    non-vertical edges.
- **Correction 9.** Chords are open, and np covers contact (`x - w/2 = X_L`, empty
  chord). No supporting line is ever counted as a chord.

### 3.4 Types (T1, boundary columns)

- **Segment.** Suppose `{kappa = k}` is `(a_k, a_{k+1})` with `d < a_k` and
  `a_{k+1} < s`. The abutting column-`k` probes are full, so `A_j` fits inside a
  segment of length `< h < d < sqrt2 - gamma <= f_j`, a contradiction.
- **Boundary.** If `k_j = 0` and `kappa = 0` only on `(d,b)`, then `A_j ⊂ (-inf, b]`.
  But `sup A_j >= (w + f)/2 >= 1 > s`. Here `w + f = 2w - gamma(w^2 - 1)` is concave
  with endpoint values 2 and `2 sqrt2 - gamma`.
- **Two columns.** `k_1 < k_2` forces `{kappa = k_1}` initial and `{kappa = k_2}`
  final, with `1 <= k_1` and `k_2 <= 2`. The two jump points coincide, since
  `kappa` is integer-valued. This is type SW.
- **Result.** 9 types × `r ∈ {0,1,2,3}` = 36 classes, all complete. A skipped
  `kappa` value is absorbed into Cki / Ckf / SW.

### 3.5 STRUCT parts used by X-mode (W1–W5, Pin, X-lines)

- **W1.** `p = c_x - s/2 >= (w - s)/2 >= iota`.
- **W2.** SAT gives an edge normal `n` of either near-axis square with
  `|n·Δc| >= 1/2 + (|cos φ| + |sin φ|)/2 >= 1`.
  - For `n = ±(cos θ, sin θ)`: `1 <= |Δc_x| + d/64`.
  - The other normal forces `|Δc_x| >= 64(1 - d) > V - 1`, which is impossible.
- **W3 / W4(iii) / W5.** Chains of `sigma0` from the walls. Order follows from
  `p_{k+1} >= (k+1)s > ks + d >= p_k`.
- **W4(i).** Row-`r` cores contain distinct probes (disjoint open intervals), so
  they contain `{0..3} \ {kappa}` in order.
- **W4(ii).** Closure over generic phases.
- **Pin.** Index `k+1` on `(lo, b)` and `k` on `(b, hi)` give `p ≤ ks + b ≤ p`.
- **X-lines.** Four cores from four distinct selected squares.

Everything here follows from TKPG and SAT alone. **Finding F1** (§7): the X-mode
"CONDITIONAL on STRUCT" is therefore conservative. It needs only these five
elementary lemmas, which are now re-derived by three non-authors (Team A's two
adversaries and this audit). Master may narrow the condition to "W1–W5".

### 3.6 Component tables

For every type I re-derived the table entries, including walls and SW:
- `E_L(k) = ks + iota + (k-1)delta0`, `E_R(k) = (k+1)s + d - iota - (2-k)delta0`.
- The abutting `X_4` parts:
  - `((k-1)s + d, E_L(k))`: core `k` has constant index `k-1`, and `G_{k-1}` has
    right end exactly `E_L(k)`.
  - `(E_R(k), (k+2)s)`: core `k+1` has index `k+1`, and `G_{k+1}` has left end
    exactly `E_R(k)`.
  - `(ks + b, (k+1)s)`: Pin on core `k+1`, with `P_k^+ < ks + d`.
  - `(max((k-1)s + b, P_k^+), ks + b)`: Pin on core `k`.
- Rows `[E_L(r), E_R(r)]` come from W5 with an unbroken chain.
- R-mode is the same table with `iota = delta0 = 0`. There the abutting sets are
  full pieces: `C_{k-1}` when `kappa ≥ k`, `C_{k+1}` when `kappa ≤ k`, and the
  column-`k` probe pieces on the other side of `b`.
- `A_j` contains `ks + a` with `a ∈ T_j`. This point lies strictly inside the
  component: `E_L(k) < ks + d` and `E_R(k) > (k+1)s`, and `a` lies on the correct
  side of `b`. So `A_j ⊂ [X_L, X_R]`.
- My `xa_check.py` encodes these tables independently. The PAIR-WITNESS control
  (§5) reproduces Team A's `|A ∩ X_4|` values exactly: `47563/6728000` and
  `122579/134560000`.

### 3.7 Rows (each: packing in the class ⇒ row), written by me in `xa_check.build`

- **cont, fat.** From the chord superlevel set
  `A_j = (x - f/2, x + f/2)`, `f = w - gamma(w^2 - 1)`, via
  `{chord > z}` of length `w - z(w^2 - 1)`, valid for `0 <= z < 1` since then
  `z·K <= a` (i.e. `z·c <= 1`); here `z = gamma`.
- **Side disjunction** `np | ∃m (pe ∧ pw_lo ∧ pw_hi)`:
  - A strict poke has `p <= (w - f)/2 = gamma·K < min(a, c)`, because
    `gamma·c < 1` and `gamma·a < 1`.
  - So the end line crosses exactly the two edges at the extreme vertex, and the
    chord has length `p/K`.
  - The limit chord lies in a closed window `H_m`. That is `n_lo·((X_L, m) - z) >= 1/2`
    and `n_hi·((X_L, m + gamma) - z) >= 1/2`, with outward normals from my
    table in `Tilt.normals`.
  - The same holds for R, B and T.
- **psum.** Near a shared end, both chords lie on full lines, so
  `p_1/K_1 + p_2/K_2 <= gamma`; multiply by `K_1·K_2`. A non-positive poke makes
  its own term `<= 0`, and fat gives `p_j <= gamma K_j`.
- **sat.** The 8 separating-axis options, non-strict (contact allowed). SAT for
  closed convex polygons with disjoint interiors: `0 ∉ int(P - Q) = int P - Q`.
  A facet normal of `P - Q` is an edge normal of `P` or `Q`.
- **Exact rational geometry tests** (`xa_geom_test.py`, seeded, 8,400 checks, 0
  failures):
  - the normal table;
  - `chord(x_c ± f/2) = gamma` exactly;
  - poke endpoints on the tabulated edge lines, chord `= p/K`;
  - SAT half-widths;
  - the core lemma at tilt `<= 1/64`.

### 3.8 Certificate semantics and coverage

**Leaf check.** A leaf with `y >= 0` over rows active on its branch (always-rows,
plus the rows of the options chosen on its path) proves infeasibility if
`min over delta in box of sum_i (sum_k y_k C_ki) delta_i > (sum_k y_k rhs_k).hi`.
The coefficients are exact interval enclosures over the tilt box:
- `c`, `a` are monotone on `[0, 1]`;
- `w` is unimodal, and I use the exact test `(m+1)^2 <= 2`;
- `f` is decreasing in `w`, and `K = (w^2 - 1)/2`.

**Branches.** Every split must list all options of a disjunction that exists in
the model: 8 for sat, and `np, m0..m4` for a non-wall side. The variable box
comes from fat with `f >= f_lo`.

**Empty box.** An empty variable box is a proof by the fat rows alone.

**Coverage.** Exact fine-grid marking of `[0, MMAX]^2` for each of the 4 ordered
sign pairs, with mirror images for the 32 same-component classes. The grid unit
is the smallest box width, and all box ends are checked to be multiples of it.

**Symmetry.** Relabelling `Q_1 ↔ Q_2` preserves each same-component class,
including the shared `b`.

**SC1 interface.** A leaf box with `f_{1,lo} + f_{2,lo} > D` forces `F > D`,
which contradicts SC1. SC1's statement (`SAME_CELL.tex` `thm:samecell`) uses the
same `f`, `D`, `V`, `s` and `1/64`.

## 4. Exact replays with my own kernel (imports nothing from Team A)

### 4.1 X-mode, committed certificates (`certs/` at `c6f8e6f`)

`python xa_check.py <review>/teams/team-a/runs/20260923-01/joint-x-decide/certs --mode X --procs 8 --out xa_X.json`

Result: **XA-CHECK PASS**.
- 36/36 classes, 20,844 leaf pairs: 20,716 Farkas and 128 empty (32 in each SW `r`).
- 755,924 Farkas leaves, all with exact positive slack.
- Coverage is exact in every class; the maximum leaf depth is 3.
- The sha256 of all 36 committed `.gz` files (recorded in `xa_X.json`) equal the
  per-file hashes in the TeX hash appendix: 36/36, 0 mismatches.
- Runtime 46 s. Log: `logs/xa_X.log`.

### 4.2 R-mode, regenerated

Team A's `certs_R/` is local-only (`LARGE_CERT_MANIFEST.json`), so I regenerated
it with the committed `jx_tile.py` / `jx_lp.py` at `c6f8e6f`. The run was
read-only on the review tree (`PYTHONDONTWRITEBYTECODE=1`; git status clean):

`jx_tile.py --classes all --mode R --noF --N 8 --depth 6 --procs 8 --out <this dir>/regen_R`

I then verified the result with my kernel:

`python xa_check.py regen_R --mode R --sc1 --procs 8 --out xa_R.json`

Result: **XA-CHECK PASS** (log `logs/xa_R.log`; the regeneration took 17 min 49 s).
- 36/36 classes, 61,278 leaf pairs:
  - 60,230 Farkas-certified;
  - 128 empty boxes;
  - 920 SC1 leaf pairs, 230 each in C1c `r = 1, 2` and C2c `r = 1, 2`, each with
    `f_{1,lo} + f_{2,lo} > D` exactly.
- 2,494,612 Farkas leaves, with exact positive slack; coverage is exact.
- The per-class counts (Farkas leaves, infeasible, empty, sc1) equal, in all 36
  classes, those recorded by Team A's adversary for Team A's local `certs_R`
  (`xaudit-joint-x-decide/ax_verify_R.json`, `c6f8e6f`). So the regenerated set is
  count-identical to the unpublished one.
- The regenerated files are kept local; `.gitignore` excludes them (37 MB).
- `regen_R_hashes.json` records per-file sha256 values:
  - the `.gz` hashes contain the timing field `secs`, so they are not reproducible
    byte for byte;
  - the canonical digests use Team A's `jx_verify.py` convention. That convention
    reproduces all 36 `sha256_canonical` values of the committed `certs/verify_X.json`.
  - Team A can therefore compare its local `certs_R` directly.

**Informational replay** of the committed `certs_alt/` (scale `s' = 12303/12500`,
JX-SPRIME):
- XA-CHECK PASS, with 756,004 Farkas leaves and 128 empty boxes (`logs/xa_alt.log`).
- This used my component table with `iota'` and `delta0'`. The `s'` typing itself
  (Prop G') was only spot-checked by hand.

### 4.3 Tamper and controls

- **`xa_tamper.py`: 15/15 as expected.** The kernel rejects each of these:
  - a halved or negated multiplier;
  - a dropped child;
  - swapped sat children;
  - a row from an unchosen option;
  - the wrong class (C2c or `r = 0`);
  - a certificate reused on a widened tilt box;
  - status `open` without `--sc1`;
  - an unknown disjunction;
  - a split on a wall side.

  It also rejects X-mode certificates checked with R-mode rows (176/200 rejected).
  Genuine records are accepted.
- **`xa_controls.py`:**
  - K1: E1 at U (legacy 60-digit data) has 10 squares with tilt `<= 1/64` and 7
    above, so it is **outside** the class. Team B's exact E1-at-V packing likewise
    has 10 + 7.
  - K2: PAIR-WITNESS (SW, `r = 3`, `b = (s+d)/2`) violates, among my R-mode rows,
    only `psum:B` (excess `3734787/24389000`). All its disjunctions are
    satisfiable. In X-mode it violates fat and psum. This matches Team A's reports
    independently.

## 5. Negative control (mandatory)

- E1 is an actual packing at `U < V` with ten near-axis squares, so it is not in
  `F15`. Nothing in Route I or in the TeX claims more than the class.
- E1-at-V: same count, also outside.
- No exclusion stated here contains E1 or any rotation or reflection of it: those
  preserve tilts, so the count stays 10.

## 6. The closure write-up (`FIFTEEN_CORE_CLOSURE.tex`, `7bac6d4` = `3952f75`)

- **Theorem.** `thm:main` states exactly what Route I proves:
  - `L <= V`, reduced to `V`;
  - at least 15 squares with tilt `<= 1/64` rad;
  - closed squares with disjoint interiors, contact allowed;
  - the equivalence "at least three tilts `> 1/64`".
- **Scope** (§12): no bound for `s_17`, nothing for `L > V`, G is open. This is
  correct.
- **Route I section** (§7): the class list, component table, rows, counts, depths
  and replay commands match what I re-derived and replayed.
- **Remark rem:reduction** is correct.
- **Documentation defects** (none load-bearing):
  - **D1, new.** The committed TeX does **not compile**. At line 184 the optional
    argument `[lem:gaps, with the master's repair $E\subset[0,L]$]` closes at the
    inner `]`, and pdflatex (MiKTeX 25.12) stops with "Extra }, or forgotten $".
    - Exact repair: `{$E\subset[0,L]$}`.
    - With only that change it compiles cleanly: 0 errors and 0 undefined
      references after 3 passes (built in `%TEMP%`), leaving only overfull-hbox
      warnings.
    - Line 38 says no TeX engine was available.
  - **D2.** The four text repairs T1–T4 found by Team A's own
    `xaudit-closure-writeup` (`7bac6d4`) are **not applied** in the committed TeX.
    Its sha256 equals the version they pinned. The false C2 sentence ("chord
    lengths ... vary continuously") therefore still appears at lines 93–94 and in
    the Prop. R sketch (line 276). Route I needs continuity only at strict pokes,
    where it holds (§3.3).
  - **D3.** `closure-writeup/claim.json` at `3952f75` still has
    `independent_audit.status = "pending"` and `producer_commit: null`, although
    the adversary report exists at `7bac6d4`. This is bookkeeping.
  - **D4.** The status paragraph says the routes were produced "with separate
    code". Routes I and II share the run-01 simplex and tilt ancestry, which §10.4
    itself discloses. Suggested wording: "with separate producers and non-author
    verifiers".

## 7. Findings and objections

- **F1 (scope, positive).** Route I-X depends on STRUCT only through W1–W5, Pin
  and X-lines. All of them are elementary consequences of TKPG plus SAT, and I
  re-derived them (§3.5).
  - So the fifteen-core exclusion has a proof that uses **neither SC1 nor the
    candidate parts of STRUCT** (X(5), K, G).
  - That proof is: TKPG + TA1(a,b) + R1/R3 + T1/boundary + W1–W5, with the X-mode
    certificates, which are committed and replayed here by a fourth independent
    kernel.
  - If master accepts W1–W5, the TeX's robustness statement "if SC1 fails, only
    I-X survives, and I-X is CONDITIONAL on STRUCT" can be sharpened to "... I-X,
    which needs only W1–W5 of STRUCT".
- **F2 (provenance).** The unconditional R-mode no longer depends on local-only
  files. Anyone can regenerate the certificates from committed scripts and verify
  them with a non-author kernel (§4.2).
- **No load-bearing objection.** No counterexample, no invalid row, no coverage
  hole and no quantifier or direction error was found in Route I.

## 8. Verdicts

- **TEAM-A-R02-JX (Route I, X-mode): SOUND.** It rests on TKPG, TA1(a)(b), R1/R3,
  T1 and boundary columns, and W1–W5, all re-derived here. Its certificates were
  replayed in full by my kernel.
  - Team A labels it CONDITIONAL on STRUCT. I recommend narrowing that condition
    to W1–W5 (F1). Master decides.
- **TEAM-A-R02-JX-R (Route I, R-mode): SOUND.** It rests on TKPG, TA1(a)(b), R1/R3, T1 and boundary columns, plus SC1
  for 920 leaf pairs that lie wholly in `F > D`.
  - The certificates were regenerated from committed scripts and verified in full
    by my kernel.
  - SC1 itself is inherited-audited and was not re-audited here (§9).
- **TEAM-A-R02-FIFTEEN (the statement): SOUND on the Route I evidence.** No
  change to the statement, domain, V, 1/64 or boundary conventions is needed.
- **`FIFTEEN_CORE_CLOSURE.tex` (the document): SOUND-WITH-REPAIR.** The repairs
  are documentary only: D1 (brace fix so the file compiles), D2 (apply Team A's
  T1–T4) and D3/D4 (bookkeeping and wording).
  - Routes II and III were **not** audited by me. Their certificates were not
    replayed, and their lemmas (Theorem J; Theorem A, Lemma 6*/7, AH1, CF1, and
    the B0/B1 kill tests) were not re-derived. My verdict on the synthesis does
    not depend on them.
- **E1 negative control: SOUND** (outside the class).

## 9. Not replayed / remaining gap

- **SC1** was not re-audited: its 16,120-leaf certificate was not replayed by me.
  It is used by I-R only, on 920 leaf pairs. I-X does not use it.
- **Team A's own local `certs_R` files** (manifest hashes) were not compared byte
  for byte: they are not in Git. I replaced them by a fresh regeneration and
  compared counts.
- **Routes II and III** were not audited. See §8. `certs_alt` was replayed for
  information only.
- **The research obligation.** The fifteen-core class is only the count slice
  `k(1/64) <= 2`. G is unresolved, and the recorded bound stays 4.5625. Regimes
  R-B..R-E remain, and R-E contains E1.

## 10. Replay commands (from this directory; Python 3.12 stdlib; never `-O`)

`<review>` is a checkout of Team A commit `3952f75`.

```
python xa_check.py <review>/teams/team-a/runs/20260923-01/joint-x-decide/certs --mode X --procs 8 --out xa_X.json   # XA-CHECK PASS, 755924 Farkas
PYTHONDONTWRITEBYTECODE=1 python <review>/teams/team-a/runs/20260923-01/joint-x-decide/jx_tile.py --classes all --mode R --noF --N 8 --depth 6 --procs 8 --out <abs path>/regen_R
python xa_check.py regen_R --mode R --sc1 --procs 8 --out xa_R.json                  # XA-CHECK PASS, 2494612 Farkas, 920 sc1
python xa_check.py <review>/teams/team-a/runs/20260923-01/joint-x-decide/certs_alt --mode X --scale 12303/12500 --procs 8 --out xa_alt.json   # PASS, 756004
python xa_tamper.py <review>/teams/team-a/runs/20260923-01/joint-x-decide/certs     # TAMPER PASS
python xa_geom_test.py 400                                                         # GEOM PASS
python xa_controls.py <review>                                                     # K1 True, K2 True
```
