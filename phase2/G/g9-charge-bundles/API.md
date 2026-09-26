# g9 charge-bundle library: API note for g8 (occupancy layer) and S2.3 / g6 (covering)

Directory: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g9-charge-bundles`

## 1. What a bundle is

A bundle is a D4-closed set of sites with threshold rules and non-negative integer weights, written in the
**Kleddamag certificate format in unit-parent coordinates**:

- container `[0,T]^2` with `L = T` (field `L`);
- unit squares, so `A = "1"`;
- `coordinate_denominator = D = 2*10^15`, sites = D4 images of `point_orbits` (sorted distinct images per orbit, Kleddamag convention);
- `threshold_orbits` carry `sets`, `threshold`, `weight` and optionally `coefficients` or `winning_masks`;
- `budget_units = M`;
- `entries` = the 2048-interval half-angle chain `[a, b, t, B]` with `B = (1 - 1e-11)/gmax`, which is Kleddamag's chain for `A = 1`;
- an extra key `g9` holds metadata (target, tiling, objective, provenance).

The sites and rules come from Kleddamag v1.1.0 (MIT licence, Copyright (c) 2026 Kleddamag and contributors). They are split-transported, meaning each site keeps its distance to the nearest wall. g9 adds lattice point orbits.

Every weight vector gives a valid inequality, so node tests may take the maximum over the whole library. The optimisation (LP) is FLOAT and plays no role in validity.

## 2. Table files (`tables/<label>.json`) — exact integers

Keys:
- `M`: the budget;
- `bundle_sha256`;
- `T`;
- `n<k>` for each computed tiling k in {6, 8, 16}.

The cells are the n x n tiling of `[1/2, T-1/2]^2` (edges `e_k = 1/2 + k (T-1)/n`), with index `k = j*n + i`, where `i` is the x-index and `j` the y-index. This is the same convention as g8's `tile_table.py`.

Each `n<k>` holds:
- `per_interval[I][q]`: exact minimum for interval I (0..2047) and lower-left-quadrant cell q (`q = j*(n/2) + i`, i, j < n/2). By C4 symmetry every other cell equals its quadrant representative.
- `cls[kappa][k]`: signed class tables. The classes are `t00_05, t05_20, t20_34, t34_45` in degrees; they are closed, and a boundary interval belongs to both classes. Use them for a square whose orientation phi mod 90 lies in [0,45] and in class kappa. If phi mod 90 is in (45,90), use the entry of the transposed cell (j,i) with the class of 90 - phi.
- `uns[kappa][k]`: minimum over both signs of the tilt, for when only the unsigned tilt class is known.
- `all[k]`: orientation unknown.
- `classes_computed`: classes not listed carry the trivial value 0.

## 3. Node test

For a node assigning each of the 17 squares a closed cell `Z_P` (distinct cells, since cells have diameter < 1) and optionally an orientation class, the node is **killed** if

    sum_P value(Z_P, class_P)  >  M      (integers, one bundle at a time; take any bundle of the library)

Validity (Proposition in `tex/localized_charge.tex`): for every packing in `[0,T]^2`, the sum is <= M. A kill at target T therefore excludes the node for every side <= T.

For g8's 6x6 occupancy DP (`count_patterns.py --weights`), use `api/g8_weights_<label>.json` = `{"w": all[k] for k = j*6+i, "M": M}`.

## 4. Python access

```python
import json
tb = json.load(open('tables/U_n6_all.json'))['n6']
M, allv, cls = tb['M'], tb['all'], tb['cls']
killed = sum(allv[j*6+i] for (i, j) in pattern) > M
```

To recompute or extend (other cells or boxes), use `src/exact.py` (`ExactCells(des, w, region).cell_mins(row, boxes)`, path A) and `src/pathb_box.py` (path B), with `design.load_bundle_design(path)` and `common.chain()`.
