<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_707fb998-cb5). -->

# Result — adversary-admit

## Summary

# adversary-admit: non-author audit of TEAM-A-R02-ADMIT (admit_indep.py) at 8cff644

(The harness refused a REPORT.md write, so per the run rules this file is REPORT.txt.)

- Claim ID / family: TEAM-A-R02-ADMIT, exact admission of rational packings (construction-track tooling). Items 1-4 of BRIEF.md.
- Producer and immutable base: Team A worker `admission-audit`, commit `8cff644`, directory `teams/team-a/runs/20260923-03/admission-audit/`. `admit_indep.py` sha256 `004215ae53fb1ee41023ba2277fece9e8053306c8a23d7dc8243692ed49f3848`. The working tree equals 8cff644 (`git diff 8cff644 -- <dir>` is empty). The auditor authored none of the object.
- Status: audit COMPLETE.
  - Item 1 (geometry): SOUND.
  - Item 2 (guards and exit codes): REPAIRABLE. There are four findings, R-A to R-D, each with a repair. None of them can produce a false PASS.
  - Item 3 (Sturm comparator and pinning): SOUND.
  - Item 4 (own mutation suite): SOUND, with 0 disagreements.
- Domain: exact rational inputs in the master CANDIDATE_FORMAT. Squares are `a + R_theta [-1/2,1/2]^2` with unrestricted rotations. The container `[0,L]^2` is closed. Interiors must be disjoint; boundary contact is allowed. There is no tolerance and no sampling. Nothing here concerns lower bounds, G, or algebraic (non-rational) candidates.
- Dependencies: none for the geometry and the comparator. Reading U as E1's side uses E1 (inherited-exact). No use is made of RP3/RP4, MP6/MP7, CM9, WP147, RC1, the admission prototype, TEAM-A-R01-STRUCT, RP4O1 or the fifteen-core closure.
- Code-use disclosure:
  - `admit_indep.py` was copied verbatim with `git show 8cff644:...` into `object_copy/`. It was run and imported only as the object under test.
  - Every verdict is judged by `bf_indep.py` and by the derivations below. `bf_indep.py` is auditor-written and imports nothing from the object. It uses a different method: vertex containment, the area of the closed intersection computed as the hull of the candidate points, and a Descartes-rule comparator.
  - The author's 75 controls were read in place, never modified.
  - Not run: the author's `replay.sh` (it writes into the author's directory) and the master prototype.

## Verdicts

| # | Item | Verdict |
|---|---|---|
| 1 | Vertices, containment, separating axes with boundary equality, all 136 pairs x 4 normals x both orders; decision path read line by line | SOUND |
| 2 | Guards and exit codes; attempts at a false PASS | REPAIRABLE: R-A (a valid big-digit input gets exit 2), plus the wording and presentation items R-B, R-C, R-D. No false 0 was found. |
| 3 | Sturm isolation, below/inside/above the bracket, zero signs in the chain, rational roots of chain elements; pinning of the reference | SOUND (note P-1: the expected `reference_sha256` is not published) |
| 4 | Own mutation corpus against own brute force | SOUND (0 disagreements) |

Overall:
- The load-bearing statement of the claim is SOUND. It says: exit 0 implies an admissible packing of 17 unit squares in `[0,L]^2`; with `--require-improvement`, exit 0 additionally implies `L < U` exactly. It is proved below, and no decision in the tests contradicts it:
  - 11984 pair decisions;
  - 600 17-square configurations;
  - 72 guard cases;
  - 22 own mutation files;
  - 75 author controls;
  - 10516 comparator queries.
- The claim text is REPAIRABLE in two points:
  - "for each violation, an exact witness": only the first 40 violations are printed (R-C);
  - exit 2 "invalid or unsupported input": valid big-digit input can also give exit 2 (R-A).

## Item 1: geometry (own derivation, decision path)

**Setting.** A datum is `(x,y,c,s)` in Q^4 with `c^2+s^2 = 1`. Put `u = (c,s)` and `v = (-s,c)`.
- `R = [[c,-s],[s,c]]` satisfies `R^T R = I` and `det R = 1`, so `R = R_theta` with `theta = atan2(s,c)`.
- The square is `S = a + RQ = {a + alpha u + beta v : |alpha|,|beta| <= 1/2}`.
- Its interior is `{|alpha| < 1/2, |beta| < 1/2}`, because an affine bijection maps the open square onto it.
- `vertices()` (lines 185-190) returns exactly `a + (e u + d v)/2` for `e, d = +-1`, in counter-clockwise order. The map has det 1.

**D1 (projection).** Take `n != 0` and `z = a + alpha u + beta v`.
- `z.n - a.n = alpha (u.n) + beta (v.n)` fills `[-h, h]`, where `h = (|u.n| + |v.n|)/2`. The extremes are attained at vertices.
- For interior `z` the bound is strict, because `u.n` and `v.n` are not both 0 (`u, v` is a basis).
- Code: `half_width`, lines 180-182.

**D2 (containment).** `S` lies in `[0,L]^2` iff all four vertices do (the box is convex and `S` is the hull of its vertices).
- Equivalently `x - w >= 0`, `x + w <= L`, and the same for `y`, where `w = (|c|+|s|)/2`. This is D1 with `n = e1`, since `u.e1 = c` and `v.e1 = -s`.
- Code: `wall_check` computes the support margins (lines 207-209) and the vertex margins (210-212).
- The two margins are identical by D1 (min vertex `x = x - w`), so the consistency branch (line 213) cannot fire.
- A violation requires `m < 0` (line 217). A margin of 0, that is wall contact, is allowed, as PROBLEM.tex requires.
- A wall witness is a vertex outside the box, re-checked on lines 218-226.

**D3 (the only direction a PASS uses).** Let `N = {u_i, v_i, u_j, v_j}` and `g(n) = |(a_j - a_i).n| - h_i(n) - h_j(n)`. Claim: if `g(n) >= 0` for some `n` in `N`, then `int S_i` and `int S_j` are disjoint.
- Proof: suppose `z` lies in both interiors. By D1, strictly, `|(a_j-a_i).n| <= |z.n - a_i.n| + |z.n - a_j.n| < h_i(n) + h_j(n)` for every `n`, so `g < 0` on all of `N`.
- So `g = 0` allows touching but never an interior overlap.
- `g` is symmetric in `i, j`, and so is `N`. One order per unordered pair is therefore enough.
- The code also recomputes `g` from the vertex projections as `max(min B - max A, min A - max B)`, i.e. both orders (line 243). This value is identical to `g` by D1.

**D4 (completeness; decides only exit 1 versus exit 2).** Claim: if `g(n) < 0` on all of `N`, the interiors meet. I re-derived the author's Minkowski argument and it is correct.
- `K = S_i - S_j` has support function `h_K(n) = (a_i - a_j).n + h_i(n) + h_j(n)`.
- A face of a Minkowski sum is the sum of the summands' faces. So every edge normal of `K` lies in `+-N`.
- `g(n) < 0` is equivalent to `h_K(n) > 0` and `h_K(-n) > 0`. Therefore `0` is in `int K`.
- The eps-construction then produces `p = q`, a point in both interiors.
- The printed overlap witness is the vertex average of the exact Sutherland-Hodgman polygon `S_i ∩ S_j`. That polygon has nonempty interior, so this strictly positive convex combination is an interior point. It is re-checked with strict inequalities (lines 193-196 and 287).
- My harness also re-verifies every witness as strictly interior, with independent cross-product code.

**Decision path (lines 443-486).**
1. Parse the input. `InputError` or any exception gives exit 2.
2. `reference_U()` rebuilds and re-verifies the isolation, then compares `L`.
3. `check_geometry` runs 17 wall checks and all 136 pairs `i < j`, each on 4 normals.
4. Any violation gives exit 1.
5. With the flag, `cmp != 'less'` gives exit 1.
6. Otherwise the exit code is 0.

Exit 0 requires an empty `violations` list. That means every margin is `>= 0` (D2) and every pair has best gap `>= 0` (D3). **Hence exit 0 implies an admissible packing in `[0,L]^2`, with all 17 squares and all 136 pairs covered.** There are no `assert` statements, no floats and no tolerance anywhere.

**Tests.** `attack_geometry.py`, seed 20260923:
- 11984 pair decisions, each run in both argument orders. The pairs were built at:
  - exact first contact along random rational directions;
  - exact vertex-vertex contact;
  - vertex-on-edge contact;
  - collinear edge-edge contact, with quarter turns and slides including corner-to-corner;
  - each of the above perturbed by +-1e-30 and +-1e-60;
  - random nearby positions.
- Angles: 16 Pythagorean triples with all sign and swap variants, quarter turns, and random `tan(theta/2) = p/q`.
- Result: 0 mismatches against bf's area test.
- 300 random configurations and 300 near-feasible ones (the grid with +-1e-30 shifts; the V-control with shifts of 1e-5 or 2e-6 and quarter-turn relabels): the exact violation sets agree in every case. 11983 violations were compared, and 65 configurations were feasible.

## Item 2: guards and exit codes

`attack_guards.py` runs 72 adversarial cases, each through the object as a subprocess. Every guard named in the brief behaves as documented.

| Input | Result |
|---|---|
| 16, 18 or 0 squares; 16 squares plus null | 2 |
| JSON floats, `1E0`, `-0.0`, `1e999999`, NaN, -Infinity, `true`, `null`, list or object values | 2 |
| Strings `0.5`, `5e-1`, `+1/2`, `1 /2`, `1/2\n`, `0x1`, `1_0/20`, `""`, `01/2`, `1/02`, `1/0`, `1/-2`, `--1/2`, `-1/-2` | 2 |
| Unicode digits: Arabic-Indic, fullwidth, math-bold via a surrogate pair, a bare Unicode JSON number | 2 |
| Duplicate keys, including a JSON-escaped duplicate `"cos"` and duplicated top-level `L` or `squares` | 2 |
| Unknown per-square keys `X`, `x `, `x\u0000`, a lone surrogate, `theta` | 2 |
| BOM, UTF-16, trailing garbage, two concatenated objects, a 4001-digit part, a 4401-digit JSON int | 2 |
| Missing file, directory, misspelt flag, `--flag=value` | 2 |
| `theta` with the opt-in `--allow-extra-keys` | accepted |
| JSON escape of an ASCII digit (`"1/2"`): the same JSON string | read correctly as 1/2 |
| Non-reduced exact values (`10/2`, `6/10`) | accepted |

**No case produced a false 0, and no infeasible packing produced 0.**

**R-A (exit-code completeness; REPAIRABLE, proved repair).**
- Exact counterexample: `mut/bigdigits/B1100.json`, built by `bigdigits_check.py 1100`. It has 17 squares on a 6/5-spaced grid in `[0,6]^2`, with `tan(theta_k/2) = (k+1)/10^1100`. The largest part has 2201 digits, below the documented 4000-digit bound.
- It is feasible:
  - Proof: `|c|+|s| <= 1 + 2t < 6/5`, so each square lies in a closed axis box of half-width below 3/5. These boxes have disjoint interiors inside `[0,6]^2`.
  - `bf_indep` independently finds 0 wall and 0 pair violations.
- Observed: the object prints status `INTERNAL_ERROR` and exits 2, with `ValueError: Exceeds the limit (4300 digits) for integer string conversion`.
- Cause: Python 3.14 limits int->str conversion to 4300 digits. `check_geometry` calls `str()` on the tightest gap and the minimum margin (lines 322-324), and on witnesses (lines 227, 316, 320), and products of ~2200-digit parts exceed the limit.
- Consequence: a genuinely admissible candidate, possibly an improving one, would receive "unsupported" instead of a verdict. This is never a false PASS.
- Repair: insert `sys.set_int_max_str_digits(0)` after `load_candidate` (`object_copy/admit_indep_repairA.py`; a one-line diff, checked by `ref_pin_check.py`).
- Proof that the repair changes no decision:
  - the setting affects only int<->str conversion, and no decision reads a string;
  - the parse-time limits (4300-digit JSON ints, `MAX_DIGITS`) are untouched, because the call comes after parsing.
- Checks:
  - B1100 now exits 0 (FEASIBLE), and B1900 (3801 digits) also exits 0;
  - on 194 runs (my 22 mutations plus the author's 75 controls, both modes), the object and the repair give identical exit codes.
- Runtime grows quickly with digit size (B1100 ~16 s, B1900 ~34 s). This is not a correctness issue.

**R-B (documentation).**
- The docstring says "malformed/deeply nested JSON are rejected".
- On Python 3.14.6, `json.loads` accepts nesting to depth 1e5 and raises RecursionError only near 3e5.
- G50: a valid grid plus a top-level `note` nested 50000 deep gives exit 0 (FEASIBLE).
- This is geometrically correct: the key is ignored, and nested values in required fields fail the type checks.
- Repair: correct the docstring, or add an explicit depth limit.

**R-C (claim and docstring wording).**
- Line 478 prints only `violations[:40]`, while `violation_count` gives the total. The docstring says "every violation is listed", and `claim.json` says "for each violation, an exact witness".
- Counterexample: the author's own V13 has `violation_count` 136, of which 40 are listed.
- Repair: drop `[:40]`, or reword to "the first 40, and the count".
- Not load-bearing: one witness suffices to justify exit 1.

**R-D (presentation).**
- When the packing is infeasible and `L < U`, the output still contains `"strictly_below_reference": true`. Example M17: status VIOLATION, feasible false.
- A consumer that reads only that field could misreport an improvement.
- Repair: add `"improvement": feasible and cmp == "less"`, or omit the field on a violation.
- Not load-bearing: the exit code and status are correct.

## Item 3: Sturm comparator against U; pinning

**Derivation.**
- The chain is `p0 = p`, `p1 = p'`, `p_{k+1} = -lambda_k rem(p_{k-1}, p_k)` with `lambda_k > 0`. In `_primitive_positive`, lines 337-346, the scale is the lcm of the denominators over a gcd; both are > 0, so signs are unchanged.
- Hence `p_{k-1} = q_k p_k - p_{k+1}/lambda_k`.
- The last element is `gcd(p, p')` up to a unit. Line 407 requires it to be constant, so `p` is square-free and every root is simple.
- Zero signs in the chain:
  - Suppose `p(x) != 0` and `p_k(x) = 0` with `0 < k < m`. Then `p_{k-1}(x) = -p_{k+1}(x)/lambda_k`.
  - Both values are nonzero. Otherwise the recurrence would make every chain element vanish at `x`, including the nonzero constant.
  - So exactly one sign change occurs across positions `k-1, k, k+1`, whatever sign `p_k(x)` is given. Deleting zeros (line 389) is therefore correct.
- Sturm's theorem: for `p(a) p(b) != 0`, the number of distinct roots in `(a,b)` is `V(a) - V(b)`.
- `sign_at` evaluates the sign of `b^n p(a/b) = sum c_k a^k b^(n-k)` with `b > 0`, exactly.
- The reference is checked at every construction: `V(lo) - V(hi) = 1`, `p(lo) p(hi) < 0`, and the last chain element is constant.
- `compare`:
  - `x <= lo` gives 'less' (because `U > lo`);
  - `x >= hi` gives 'greater';
  - `p(x) = 0` gives 'equal', which is not an improvement;
  - otherwise the root lies in `(lo, x)` iff `V(lo) - V(x) = 1` iff `sgn p(x) != sgn p(lo)`. Both tests must agree, or the program exits 2.
- The comparator is correct.

**Independent checks (no Sturm), `ref_pin_check.py`, 14 PASS.**
- `PL_DESC` equals the archive `PL_c`, parsed with `ast` from `root_exact3.py` (sha256 e09308b6..., not executed). It also equals the master `reference_U.json`.
- The bracket equals the archive's `[46755/10000, 46756/10000]`, and `U_HI = V`.
- Descartes' rule after the map `x = (lo + hi*y)/(1+y)` shows exactly one sign variation. So there is exactly one root in `(lo,hi)`, and it is simple. The signs are `p(lo) < 0 < p(hi)`.
- Rational-root enumeration over the denominators 1, 5, 25, 191, 955 and 4775 finds no rational root in the bracket. So 'equal' can never occur for a rational `L`.
- The archived 60-digit E1 side lies within 1e-55 of U. This is a numerical identification; the E1 link itself is inherited.

**`attack_sturm.py`, seed 20260923, 0 findings.**
- Part U: 1569 comparisons against the Descartes comparator, 0 mismatches. The points were:
  - both bracket ends, and `lo, hi +- 10^-k` for `k <= 80`;
  - 220 bisection steps of U, both sides;
  - 300 random 60-digit rationals across the bracket;
  - 200 random 300-digit and 40 random 3000-digit rationals inside a `2^-220` interval around U;
  - the E1 side `+- 10^-k`, and far-away and negative values.
- Part T: 2400 toy brackets, built from random integer polynomials and from polynomials with rational critical points (so `p'` vanishes at rational points):
  - 836 accepted, and every one was independently confirmed by Descartes plus exact bisection to contain exactly one root;
  - 1544 correctly rejected;
  - 20 conservative "not square-free" refusals. These are safe: they give exit 2 and never apply to U, whose chain ends in a constant;
  - 0 false isolations and 0 false rejections;
  - 8947 queries, 0 mismatches. 1109 of them sit at exact rational roots of chain elements `p_k` (`k >= 1`), which were also used as bracket ends.

**Pinning.**
- The coefficients and the bracket are embedded in the program (lines 58-64).
- The CLI exposes no reference override. `run(reference=...)` can be reached only by importing the module.
- Isolation is re-verified on every run.
- The output prints `checker_sha256`, a self-hash that should equal the documented 004215ae..., and `reference_sha256`.
- Swapping the polynomial therefore requires editing the file, which changes the checker hash.
- P-1 (non-load-bearing): the expected `reference_sha256 = b33faa18ab3f6d3986869da1fa351c6c37f1d550b5aa1473628286f735ee7a5b` is not published in the author's package. Publishing it would let a consumer check the pin without recomputing.

## Item 4: own mutation corpus

`make_mutations.py` writes 22 files. The expected verdicts come only from `bf_indep`. The object agrees with bf in both modes, on `L` versus U, and on the exact violation sets: 0 disagreements.

| File | Content | Result |
|---|---|---|
| M01 | 5x5 grid with exact contacts | FEASIBLE |
| M02 | M01 with a 1e-30 overlap | overlap (6,7) only |
| M03 | checkerboard with vertex-only contacts | FEASIBLE |
| M04 | M03 with one square pushed 1e-30 diagonally into its vertex neighbour | overlap |
| M05 | M03 with the same push along x only: the edges overlap along a segment, with no area | FEASIBLE |
| M06 | 17 squares at angles 3/5, 5/13, 8/17, 20/29 and signed variants, each at exact first contact, first squares exactly on the wall | FEASIBLE |
| M07 | M06 with a 1e-30 overlap | overlap (2,3) |
| M08 | M06 with a rotated vertex pushed 1e-30 through x = 0 | wall |
| M09 | rotated (8/17,15/17) square touching the right and top walls exactly | FEASIBLE |
| M10 | master control at L = V exactly | FEASIBLE, 'greater' |
| M11 | control with every (c,s) replaced by (-s,c) | FEASIBLE |
| M12 | control mirrored in x | FEASIBLE |
| M13 | control with a square duplicated | overlap (5,9) |
| M14 | control pair (0,10) moved to exact first contact | FEASIBLE |
| M15 | M14 moved 1e-30 beyond contact | overlap (0,10) only |
| M16 | E1 rationalised by me, at L = U + 4.6755e-30 | FEASIBLE, 'greater'; exit 1 under the flag |
| M17 | M16's squares at a rational L in (U - 6.8e-53, U) | 7 walls, 'less', exit 1 |
| M18 | M16's squares at L = 9351/2000 | 7 walls, 'less' |
| M19 | control squares at L just below U | 7 walls, 'less' |
| M20 | control squares at L just above U (within 6.8e-53) | 7 walls, 'greater' |
| M21 | 16 squares | exit 2 |
| M22 | 18 squares | exit 2 |

How M16 was built:
- `tan(theta/2)` rounded to 1e-40;
- centres and L scaled by `1 + 1e-30` about the origin and rounded to 1e-40;
- sha256 898b1c14....

M16 properties:
- It is an exact admissible packing just above U. Min wall margin 5e-31; tightest gap about 1e-30 on pair (0,8).
- It is not reported as an improvement.

`check_author_controls.py` re-judged the author's 75 controls:
- 37 geometric: the bf verdict equals both the author's EXPECTED and the observed exit codes;
- 38 invalid: exit 2;
- 0 disagreements.

**Negative control.** E1 is never excluded. P01 (master V-control), P02 (Team B's exact E1 at V, 49d4f23), P09 (the author's E1 at U + 6.4e-9), M10 and M16 (E1 at U + 4.7e-30) are all FEASIBLE. No relaxation or exclusion is claimed, so the relaxation witnesses are not applicable.

## Reproduction

Run `sh replay.sh` from this directory; it takes about 8 minutes on one core. Expected output:
- `ref_pin_check.py`: ALL PASS;
- `attack_guards.py`: 72 cases, 1 finding (G50 = R-B; its expected code 2 is the strict reading of the docstring);
- `make_mutations.py`: 22 files x 2 modes, 0 disagreements;
- `check_author_controls.py`: 37 + 38, 0 disagreements;
- `attack_geometry.py 20260923 3000 300`: 11984 decisions, 0 mismatches, 0 configuration mismatches;
- `attack_sturm.py 20260923 400`: 0 findings;
- `bigdigits_check.py 1100 --bf`: object exit 2 INTERNAL_ERROR, repair exit 0, bf feasible.

The logs are `*.log`, and sha256 values are in `SHA256SUMS.txt`. Python is 3.14.6 at `/opt/homebrew/bin/python3`, standard library only. All decisions use exact Fraction or integer arithmetic; floats appear only in printed magnitudes.

## Remaining gap

- The repairs R-A to R-D and P-1 are proposals for the author and master. Until they are adopted:
  - the claim's wording about exit 1 ("each violation") and exit 2 ("invalid input") is inaccurate as noted;
  - the exit-0 soundness statement stands as proved.
- The scope is rational candidates only. Algebraic candidates need a separate certificate format.
- No mathematical coverage of G. The bounds 4.5625 <= s_17 <= U are unchanged; no packing below U is known or claimed.
- Master acceptance of TEAM-A-R02-ADMIT is pending.

## Overall

The exit-0 soundness of TEAM-A-R02-ADMIT is SOUND: exit 0 means an admissible 17-square packing in [0,L]^2, and with --require-improvement it also means L < U exactly. This rests on a proof and on 0 disagreements across all tests. No false PASS was found, and no infeasible packing exited 0. The claim as written is REPAIRABLE: R-A (a valid big-digit input exits 2; proved one-line repair), plus the wording and presentation items R-B, R-C, R-D and P-1. Geometry, Sturm and mutation items are SOUND; guards are REPAIRABLE. E1 is never excluded. G is unaffected.

### 1. Geometry: vertices, containment, separating-axis test with boundary equality, all 136 pairs x 4 normals x both orders; decision path read line by line — SOUND

My own derivations D1-D4. A PASS uses only the elementary direction of the separating-axis test: if some normal has gap >= 0, the interiors are disjoint. The proof uses the strict projection bound for interior points. Equality of 0 allows touching only. Containment uses the support margins, which are identical to the vertex margins. The author's Minkowski completeness argument checks out. Exit 0 requires every margin >= 0 and every pair gap >= 0, so exit 0 implies an admissible packing. Against my own area test on the candidate-point hull: 11984 pair decisions (both argument orders; exact contacts and pushes of +-1e-30 and +-1e-60) gave 0 mismatches. 600 17-square configurations gave identical exact violation sets.

Repair / gap: None.

### 2. Guards and exit codes; attempts at a false PASS or at exit 0 on an infeasible packing — REPAIRABLE

72 adversarial cases were run: counts, floats, NaN, booleans, decimals, Unicode digits (Arabic-Indic, fullwidth, surrogate pair), escaped-duplicate keys, unknown keys, BOM, UTF-16, huge numbers, bad flags, missing file. None gave a false 0. R-A: mut/bigdigits/B1100.json is a valid input with 2201-digit parts, under the documented 4000. It is feasible by proof and by brute force, yet exits 2 INTERNAL_ERROR, because Python caps int-to-str at 4300 digits when the output strings are built. R-B: the docstring says deeply nested JSON is rejected, but depth 50000 in an ignored key is accepted; the geometry verdict is correct. R-C: only the first 40 violations are printed, although the claim says each violation is listed (the author's V13 has 136 violations, 40 listed). R-D: strictly_below_reference is still printed as true on infeasible L<U inputs.

Repair / gap: R-A repair: add sys.set_int_max_str_digits(0) after parsing. B1100 and B1900 then exit 0, and 194 runs are unchanged; no decision reads a string. R-B: fix the docstring or add a depth limit. R-C: drop [:40] or reword. R-D: add an improvement field that is feasible AND less. None of these is load-bearing for a PASS.

### 3. Sturm comparator versus U (isolation; values below, inside and above the bracket; zero signs; rational roots of chain elements) and pinning of the reference — SOUND

I re-derived the chain with positive rescaling, the validity of deleting zero signs, the square-free check, and compare(). The embedded polynomial equals the archive PL_c (parsed with ast, sha e09308b6) and master reference_U.json. Descartes' rule shows exactly one simple root in the bracket, and no rational number equals U. Part U: 1569 comparisons against my Descartes comparator, including 3000-digit rationals within 2^-220 of U, with 0 mismatches. Part T: 2400 toy brackets, 8947 queries including 1109 at exact rational roots of chain elements, with 0 mismatches, 0 false isolations and 0 false rejections. The reference is embedded, the CLI has no override, and checker_sha256 is printed.

Repair / gap: P-1, non-load-bearing: publish the expected reference_sha256 b33faa18ab3f6d3986869da1fa351c6c37f1d550b5aa1473628286f735ee7a5b.

### 4. Own mutation suite versus own brute force — SOUND

22 own files, plus the 75 author controls re-judged with my brute force: 0 disagreements. The files cover: 1e-30 overlaps; vertex-only contacts; a 1-D segment overlap with no area; Pythagorean contact chains; rotated vertices on and through walls; L exactly V; symmetry and quarter-turn relabels; duplicate squares; a control pair at exact contact and 1e-30 beyond; 16 and 18 squares. They also include my own exact rationalisation of E1 at L = U + 4.6755e-30, which is FEASIBLE and not an improvement. The same squares at L in (U-6.8e-53, U) and at L = 9351/2000 give 7 wall violations and 'less'. Control squares just below and just above U are infeasible.

Repair / gap: None.

