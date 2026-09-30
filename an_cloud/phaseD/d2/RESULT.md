# RESULT d2-e1-region (final, 30 Sep 2026, 09:50 CEST)

Label d2-e1-region. Dir /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/D/d2-e1-region. No ALERT: no packing
below U was found or computed. Wall clock 06:26–09:50. CPU about 2.3 CPU-h of the 3 CPU-h cap, all at nice 15, one heavy
process at a time. German note for the cloud: D2_E1_REGION_FUER_CLOUD.md.

## Gate report
D2: repairs done=YES (a3a: empty batch → exit 2; g10_contain_exact: asserts on 17 squares, x0,y0 ≥ 0, assign and
L_min ≤ Kleddamag; leaf_ext: hard rule, full-period split rule, empty verify/produce → exit 2; Kleddamag L_min declared
in 3 READMEs; tests 31/31, a3a 513/513, c3 pos 14/14 + NC 24/24) |
E1 local tree closed?=NO (one D4 image in root_e1p; E1 path of 98 cuts ends in a SEMI PASS cell; 20/98 siblings close
directly, 36/98 with the free squares in slot boxes; two sibling subtrees of the slot variant closed and certified,
309 and 153 nodes) |
nodes/CPU=2.5 CPU-s per node; slot part ≈ 2·10⁵ nodes ≈ 150 CPU-h per E1 image (VERMUTUNG, range 30–700); at least
×30 with the free squares at full range |
gaps=no unclosed cell at the resolution floor, but two cost gaps: G1 free squares and struts, G2 angle slabs of tilted
squares at 1.95–4.5°, which need the other angles within ±0.5° |
exact checks=SEMI 8/8, g10 8/8, Lemma C 8/8, empty 8/8 with NCs; plus all 232 leaves of the two complete subtrees |
parameters=r = 17/500 with exact target cuts; ladder E1 ± 0.05, then the target; positions before angles; no g10 or LP
on E1-containing nodes; keep free squares in the g10 chain when admissible and the box ≤ 0.3; free splits only when the
core is ≤ 0.07/4°, full-period classes sign-split first; prove the slot theorem (G1) and extend SEMI in angle (G2)
before running at scale.

## Summary

### Part 1: repairs
The rv-leaves findings are applied to copies under `repairs/`; diffs are in `repairs/DIFFS/`.

- **a3a:**
  - `--batch` on a run with 0 residual leaves is now an INPUT ERROR (exit 2) that reports the status counts.
  - `bnb2_adapter` has `status_counts`.
- **g10_contain_exact.py** (B2 and c3 vendor copies):
  - the node must hold exactly 17 squares;
  - every class has x0, y0 ≥ 0;
  - an optional injective `assign` names the dropped classes;
  - 0 < L_min ≤ 466001/100000;
  - a structural failure exits with 2.
- **leaf_ext.py:**
  - `g10_hard_rule`: every piece needs check_chain exit 0 AND containment exit 0 with paths A and B;
  - the `C3_HOOK_VERIFY=0` bypass is removed;
  - containment runs on the full piece node plus `assign`;
  - `full_period_split` and `g10_split_hint`: a class with window > 3/2 rad is sign-split, and B2's "no sign split at
    k0 = 0" does not apply to it;
  - `verify` and `produce` exit with 2 when they find nothing;
  - `cert/` is created when missing.
- **READMEs:** the a3a README, B2_FUER_CLOUD and README_ADAPTER now declare the Kleddamag L_min dependency.
- **Tests (VERIFIZIERT-EXAKT):** 31/31 new tests with NCs, a3a 513/513, c3 14/14 + 24/24 (500 CPU-s).

### Part 2: E1 region
- **Setup.** Exactly one D4 image of E1 (id) lies in c1's `root_e1p`. The free squares are 2 (cBL), 4 and 13 (int)
  and 9 (sB).
- **Root B0.** Core at E1 ± 0.1 / ± 3°; free squares at their full root-class ranges.
- **Path.** The E1-centred ladder (±0.05, then the exact SEMI-target boundaries, positions first) reaches the SEMI cell
  after 98 cuts; the SEMI cell passes.
- **Siblings.**
  - 20 of the 98 close directly (2 empty, 4 Lemma C, 14 g10 with the free squares dropped).
  - 36 close when the free squares are localised at E1 ± 0.05/±3° (the "slot" part).
  - Capped DFS on 16 open slot siblings: 0/16 closed within 40 nodes.
- **Complete subtrees.** s53 (309 nodes) and s86 (153 nodes) closed completely and certified by `verify_tree.py`:
  replayed split by split, all leaves exact.
- **Knuth dives.** 10 siblings, 2–6 dives each. Calibrated by the two complete subtrees (Knuth low by ×2–3).
- **Estimate (VERMUTUNG).** ≈ 2·10⁵ nodes ≈ 150 CPU-h per E1 image for the slot part: tilted angle slabs ~70 %, the
  ±0.05 level ~25 %.
- **Without slots.** The same sibling costs ×28 (s53). Strut slabs (s63: 1 node with slots) do not close within 60
  nodes, and 53 of those remain open.

### Gaps
Both are cost gaps; no cell was left unclosed at the resolution floor.

- **G1: free squares and struts.**
  - Lemma C leaves 16, 1097, 1097 and 575 cells (0.1 / 6°) for squares 2, 4, 13 and 9.
  - g10 needs the struts 4 (for 8 and 16), 13 (for 3 and 12) and 2/9 (for 6) near their slots.
  - Slot boxes of ±0.1/±6° still close 7/16 of the direct slot closures; ±0.15/±8° closes 6/16.
- **G2: tilted angle slabs.**
  - Squares 8 and 5 rotated by 1.95–4.5° fail with the others at SEMI-target width; square 8 closes from 5.5°.
  - They close when all other angles are within ±0.5°.

## Milestones
1. Part 1 repairs with tests and diff list: reached.
2. E1 geometry, one D4 image in the root, B0 built: reached.
3. Node order and E1-centred split rule implemented (d2tree.py): reached.
4. E1 path census (98 cuts, SEMI cell, sibling closures): reached.
5. Subtree measurements (capped DFS, Knuth dives, two complete certified subtrees): reached.
6. Whole E1 box closed: NOT reached (estimated about 150 CPU-h for the slot part alone; G1 blocks the rest).
7. Exact checks of 5–10 leaves per type with NCs: reached (8 per type).
8. German note D2_E1_REGION_FUER_CLOUD.md: reached.

## Key numbers
- Path: 98 cuts (40 at ±0.05, 40 at the position targets, 18 at the angle targets).
- Sibling closures: direct 20/98; with slot free squares 36/98.
- Complete certified subtrees: s53 309 nodes / 155 leaves / depth 12 / 756 CPU-s; s86 153 / 77 / 20 / 360 CPU-s.
- Knuth, internal nodes: s5 846; s53 74 (true 154); s86 28 (true 76); s88 410; s89 3116; s90 10652 (6 dives); s92 ≥ 4098;
  s96 1195; s53 with the free squares at full range 2047.
- Cost per node: 2.5 CPU-s. Estimated slot part: 150 CPU-h per E1 image (range 30–700).
- Lemma C survivors (0.1 / 6° cells) with the core at target width: 16, 1097, 1097 and 575 (squares 2, 4, 13, 9).
- Angle-slab bound for square 8 with the others at target width: 4.6668–4.6711 up to 4.5°, 4.687 at 5.5°;
  U_hi = 4.67553.
- Exact checks: 32/32 sampled leaves, plus 232/232 leaves of the complete subtrees.

## Files
- **Note:** D2_E1_REGION_FUER_CLOUD.md (German).
- **Repairs:** repairs/ (a3a/, b2/, c3/, tests/test_repairs.py, DIFFS/).
- **Code:** code/ (e1geo, d2lib, d2tree, census, sibdfs, verify_leaves, verify_tree, exp1–4, slotsize, freecells,
  holes, contacts, fam_walk).
- **Tools:** ext/ (checker copies; g10 producer with `--drop`).
- **Runs:** runs/ (census, sibdfs_*, dives_*, full_slot, verify, semi_leaves, empty_leaves, slotsize, exp1–3).
- **Logs:** logs/.
