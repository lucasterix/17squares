# CHANGES: what was copied from g4b, what changed, what is new

Source (read only): `phase2/G/g4b-l3-cantrell` (g4b). All source hashes below equal g4b's `MANIFEST.json`.

## 1. Copied byte-identical (engine and checkers)

| package file | g4b file | SHA-256 (identical) |
|---|---|---|
| code/s42l3bf/far_l3bf.py | code/s42l3bf/far_l3bf.py | c8c577eceb7d58732bb6cf48e91fc9b3fb4d7adee204896a594c421b751ca342 |
| code/s42l3bf/bb_l3bf.py | code/s42l3bf/bb_l3bf.py | 54f87446ff379e73b052f2c7c3634d18afee4dee98b79b178801aab27176a9ed |
| code/s42l3bf/bb_s42_orig.py | code/s42l3bf/bb_s42_orig.py | cba774eda3cf233aab28006cfb48ea38fa3a57ddf6156d207657042e177fedc9 |
| code/s42l3bf/geom.py | code/s42l3bf/geom.py | ff3f4db07ad32c5ec1e15a74eb240154f5777cb4b3690a10d338722610316646 |
| code/s42l3bf/flp.py | code/s42l3bf/flp.py (= S4.2 verbatim) | dc3d138ae1debdb39f31c069e191a7f70c3b3e8cafc29d6c00efa1c67563b819 |
| code/s42l3bf/rig.py | code/s42l3bf/rig.py (= S4.2 verbatim) | 9227b60d4e3b19207d9b8d244c3df41b3fd68e17ae52d8a63ce500fe6bfe0320 |
| code/checker/check_l3_bf_far.cpp | checker/check_l3_bf_far.cpp | 896bf207fe15e88619132da7719d969bacca3f852712cf0b1fce4e9ac4370e0d |
| code/checker/check_l3_bf.cpp | checker/check_l3_bf.cpp | f79a9e41f73b1b46dfed4e601b76cb872e380770e301a5a4fe29e6dabbc5347d |

None of these files contains an absolute path. The engine is run with cwd = `code/s42l3bf`, as in g4b (`cd code/s42l3bf`).

## 2. Copied with changed lines (paths only; logic unchanged)

| file | g4b SHA-256 → package SHA-256 | change |
|---|---|---|
| code/nc_far2.py | 5f44c509… → 63a9958f… | **line 11** `DIR = '/Users/…/g4b-l3-cantrell'` → `DIR = os.environ.get('G4B_DIR') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` |
| code/nc_bf.py | 3c022a7e… → eb3ab39b… | **line 9**, same replacement |
| code/closed.py | e6628aea… → dd32bf7f… | reduced copy: lines 1–2 and **H_C2, H_L3 (g4b lines 5–28) verbatim**; lines 3–4 (`sys.path.insert(0, '/Users/…')`, `from words import *`) replaced by the only name used, `D2R = math.pi / 180` (= g4b `wlib.py` line 15); g4b lines 29–53 (word-LP helpers, `__main__`) removed, because they need scipy and g4b's basin data file. Checked: H_L3 and H_C2 are bitwise equal to g4b's at 20 000 random points. |

`G4B_DIR` must contain `code/` (for `closed.py`) and `runs/` (NC output). `check.sh` points it to `work/check/ncroot`.

## 3. Data (with provenance)

- `data/g4b_l3bf_far_family_ok.jsonl.gz`: g4b `cert/l3bf_far_family_ok.jsonl` (4 697 cells, uncompressed SHA-256 8b4d14dd3ec46d138a33588a28ebe3eb98a469de587147e79e8ec692b3b4193a), gzip -9, mtime 0.
  Used only in `check.sh` for the full-mode run over 4 900 cells; the SHA-256 is checked before use.
- `data/nc6_original_engine_line.jsonl`: first line of g4b `cert/l3_t4950_g3600.jsonl` (original engine, no `variant` field; file SHA-256 c0041843e89e0178…), as `nc_bf.py` NC6 uses it in g4b.
- `cells/valley_203.txt` and `cells/valley_203.md`: the 203 cells and their provenance, including four cross-checks.

## 4. New code (O1, not part of g4b)

- `code/o1lib.py`: cell/part geometry, job names, result classification, resolution plan, certificate composer.
- `code/o1run.py`: adaptive, resumable, parallel runner, with the status command.
- `code/o1check.py`: merge, parallel checker runs, negative controls, `RESULT.json`, `SHA256SUMS`.
- `setup.sh`, `build.sh`, `run.sh`, `check.sh`, `SMOKE_TEST.sh`.

## 5. Decisions and deviations (please review)

1. **Level 2 and level 3 need no checker change: certificate composition.**
   g4b's far checker accepts only 1-degree far roots (`slab "1"`); its local checker accepts only quarter-degree roots × 32 orthants (domain set at compile time).
   A half-degree far root therefore has no checker of its own. Instead, `o1lib.compose_cell` writes every refined cell as one 1-degree far line:
   - the root entry `[0, []]` (split t);
   - `[1, []]` (split g);
   - the half-root trees, lower half first;
   - for quarters: split t, g again, then split `d8, d11, d13, d14, d16` at 0 (the local orthant boxes, orthants 0..31 in pre-order).

   The unchanged far checker re-derives every box by exact midpoint splits: multiples of 1/4 are exact doubles, and 0.5·(−0.1+0.1) = 0.
   So it runs every node test of every part on exactly that part's own boxes.
   An empty certificate list at a split node is the format the primary itself writes for bisector trees.
   Depth: the composite adds at most 9 levels, so the depth stays ≤ 48 + 9 < 60.

   Soundness rests only on the unchanged checker. A wrongly composed tree can only be rejected, never prove a wrong box.
   In a test, swapping two neighbouring half-trees of an easy cell was still accepted (the checker judges each tree on its own box). This is correct behaviour.

   As a cross-check in g4b's native format, `check.sh` also runs the local checker (`check_l3_bf.cpp`, domain via `-D`) on the raw level-3 files.
   If every cell is closed, it additionally runs the far checker in **full mode** on g4b's 4 697 lines plus the 203 composed lines.
2. **Adaptive per half cell.** Level 3 runs only for the half cells that were capped at level 2 (4 quarter cells each), not for all 16 quarters of the cell.
   A root with status `below` (float LP value under the target at a box centre) cannot be repaired by refinement. The cell is then OPEN at once.
   There is no early stop: all jobs of an OPEN cell still run, for complete diagnostics.
3. **Level 3 = local variant**, as the brief asks. g4b's 107–127 CPU-s were measured with `bb_l3bf.py` (P1: 16 quarter pairs × 32 orthants, 1 714 s; M1: 127 s).
   Observation (FLOAT, VERMUTUNG): per area, the far variant seems about 6× cheaper than the local one near the valley bottom. g4b's far fit predicts ~35 000 nodes per 1° cell at margin 0.0029; M1 extrapolates to ~213 000 for the local variant. This is why L1 and L2 get generous caps.
4. **Node caps.** Rates measured by g4b: far bisector 0.0097–0.0102 CPU-s per node at margin < 0.01; local 0.0095. In this package's smoke test: 0.011–0.012 on the loaded Mac.
   - L1 = 20 000 nodes, about 200 CPU-s.
     - g4b's far roots at margin 0.0063–0.007 needed ≤ 1 215 nodes. The smoke cells at 0.00631 needed 1 233 and 1 411.
     - The power law fitted to g4b's 4 697 far roots (nodes ∝ margin^-4.2) predicts ≤ ~35 000 nodes at the valley bottom and < 20 000 for ~167 of the 203 cells.
     - A failed L1 attempt costs ≤ ~10 % of a cell's level-3 cost (16 × 107–127 s ≈ 1 700–2 030 s).
   - L2 = 10 000 per half root. A half carries about 1/4–1/2 of its parent's nodes. All four halves together cost ≤ 400 s.
   - L3 = 3 000 per orthant root. This is g4b's cap for P1/M1; the maximum observed there was 573 (M1, valley bottom).
   - Model with these caps (FLOAT extrapolation, VERMUTUNG): ≈ 10 CPU-h (fitted law), 29 CPU-h (exponent 5.5), 48 CPU-h (exponent 7).
     - Worst case, every cell to level 3: ≈ 150 CPU-h.
     - For comparison, caps 30 000/15 000 give 8/25/47 CPU-h (worst case 168), and caps 10 000/5 000 give 22/39/54 CPU-h (worst case 132).
5. **nc_bf.py NC1 is domain-specific.** Its fixed target 4.6790 is a false statement only where the FLOAT minimum of H_L3 on the domain is < 4.6790. In g4b this held (near the basin); on higher-margin quarters the checker legitimately accepts it.
   `check.sh` therefore prefers a level-3 quarter with min H_L3 < 4.6789. It always adds **NC1q**: the same checker with target = (FLOAT min H_L3 on the quarter) + 5e-4, the rule of `nc_far2.py`'s NC1, which must be rejected.
   If NC1 does not apply, its outcome is recorded as informational. `nc_bf.py` itself is unchanged.
   The quarter must not have t0 = 51, because `nc_bf.py` NC8 moves a root to t0 = 51.
6. **NC subsets.**
   - `nc_far2.py` (tag `l3bf`, as g4b) gets a small input: the smallest verified cell line of each level (≤ 150 000 tree entries), then more lines up to 4.
   - NC3m's "hard pair" is an OPEN cell if there is one, else the valley cell with the smallest FLOAT margin outside the NC input (g4b: the uncertified valley cell 39:26).
   - `nc_bf.py` runs on one level-3 quarter (32 roots, full mode, checker compiled for exactly that quarter). It is skipped if no level-3 quarter was certified.
7. **Build flags** are g4b's: `-std=c++17 -O2 -ffp-contract=off`, no `-frounding-math`. The checker does not call `fesetround`: it rounds outward with `nextafter` and refuses to run unless the mode is round-to-nearest.
   With Apple clang 21.0.0 (arm64), `build.sh` reproduces g4b's `check_l3_bf_far` **bit for bit** (SHA-256 415d8d8a…), and `check_l3_bf` with default `-D` values too (cdc0547d…, when the output is named `check_l3_bf`).
   The compiler runs inside `build/` with a relative output name, because an absolute `-o` path changes the Mach-O UUID/signature.
8. **Python ≥ 3.12, not 3.11+.** `numpy==2.5.3` has no Python 3.11 wheels (checked with pip's resolver).
   The pinned set resolves from wheels on Linux x86_64/aarch64 (glibc ≥ 2.28) and on macOS arm64/x86_64, for Python 3.12–3.14.
9. The valley list's maximum FLOAT margin is 0.0063074. g4b's RESULT.md rounds it to "≤ 0.0063".
