# RESULT g6-engine-bounds (strand G6: stronger node bounds for the covering)

- label: g6-engine-bounds
- dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds
- attempts: 18:39-21:05 and 22:57-02:30 (both ended by the account usage limit), attempt 4 from 03:53 (27.09.; this file completed by attempt 4)
- base: own copy of the S2.1 engine (base/, hashes in MANIFEST.json); S2.3 not touched (its anchors copied to
  base/profiles23_copy.json)
- proof note: tex/g6_node_bounds.tex (+ .pdf, tectonic ok)
- CPU: 4.62 CPU-h of the 10 CPU-h cap (code/cpu_account.py -> results/cpu_account.json; one heavy process at a time)
- hashes of all code, data, certificates and logs: MANIFEST.json (SHA-256)

## Gate report

reduction on validation trees (33 complete S2.1 trees, n = 5..10; geomean over the 19 trees >= 1e3 nodes; FLOAT):
(f) = literal test 1.00 (provably vacuous, Lemma) | disjunctive chain closure 1.05x | as box tightening f+ 2.98x
(1.52-5.85; CPU 3.23x) | with disjunctive hull cuts (partial LP form of the node-level support-potential lemma) fplus_hc_B 3.20x (CPU 2.89x),
hull cuts alone 1.37x (CPU 0.98x); (g) = support closure 1.001x | essential-contact forcing g+ 1.04x (max 1.27x;
CPU 0.89x); (h) = 1.00x (0 closures on all 33 trees); best combo = f+ with chain-aware probing (fplus_pcs_B) 20.96x
nodes (6.16-170; CPU 6.25x); best CPU = f+ with pair-face probing (fplus_p_B) 9.59x nodes / 7.08x CPU (gated chain
probing fplus_pcsg30_B 13.66x / 6.83x); all gains constant factors (log-log beta 0.93-1.08).
n17 estimates (validated?) = NO: 0 of 12 Knuth runs (E1, Burns, S007 x base, f+, f+p, pcsg30) is in the validated regime
(relvar/N < 0.1 holds for 1 of 60 repeats, 0.096; the other 59 have 0.11-1.00), so no estimate is reported; instead
distribution-free 99.9 % lower confidence bounds (Markov on 5 repeat means): E1 >= 8.2e14 (base) / 2.7e13 (f+) / 1.7e13
(f+p), Burns >= 6.6e12 / 1.2e12 / 3.3e12, S007 >= 1.3e16 / 4.5e13 / 9.1e13 nodes; every measured variant still needs
>= 2.2e11 (Burns) / 1.4e12 (E1) / 8.0e12 (S007) nodes, i.e. >= 13 / 95 / 950 CPU-years at the measured per-node cost,
for ONE fixed-angle profile at one L.  At n = 17 no variant closes a node above depth 11-13; below, f+/f+p/pcsg30 close
30-86 % of base nodes (depth >= 20), and exact sub-instance runs at depth 17 give pooled reductions 13.9x / 82x / 96x
(E1, 50 samples; conservative 8.2x / 43x / 50x) and 9.5x / 54x / 58x (Burns, 20 samples), with a hard core (5/50, 3/20)
that no variant finishes within the caps.  (g+) closes 0.1-0.3 % of n = 17 base nodes, (h) 0 of 25,004.  Closing
thresholds (attempt 4): at depths 6-12 the median node bound of every variant is about 4.0 (gap to U 0.65-0.7; smallest
gap at depth <= 12 in 100 dives: 0.3 E1, 0.4 Burns, 0 S007 (its first closures at depth 11-12)); the median gap drops
below 0.01 only at depth 19-26 (f+, f+p).
per-node ms = validation (median, trees >= 1e3): base 0.240, f+ 0.208, g+ 0.273, h 0.254, f+p 0.345, pcsg30 0.478, pcs
1.05, hc 0.332, f+hc 0.246, f+p+hc 0.396 | n = 17 live dives: base 0.52-0.56, f+ 0.56-0.68, f+p 1.69-1.84, pcsg30 1.85-3.76, pcs about 37 (E1),
(h) +0.04-0.05 per call.

## 1. What was built

| item | file | what it does |
|---|---|---|
| engine | code/engine6.py | Engine6 (decided faces, recorder), Engine6T (tightening loop, DFS with extra state), (f) ChainClosure, (f+) ChainTighten, (g) SupportClosure |
| (g+) | code/support6.py | SupportForce: essential-contact forcing (Cor. 'support test and forcing') |
| probing | code/probe6.py | p (pair-face FBBT probing), pcs/pcsK/pcsgG (chain-aware probing: (f) eliminates faces inside probing) |
| hull cuts | code/hull6.py | hc: facets of conv(union of face-feasible rectangles) as LP rows |
| (h) | code/charge6.py | localised charge table as node test (S8 engine copied unchanged into code/s8_copy; n=17 tables from S2.3 in tables17/) |
| offline instrumentation | code/instrument.py | identical DFS + per-node test bitmask -> exact pruned sizes of pure closures (all 33 trees identical to the stored S2.1 trees) |
| real runs | code/realrun.py | complete DFS per variant + negative control at s+1e-3 |
| n=17 Knuth | code/est17.py, code/est17h.py | live dives (rule failfirst_viol), per-repeat relvar/N, max share; (h) fire statistics |
| n=17 lower bounds | code/lowerbound17.py | distribution-free lower confidence bounds on tree sizes (DKW/Massart and Markov on repeat means) |
| n=17 sub-instances | code/subtree6.py | exact node counts of base vs variant DFS on the SAME n=17 sub-instance (root = a base node at depth d) |
| n=17 control | code/control17.py, code/control17_neg.py | path-following negative control with a genuine packing z0 (Phi-polished S2.3 anchor) |
| checkers | code/check_f.py, code/check_pcs.py, code/ctrl_extra.py | independent LP re-check of chain closures / chain-probing eliminations; (g) controls |
| attempt 4 | code/subtree_cens.py, code/hc_rows.py, code/control17hc.py, code/rootclose17hc.py, code/gap17.py | censoring-aware sub-instance bounds; Section-3 rows; n = 17 path controls and root-closure profiles for the hull-cut variants (copies with separate output files); closing-threshold profile (how far below U the node bounds are, by depth) |

## 2. Proofs (tex/g6_node_bounds.tex; all hypotheses explicit: closed unit squares, contact allowed, interiors disjoint, angles in the fixed normal form (-45,45], S2.1 symmetry rows S1-S3)

- Lemma 'literal test is vacuous' (BEWIESEN): the literal test (f) -- a lower bound of the B1 chain bound over the node box exceeding L -- never
  closes a node: every point of a node box is a family of unit squares in [0,L]^2 and B1 holds for every such family
  (disjointness is not used).  So (f) must use disjointness, i.e. the face disjunction.
- Prop. 'disjunctive chain test' (BEWIESEN): arcs m_p <= u.(c_j - c_i) <= M_p from the decided face or the union of
  box-feasible faces; Bellman-Ford propagation; P_i > Q_i closes; bounds may be pushed into the box (f+).  Remark: this
  contains B1 evaluated on the relations forced at the node.
- Prop. 'node form of the support-potential lemma, and its LP form' (BEWIESEN; added in attempt 4 after g11's news):
  g11's T-iteration (polygon domains, links in any finite symmetric direction set, conic turns, closure at any square)
  stays sound at a node when the link values are replaced by the DISJUNCTIVE values lambda_p(n) = min over box-feasible
  faces of n.Delta on rect_v(p) cap H_k (for decided pairs: the decided face); an empty domain closes the node.  (f+) is
  this iteration with box domains.  Conversely the node LP with ALL facets of conv(union of face-feasible pieces) per
  undecided pair ("full hull LP") is infeasible whenever the iteration empties a domain (5-line proof: an LP point
  satisfies every lambda_p(n) inequality because a linear function has the same minimum on a set and on its hull).
  So the tree lemma adds nothing beyond the full hull LP at a node; "hc" (3 rounds, most violated facet per pair) is a
  partial version of it and is measured in Section 3.
- Prop. 'support at Phi-minimal packings' + Cor. 'support test and forcing' (BEWIESEN), stable-pile normalisation (g): if a packing exists, a minimiser z* of
  Phi = sum(x_i + y_i) over the packings with the same angles and side satisfying S2/S3 exists, can be relabelled to
  satisfy S1, and every square is supported: e = (1,1) lies in the cone of its contact normals (walls, active pair
  faces, virtual normals of active S2/S3 rows).  Only single-square local minimality is used.  Closing a node when
  e is not in the cone of the POSSIBLE contact normals (g), and forcing an essential contact (g+), are sound for the
  set of such minimisers, which is nonempty whenever a packing exists.  Remark: why (g) is weak on fat boxes.
- Prop. 'charge test' (BEWIESEN given S8's verified certificate semantics), (h): sum over squares of the exact cell
  minima of the frozen Kleddamag charge > M closes; valid for every n.  Remark 'why (h) cannot act near the optima': (h) cannot close any node whose box
  contains a configuration of table-charge <= M; near-packings of E1/Burns/S007 at L = U - 1e-4 have 0.577/0.591/0.574 M
  even for point boxes (FLOAT numbers), so (h) is inert exactly where the tree is hard.
- Props 'box as LP bounds', 'pair-face probing', 'disjunctive hull cuts', 'chain-aware probing' (BEWIESEN): node box as LP column bounds (B), pair-face probing (p), disjunctive hull cuts (hc),
  chain-aware probing (pcs, pcsK, pcsgG).
- Props 'DKW lower confidence bound' and 'Markov bound on repeat means' (BEWIESEN, probability statements): distribution-free lower confidence bounds on a tree size from
  Knuth dives: DKW/Massart  T >= int (S_N - eps)_+  (conf. 1-delta), and Markov on R independent repeat means
  T >= min_r mean_r / delta^(-1/R).  No tail assumption; the heavy tails that invalidate the Knuth MEAN do not affect them.

## 3. Validation trees (33 complete S2.1 trees, n = 5..10; FLOAT engine, node counts exact integers of that engine)

Pure closures, measured offline on the identical trees (exact pruned sizes; results/instr_*.json):
(f) disjunctive chain closure geomean 1.054x (trees >= 1e3 nodes; range 1.006-1.109; 1.00-1.64 on all 33);
(f) with grid directions 1.057x; (g) support closure 1.001x (max 1.005x); (f)+(g) 1.055x.
Test cost 0.012 ms (f) / 0.013 ms (g) per evaluated node against 0.240 ms base (medians).

Real runs (complete DFS per variant, same 33 trees; results/real_*.json; table results/table_validation.md).
Geomean node-reduction factor over the 19 trees with >= 1e3 base nodes, range, CPU speedup, median ms/node:

| variant | meaning | reduction | range | CPU speedup | ms/node | n10_e2_v | controls |
|---|---|---|---|---|---|---|---|
| fplus_B | (f) as box tightening (f+) | 2.98 | 1.52-5.85 | 3.23 | 0.208 | 1.94 | 33/33 |
| gplus_B | (g+) essential-contact forcing | 1.04 | 1.00-1.27 | 0.89 | 0.273 | 1.27 | 33/33 |
| h | (h) charge closure | 1.00 | 1.00-1.00 | 0.91 | 0.254 | 1.00 | 33/33 |
| p_B | pair-face probing | 6.92 | 2.06-44.1 | 4.46 | 0.356 | 5.07 | 33/33 |
| fplus_p_B | (f+) + probing | 9.59 | 3.35-61.0 | **7.08** | 0.345 | 6.38 | 33/33 |
| fplus_pcsg30_B | (f+) + chain-aware probing, gated | 13.66 | 3.43-75.9 | 6.83 | 0.478 | 9.88 | 33/33 |
| fplus_pcs3_B | chain-aware probing on pairs with <= 3 faces | 11.74 | 3.98-66.7 | 6.37 | 0.529 | 10.13 | 33/33 |
| fplus_pcs_B | (f+) + full chain-aware probing | **20.96** | 6.16-170 | 6.25 | 1.050 | 18.35 | 33/33 |
| fplus_gplus_pcs3_B | + (g+) | 11.76 | 3.98-66.7 | 5.98 | 0.530 | 10.13 | 33/33 |
| fplus_pcs3_B_h | + (h) | 11.74 | 3.98-66.7 | 6.40 | 0.484 | 10.13 | 33/33 |
| hc_B | disjunctive hull cuts alone (partial LP form of the node-level support-potential lemma; attempt 4) | 1.37 | 1.14-1.82 | 0.98 | 0.332 | 1.82 | 33/33 |
| fplus_hc_B | (f+) + hull cuts (attempt 4) | 3.20 | 1.62-6.03 | 2.89 | 0.246 | 2.57 | 33/33 |
| fplus_p_hc_B | (f+) + probing + hull cuts (attempt 4) | 11.04 | 3.60-63.8 | 6.84 | 0.396 | 8.96 | 33/33 |

(h) closed 0 nodes in all 33 trees (460,945 calls on the largest tree).  Controls: every variant still finds a
verified packing at s+1e-3 on all 33 trees (the (g) variants additionally at s+1e-4 and s+1e-2 on 8 cases, 32/32).
Chain closures re-checked by a separate LP code path: 137/137 confirmed, widened boxes feasible 127/137, open samples
feasible 99/99 (check_f); chain-probing eliminations 120/120 confirmed (check_pcs).
Scaling (log-log fit of variant vs base tree size, 12 trees of the adopted viol rule, 1.8e3-8.3e5 nodes):
beta = 1.08 (f+), 0.99 (p), 1.07 (f+p), 1.01 (pcs3), 0.93 (pcs), 0.99 (g+), 0.96 (hc), 1.05 (f+hc), 1.02 (f+p+hc):
constant factors, no growth with size.

## 4. n = 17 (profiles E1, Burns, S007 of S2.1; L = U - 1e-4)

### 4.1 Negative controls at n = 17 (code/control17.py, logs/control17.log, results/control17.json)
A genuine packing z0 per profile (S2.3 anchor, rotated into S2, Phi-polished by LP with faces re-selected until
stable, relabelled for S1; verify_packing overlap 0; support residual 0 for every square, so z0 is also a legal
witness for (g)/(g+)) is FOLLOWED down the tree of each variant (child = the face z0 satisfies).  9 variants (base,
fplus_B, p_B, fplus_p_B, fplus_pcsg30_B, fplus_pcs_B, gplus_B, fplus_gplus_pcs3_B, fplus_p_hc_B) x {E1, Burns, S007}
x {L_ref+1e-3, L_ref+1e-6}: **54/54 ok**, and in attempt 4 for hc_B and fplus_hc_B (code/control17hc.py,
results/control17hc.json, with base as reference): **18/18 ok** (no node on the path closed, z0 inside every box (violation 0), decided faces
hold to 3e-15, packing leaf at depth 36-51).  code/control17_neg.py: an injected unsound tightener and an injected
unsound closer are detected (4/4, exit 0).  code/check_f17.py: 60 chain closures captured at
n = 17 base-tree nodes (20 per profile) are all confirmed by the separate linprog path of check_f.py; the same boxes
widened by 0.3 become feasible in 53/60 cases (the closures are discriminating) and 26/26 non-closing snapshots are
reported feasible (exit 0; results/check_f17.json, 3.0 CPU-min).

### 4.2 Knuth estimates: NOT in the validated regime (results/est17_*.json)
| profile | variant | N x R | relvar/N per repeat | max share | ms/node | mean dive depth |
|---|---|---|---|---|---|---|
| E1 | base | 5000 x 5 | 0.18-0.65 | 0.36-0.80 | 0.522 | 18.1 |
| E1 | fplus_B | 5000 x 5 | 0.12-1.00 | 0.26-1.00 | 0.571 | 16.8 |
| E1 | fplus_p_B | 4000 x 5 | 0.47-0.71 | 0.66-0.84 | 1.720 | 16.6 |
| Burns | base | 1500 x 5 | 0.24-0.94 | 0.44-0.97 | 0.525 | 16.3 |
| Burns | fplus_B | 1500 x 5 | 0.21-0.92 | 0.34-0.96 | 0.557 | 15.6 |
| Burns | fplus_p_B | 1500 x 5 | 0.45-0.94 | 0.65-0.97 | 1.685 | 15.1 |
| S007 | base | 1500 x 5 | 0.27-0.78 | 0.35-0.88 | 0.559 | 19.4 |
| S007 | fplus_B | 1500 x 5 | 0.15-0.94 | 0.27-0.97 | 0.684 | 17.5 |
| S007 | fplus_p_B | 1500 x 5 | 0.21-0.72 | 0.38-0.85 | 1.835 | 17.1 |
| E1 | fplus_pcsg30_B | 1000 x 5 | 0.096, 0.12-0.43 | 0.18-0.62 | 2.129 | 16.5 |
| Burns | fplus_pcsg30_B | 1000 x 5 | 0.11-0.99 | 0.23-0.99 | 1.847 | 15.2 |
| S007 | fplus_pcsg30_B | 1000 x 5 | 0.41-0.88 | 0.59-0.94 | 3.760 | 16.9 |
(One E1 pcsg30 repeat has sample relvar/N 0.096; the other four do not, and the five repeat means spread tenfold,
5.6e12-5.5e13, so this is not a validated estimate either.)
Only 1 of the 60 repeats is inside relvar/N < 0.1 and no run has all repeats inside, so by the S2.1 rule NO tree-size
estimate is reported (the raw means are in the JSON files; they are lower-biased in this heavy-tailed regime, S2.3
measured a tail index < 1).
Per-node cost in live dives at n = 17 (FLOAT, this Python/HiGHS engine under a load of about 20 on 10 cores):
base 0.52-0.56, f+ 0.56-0.68, f+p 1.69-1.84, pcsg30 1.85-3.76, full pcs about 37 ms/node (E1 smoke; too expensive at
n = 17), (h) +0.043-0.047 ms per call.

### 4.3 Distribution-free lower bounds on the n = 17 tree sizes (code/lowerbound17.py, results/lowerbound17.json)
Valid in the heavy-tailed regime (tex Props 'DKW lower confidence bound', 'Markov bound on repeat means'); FLOAT as
statements about the floating-point engine's tree, probability >= 99.9 % each:
| profile | variant | T >= (Markov, R=5) | T >= (DKW) | CPU at measured ms/node |
|---|---|---|---|---|
| E1 | base | 8.2e14 | 4.1e13 | >= 13,500 CPU-years |
| E1 | fplus_B | 2.7e13 | 1.9e12 | >= 480 CPU-years |
| E1 | fplus_p_B | 1.7e13 | 6.2e11 | >= 940 CPU-years |
| Burns | base | 6.6e12 | 4.8e11 | >= 110 CPU-years |
| Burns | fplus_B | 1.2e12 | 1.1e11 | >= 21 CPU-years |
| Burns | fplus_p_B | 3.3e12 | 4.0e10 | >= 170 CPU-years |
| S007 | base | 1.3e16 | 2.0e14 | >= 230,000 CPU-years |
| S007 | fplus_B | 4.5e13 | 3.8e12 | >= 980 CPU-years |
| S007 | fplus_p_B | 9.1e13 | 1.3e12 | >= 5,300 CPU-years |
| E1 | fplus_pcsg30_B | 1.4e12 | 1.4e11 | >= 95 CPU-years |
| Burns | fplus_pcsg30_B | 2.2e11 | 3.5e10 | >= 13 CPU-years |
| S007 | fplus_pcsg30_B | 8.0e12 | 4.6e11 | >= 950 CPU-years |
(The pcsg30 bounds are weaker partly because its groups are smaller (N = 1000): the typical mean of a heavy-tailed
group grows with the group size, so these lines are not evidence that the pcsg30 trees are smaller than the f+p trees.)
Each line is ONE fixed-angle profile at ONE side L = U - 1e-4; the stage-0 covering needs many angle cells.

### 4.4 Where the tests act at n = 17 (code/rootclose17.py, results/rootclose17_*_M200.json)
Every node of 200 random BASE dives per profile is handed to each variant as a root:
| profile | base nodes | first depth with closures (M200+M600) | f+ closes (depth: fraction, M200) | pcsg30 closes (M200) | g+ closes (M200) |
|---|---|---|---|---|---|
| E1 | 3611 (M200) | 12 (pcsg30), 13 (f+) | 14: 2 %, 17: 13 %, 21: 32 %, 23: 43 %, 26: 67 % | 17: 18 %, 21: 42 %, 26: 86 % | 3 nodes (0.1 %) |
| Burns | 3319 (M200) | 13 (pcsg30), 14 (f+) | 14: 2 %, 17: 18 %, 20: 30 %, 24: 59 % | 17: 24 %, 20: 48 %, 24: 86 % | 6 nodes (0.2 %) |
| S007 | 3801 (M200) | 11 | 13: 4 %, 16: 22 %, 20: 46 %, 26: 77 % | 16: 29 %, 20: 53 %, 26: 86 % | 13 nodes (0.3 %) |
No variant closes any node above depth 11 (S007) / 12 (E1) / 13 (Burns) in 800 dives per profile (M200 + an independent
M600 run, 14,645 / 13,082 / 15,682 base nodes), where the base tree branches about 3.7-fold per level; (h) adds nothing to f+ (identical counts); Knuth-weighted, f+ removes 35-69 % of the E1 base nodes at depths
19-24 and pcsg30 47-76 % (87 % at depth 25).  The independent M600 run (results/rootclose17_*_M600.json) reproduces
these profiles: E1 f+ 3 % (d14), 12 % (d16), 26 % (d20), 50 % (d24), 68 % (d26); pcsg30 1 % (d12), 38 % (d20), 85 % (d26);
Burns f+ 32 % (d20), 57 % (d26); S007 f+ 2 % (d12), 35 % (d20), 69 % (d26); g+ first closes at depth 15-19 and
never more than 4 % of a level.
Hull cuts (attempt 4; code/rootclose17hc.py = rootclose17.py with a separate output file, seed 11 = the same 200 dives:
the re-computed f+ and f+p profiles are IDENTICAL to the stored M200 files for all three profiles, a determinism check;
results/rootclose17hc_*_M200.json, 1.3 CPU-min): closed at the root, all depths pooled, and first depth with a closure in these 200 dives:
| profile | f+ | f+ + hc | f+p + hc | hc alone |
|---|---|---|---|---|
| E1 (3611 nodes) | 5.7 %, d14 | 6.1 %, d13 | 7.4 %, d13 | 0.4 %, d17 |
| Burns (3319) | 5.9 %, d14 | 5.9 %, d14 | 8.0 %, d14 | 0.7 %, d16 |
| S007 (3801) | 11.2 %, d11 | 11.4 %, d11 | 12.9 %, d11 | 1.2 %, d13 |
So the LP form of the node-level tree propagation does not move the first closure depth (11-14) either (FLOAT).

### 4.5 Exact reductions on n = 17 sub-instances (code/subtree6.py, results/subtree_*.jsonl, results/subtree_summary.json)
Root = a base-tree node at depth d reached by a random base dive; base DFS and variant DFS of the SAME sub-instance
(selftest: dfs_from(root) == dfs() and the split identity, exit 0); caps 6e4 nodes / 40 s CPU per run; candidates
pre-screened by 10 Knuth dives (kept if the mean <= 3e4).  Node counts exact for the float engines (FLOAT);
no run found a packing (the sub-instances are at L = U - 1e-4).
| group | samples | base complete | base median nodes | variant | complete pairs | ratio geomean | median | range | pooled | Knuth-weighted | beta | CPU ratio | closed at root | both censored | variant complete | pooled LB incl. censored base |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Burns_d15_s5 | 15 | 8 | 44486 | fplus_B | 8 | 8.8 | 3.9 | 0.90-7747 | 1.5 | 1.4 | 0.81 | 2.0 | 3 | 4 | 11/15 | 2.7 |
| Burns_d15_s5 | 15 | 8 | 44486 | fplus_p_B | 8 | 30.2 | 26.5 | 1.64-7747 | 7.3 | 6.6 | 0.83 | 3.2 | 4 | 4 | 11/15 | 10.7 |
| Burns_d15_s5 | 15 | 8 | 44486 | fplus_pcsg30_B | 8 | 36.9 | 79.1 | 1.64-7747 | 7.5 | 6.8 | 0.76 | 2.9 | 4 | 4 | 11/15 | 11.0 |
| Burns_d17_s8 | 20 | 14 | 4980 | fplus_B | 14 | 14.3 | 12.2 | 0.88-17765 | 9.5 | 8.4 | 0.21 | 12.5 | 5 | 5 | 15/20 | 16.9 |
| Burns_d17_s8 | 20 | 14 | 4980 | fplus_p_B | 14 | 24.2 | 24.2 | 1.00-17765 | 53.9 | 23.1 | 0.24 | 24.7 | 5 | 3 | 17/20 | 8.8 |
| Burns_d17_s8 | 20 | 14 | 4980 | fplus_pcsg30_B | 14 | 26.8 | 24.2 | 1.00-17765 | 57.9 | 26.0 | 0.31 | 18.6 | 5 | 3 | 17/20 | 13.0 |
| E1_d17_s5 | 25 | 19 | 6005 | fplus_B | 19 | 35.5 | 12.0 | 0.41-32629 | 8.1 | 12.2 | 0.17 | 12.6 | 12 | 2 | 23/25 | 15.6 |
| E1_d17_s5 | 25 | 19 | 6005 | fplus_p_B | 19 | 57.7 | 43.0 | 3.00-32629 | 67.6 | 114.1 | 0.10 | 29.4 | 12 | 2 | 23/25 | 127.5 |
| E1_d17_s5 | 25 | 19 | 6005 | fplus_pcsg30_B | 19 | 62.9 | 43.0 | 3.00-32629 | 75.6 | 127.1 | 0.25 | 28.3 | 13 | 2 | 23/25 | 148.0 |
| E1_d17_s6 | 10 | 7 | 3576 | gplus_B | 7 | 1.3 | 1.0 | 1.00-2 | 2.0 | 2.2 | 0.90 | 1.8 | 0 | 3 | 7/10 | 2.0 |
| E1_d17_s6 | 10 | 7 | 3576 | p_B | 7 | 1.8 | 1.1 | 1.00-6 | 5.0 | 5.7 | 0.66 | 1.5 | 0 | 3 | 7/10 | 5.0 |
| E1_d17_s7 | 25 | 16 | 21251 | fplus_B | 16 | 22.3 | 20.8 | 1.13-5457 | 42.9 | 153.4 | -0.44 | 65.2 | 7 | 3 | 22/25 | 6.0 |
| E1_d17_s7 | 25 | 16 | 21251 | fplus_p_B | 16 | 33.3 | 20.8 | 1.43-6063 | 102.6 | 359.3 | -0.57 | 63.9 | 7 | 3 | 22/25 | 28.6 |
| E1_d17_s7 | 25 | 16 | 21251 | fplus_pcsg30_B | 16 | 37.3 | 21.2 | 1.43-6063 | 128.2 | 425.7 | -0.66 | 58.0 | 7 | 3 | 22/25 | 33.4 |
| S007_d18_s5 | 12 | 4 | 55104 | fplus_B | 4 | 410.9 | 913.0 | 1.00-40655 | 7080.7 | 13883.5 | - | 2869.0 | 6 | 0 | 12/12 | 41.1 |
| S007_d18_s5 | 12 | 4 | 55104 | fplus_p_B | 4 | 410.9 | 913.0 | 1.00-40655 | 7080.7 | 13883.5 | - | 1362.2 | 6 | 0 | 12/12 | 314.1 |
| S007_d18_s5 | 12 | 4 | 55104 | fplus_pcsg30_B | 4 | 410.9 | 913.0 | 1.00-40655 | 7080.7 | 13883.5 | - | 1002.3 | 6 | 0 | 12/12 | 838.9 |
| E1_d17_pooled(s5+s7) | 50 | 35 | 11362 | fplus_B | 35 | 28.7 | 20.6 | 0.41-32629 | 13.9 | 39.3 | 0.02 | 21.4 | 19 | 5 | 45/50 | 8.2 |
| E1_d17_pooled(s5+s7) | 50 | 35 | 11362 | fplus_p_B | 35 | 44.9 | 21.0 | 1.43-32629 | 82.0 | 233.6 | -0.06 | 40.5 | 19 | 5 | 45/50 | 42.7 |
| E1_d17_pooled(s5+s7) | 50 | 35 | 11362 | fplus_pcsg30_B | 35 | 49.5 | 21.4 | 1.43-32629 | 95.7 | 267.9 | -0.00 | 38.3 | 20 | 5 | 45/50 | 49.8 |

(results/subtree_table.md; the 2-sample fragment E1 d15 seed 3 of a stopped run is omitted.)  How to read it (all FLOAT):
the ratio columns use only the pairs where base AND variant complete, which favours small base sub-instances; the last
column counts every sample where the variant completes, with a censored base at its cap, so it is a conservative LOWER
bound of the pooled reduction over those samples (each variant over its own completed samples).  Pre-screen bias: a
depth-d candidate was kept only if its 10-dive Knuth estimate was <= 3e4; screened out were 17 (E1 d17 s5, median
estimate 2.9e5), 31 (s7, 1.65e6), 16 (Burns d17, 4.7e5), 39 (Burns d15, 2.5e5) and 18 (S007 d18, 2.6e6) candidates.  The
figures therefore describe the easier part of the depth-d sub-instances; the harder part appears only as the censored
samples and the hard core below.

- E1, depth 17 (seeds 5 + 7, 50 samples, 35 complete pairs): pooled 13.9x (f+), 82x (f+p), 96x (pcsg30); Knuth-weighted
  39 / 234 / 268; conservative lower bounds 8.2x / 43x / 50x (45 of 50 variant runs complete); log-log slope beta about 0
  (the reduction grows in proportion to the base sub-instance size); 19-20 of 50 sub-instances closed at their root;
  5 of 50 censored for base and all variants.
- Burns, depth 17 (seed 8, 20 samples, 14 complete pairs): pooled 9.5x / 54x / 58x; conservative 16.9x / 8.8x / 13.0x;
  beta 0.2-0.3; 5 of 20 closed at the root; 3 of 20 censored for all.  At equal depth Burns behaves like E1; the weak
  depth-15 figures (pooled 1.5x / 7.3x / 7.5x, beta about 0.8; 4 of 15 all-censored) are a depth effect.
- S007, depth 18 (12 samples): every variant completes all 12 (base only 4); conservative lower bounds 41x / 314x / 839x;
  6 of 12 closed at the root; no hard core in this sample.
- Plain probing and (g+) (E1 depth 17, seed 6, 10 samples, 7 complete pairs): pooled 5.0x (p) and 2.0x (g+), beta 0.66 /
  0.90; 3 of 10 censored for all.  So the chain-based variants are the ones that act deep in the n = 17 tree.
- Hard core (code/hardcore17.py, results/hardcore17_E1_d17_s5.json; replay of the sampling identical to the stored
  records): E1 d17 s5 sample 3 (all runs censored at 40 s) is finished by f+p in 54,672 nodes (93 s CPU) and by pcsg30 in
  36,703 (100 s); its base Knuth mean (K = 3000 dives) is 2.2e6 (relvar/K 0.16, not validated, lower-biased), so the
  reduction is roughly >= 40x / 60x (VERMUTUNG-level).  Sample 20: base estimate 8.8e4 (relvar/K 0.05), f+p 663,
  pcsg30 485 nodes (about 130x / 180x).  Sample 23 resists 240 s CPU per variant (f+p >= 116,973, pcsg30 >= 56,691 nodes;
  base Knuth mean 2.6e7, not validated): a genuinely hard sub-instance at depth 17.

### 4.6 (h) at n = 17 (code/est17h.py, results/est17h_*.json)
500 dives per profile with fplus_B_h: 8493 / 7746 / 8765 (h)-calls (E1 / Burns / S007), **0 closures**; node ratio
sum_i m_i / M: median 0.437 / 0.367 / 0.477, q99 0.576 / 0.527 / 0.626, max 0.733 / 0.658 / 0.823.  Near-packings
(anchors scaled to U - 1e-4, overlap 4e-5 / 9e-4 / 3e-3) give 0.577 / 0.591 / 0.574 M even for POINT boxes, so (h) can
never close a node containing them (tex Remark).

### 4.7 How far below U are the node bounds? (attempt 4; code/gap17.py, results/gap17_*_M100.json, results/gap17_table.md)
Every branching node v of 100 random base dives per profile (seed 11, i.e. the first 100 of the M200 dives; 1864 / 1743 /
1863 nodes) is re-evaluated as a root by the variant engine built at side L' = LUM - delta on a 30-point grid (delta from
5e-4 to 2), starting from B_v(LUM) intersected with the root box at L' (valid: for L' <= LUM the packings of v at side L'
are packings of v at side LUM, since S1/S3 do not depend on the side and S2 only gets stricter).  gap(v) = LUM - (largest
grid L' at which the variant closes v); a node with gap g can be closed at LUM only by a bound that is better by >= g.
Median gap per depth (the grid points around the typical value are 0.65 and 0.7, i.e. L' = 4.025 and 3.975):
| profile | variant | nodes | d4 | d6 | d8 | d10 | d12 | d14 | d16 | d18 | d20 | d22 | d24 | min gap d<=12 | first d with median <= 0.01 | frac gap<=0.01 at d>=20 | nonmonotone points |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | base | 1864 | 2 | 0.7 | 0.7 | 0.7 | 0.7 | 0.7 | 0.7 | 0.35 | 0.25 | 0.175 | 0.175 | 0.45 | - | 0.05 | 128 |
| E1 | fplus_B | 1864 | 1.5 | 0.7 | 0.7 | 0.7 | 0.7 | 0.6 | 0.35 | 0.2 | 0.15 | 0.065 | 0.0525 | 0.3 | 26 | 0.40 | 31 |
| E1 | fplus_p_B | 1864 | 1.5 | 0.7 | 0.7 | 0.7 | 0.7 | 0.6 | 0.35 | 0.2 | 0.075 | 0.03 | 0.03 | 0.3 | 25 | 0.48 | 33 |
| Burns | base | 1743 | 2 | 0.7 | 0.7 | 0.7 | 0.7 | 0.7 | 0.7 | 0.45 | 0.3 | 0.15 | 0.075 | 0.7 | - | 0.12 | 21 |
| Burns | fplus_B | 1743 | 2 | 0.7 | 0.7 | 0.7 | 0.7 | 0.7 | 0.475 | 0.3 | 0.125 | 0.0125 | 0 | 0.65 | 23 | 0.51 | 11 |
| Burns | fplus_p_B | 1743 | 2 | 0.7 | 0.7 | 0.7 | 0.7 | 0.65 | 0.35 | 0.15 | 0.02 | 0 | 0 | 0.4 | 21 | 0.64 | 5 |
| S007 | base | 1863 | 2 | 0.7 | 0.7 | 0.7 | 0.7 | 0.45 | 0.45 | 0.3 | 0.3 | 0.113 | 0.075 | 0.3 | - | 0.06 | 53 |
| S007 | fplus_B | 1863 | 1.5 | 0.7 | 0.7 | 0.7 | 0.65 | 0.375 | 0.2 | 0.075 | 0.01 | 0 | 0 | 0 | 20 | 0.66 | 0 |
| S007 | fplus_p_B | 1863 | 1.5 | 0.7 | 0.7 | 0.7 | 0.65 | 0.375 | 0.125 | 0.05 | 0 | 0 | 0 | 0 | 19 | 0.69 | 0 |

(FLOAT; 6.3 CPU-min.  "nonmonotone points" counts grid evaluations where a node closes at some L' but not at a smaller
L'' (0-0.2 % of the about 54,000 evaluations per variant; the float engine's FBBT/LP is not exactly monotone in L; the
gap uses the largest closing L').)  Reading: at depths 6-12, where the tree is widest, the median node bound of every
variant is L* in [3.975, 4.025), i.e. about 4 = four squares in a row, BELOW the trivial area bound sqrt(17) = 4.123 and far
below U; the best node in 100 dives at depth <= 12 still has gap 0.3 (E1 f+), 0.4-0.65 (Burns) and 0 (S007: 1 of 84
depth-12 nodes closes at LUM; at depth 11 the smallest gap is 0.075).
The median gap falls below 0.01 only at depth 19-26 (f+, f+p), and with the base LP never within depth 26.  So closing
nodes in the top dozen levels needs a node bound that is better by about 0.3-0.7 in side length, not a sharper version of
the LP/chain propagation; this quantifies the "missing test" of Section 5.
E1 with the strongest affordable variants (results/gap17_E1_M101.json: the same dives plus one; 5.4 CPU-min):
fplus_pcsg30_B median gap 0.7 at depths 6-11 and 0.65 at 12, smallest gap at depth <= 12 is 0.2, median <= 0.01 first
at depth 23; fplus_hc_B 0.7 at depths 6-12, smallest 0.3, median <= 0.01 first at depth 26.  Chain-aware probing and
hull cuts do not change the picture at the top of the tree.

## 5. Structural conclusions

1. **(f) acts only through disjointness.**  The literal chain test is provably vacuous (Lemma).  The disjunctive
   chain test is sound and is the most useful of the three requested bounds, but as a propagation, not as a
   closure: 1.05x as a pure closure, 2.98x as box tightening on the n <= 10 trees, about 21x when it eliminates faces
   inside probing.  At n = 17 it becomes much stronger deep in the tree (it removes whole base sub-instances of up to
   3e4 nodes at their root; Section 4.4/4.5), consistent with its multi-square nature (17 squares, tight container).
2. **(g) is sound but weak.**  The Phi-minimisation normalisation is rigorous (no constraint qualification needed:
   single-square perturbation + Farkas; S2/S3 enter as virtual normals), but support is an EQUALITY (contact)
   condition, and a node box admits a supporting contact from below/left for every square until the boxes are tiny.
   Measured: 1.001x (closure), 1.04x (forcing; max 1.27x), CPU slower; 0.1-0.3 % of n = 17 base nodes closed.
3. **(h) is inert near the optimum.**  0 closures on the validation trees and in 25,004 n = 17 node tests; the
   table charge of the near-packings around E1/Burns/S007 is about 0.58 M even for point boxes, so (h) cannot close
   the nodes that make the tree large, at any depth.  S8's result (the frozen charge collapses above 4.65) is
   therefore not repaired by localisation inside this covering.
4. **Constant factors, not a change of complexity class.**  On the n <= 10 trees all gains are constant factors
   (log-log slope beta 0.93-1.08).  At n = 17 the gains on deep sub-instances are larger and grow with the
   sub-instance size (depth 17, complete pairs pooled: E1 13.9x f+ / 82x f+p / 96x pcsg30 over 50 samples, Burns
   9.5x / 54x / 58x over 20; conservative censoring-aware lower bounds 8.2x / 43x / 50x (E1) and 16.9x / 8.8x / 13.0x
   (Burns); beta 0-0.3; S007 depth 18 >= 41x / 314x / 839x), but NO test closes a node in the top 11-13 levels, where
   the base tree branches about 3.7-fold per level, and a hard core of sub-instances (5/50 E1 d17, 3/20 Burns d17)
   resists every variant within the caps (one E1 sub-instance resists 240 s CPU per variant).
5. **Consequence for the covering.**  Every measured variant still has >= 2.2e11 (Burns), 1.4e12 (E1), 8.0e12 (S007)
   nodes for ONE fixed-angle profile at L = U - 1e-4 (99.9 % lower confidence bounds each, measured on the variant's own
   tree), i.e. >= 13 / 95 / 950 CPU-years at the measured per-node cost; even a 100x faster compiled engine leaves
   >= 0.1-10 CPU-years per profile and per L, before the stage-0 angle cells (angle BOXES, whose trees are presumably
   larger than those of their points; VERMUTUNG) are multiplied in.  This is consistent with S2.3's NO-GO for G2
   (stage-0 fixed-angle tree >= 1e14 nodes for every pattern, base engine): the G6 node tests lower the tree by about
   one to two orders of magnitude (measured on validation trees and n = 17 sub-instances; for whole n = 17 trees this
   is VERMUTUNG), not by the factor >= 1e5-1e6 that would bring a >= 1e14-node tree down to the roughly 1e8-1e9 nodes
   affordable at about 1 ms/node in the programme's CPU budget (rough estimate).  With node bounds of types
   (f), (g), (h) the fixed-angle LP cell covering is therefore not within reach of the programme's budget; what is
   missing is a test that closes nodes with few decided pairs (depth <= 10); by Section 4.7 such a test must
   certify about 0.3-0.7 more side length at those nodes than the LP/chain bounds, whose typical value there is about 4.0.  Candidates (not measured here): excising
   the basins with the local theorems (LOCAL-E1, pocket theorem, Burns open type) as node closures, and contact-graph
   enumeration (G5) instead of separating-face branching; the G6 tests (f+, chain-aware probing) remain useful as cheap
   sound propagators inside such architectures.
6. **The support-potential lemma (g11) gives no node test beyond the hull LP.**  Its node form (disjunctive link
   values) is sound, and the node LP with all disjunctive hull facets implies it (tex Prop. 'node form ...').  The
   partial hull-cut implementation (3 rounds, most violated facet per pair) measured on the 33 trees: hull cuts alone 1.37x
   (1.14-1.82; CPU 0.98x), on top of f+ 3.20x vs 2.98x (CPU 2.89x vs 3.23x), on top of f+p 11.04x vs 9.59x (CPU 6.84x vs
   7.08x); all 33/33 complete with controls 33/33 (FLOAT).  So the LP form of the tree propagation adds 7-15 % node
   reduction and no CPU gain on these trees; the rigorous content of the lemma at a node is already in f+ and the LP.

## 6. Unfinished

- The n = 17 Knuth estimates are not in the validated regime; no n = 17 tree-size ESTIMATE is claimed (only the
  lower confidence bounds of 4.3).
- Sub-instance samples are small (E1 d17: 50 (+10 for p/g+), Burns d17: 20, Burns d15: 15, S007 d18: 12) and
  pre-screened (biased to sub-instances with small Knuth estimates; more than half of the E1 d17 candidates were screened
  out); the hard core (all runs censored: 5/50 E1 d17, 3/20 Burns d17, 4/15 Burns d15, 0/12 S007 d18) is characterised
  only by caps (6e4 nodes / 40 s, and 240 s for 3 E1 samples, one of which stays unfinished).
- The hull-cut variants (hc_B, fplus_hc_B, fplus_p_hc_B) were measured on all 33 trees (Section 3), path-controlled at
  n = 17 (control17 + control17hc: 6/6 each) and profiled by root closures (Section 4.4), but not Knuth-estimated at
  n = 17 (no run of any variant is in the validated regime there anyway).
- The polygon form of the node-level support-potential iteration (Prop. 'node form ...') was not implemented separately;
  its LP form is represented by the partial hull cuts.
- (g) and (h) were not tried as BRANCHING rules (support disjunction = contact-graph enumeration, strand G5; spatial
  bisection to localise squares for (h)).
- The local theorems as node closures (the most promising next ingredient) were not implemented (outside G6's scope).
- No exact (rational) re-verification of any closure; the closure re-checks are independent float code paths.

## 7. Structured answer (identical to the returned object; also in results/structured_answer.json)

```json
{
 "label": "g6-engine-bounds",
 "dir": "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds",
 "milestones": [
  {
   "name": "(f) chain-bound node test",
   "reached": true,
   "detail": "Literal test (lower bound of B1 over the node box > L) provably vacuous (Lemma, BEWIESEN). Disjunctive chain test (Prop., BEWIESEN) implemented as closure (1.054x pure), as box tightening f+ (2.98x nodes, 3.23x CPU) and inside pair-face probing (fplus_pcs_B 20.96x, fplus_pcsg30_B 13.66x, fplus_p_B 9.59x / 7.08x CPU) on 33 validation trees; closures re-checked 137/137 (n<=10) and 60/60 (n=17) by a separate float LP path."
  },
  {
   "name": "(g) stable-pile normalisation: proof, constraints, measurement",
   "reached": true,
   "detail": "Prop. support at Phi-minimal packings + Cor. support test and forcing (BEWIESEN, tex): minimiser exists, satisfies S1-S3 after relabelling, e=(1,1) in the cone of each square's contact normals (walls, active faces, virtual normals of active S2/S3 rows); single-square perturbation + Farkas, no CQ. Measured: closure 1.001x, forcing g+ 1.04x (max 1.27x, CPU 0.89x), 0.1-0.3 % of n=17 base nodes, pooled 2.0x on E1 depth-17 sub-instances."
  },
  {
   "name": "(h) localised charge table as node test",
   "reached": true,
   "detail": "S8 engine copied unchanged, n=17 tables from S2.3: 0 closures on all 33 trees (460,945 calls on the largest) and in 25,004 n=17 node tests; near-packings around E1/Burns/S007 have table charge about 0.58 M even for point boxes, so (h) is inert where the tree is hard."
  },
  {
   "name": "validation-tree measurement of all variants and combinations",
   "reached": true,
   "detail": "13 variants x 33 complete S2.1 trees (n=5..10): every run complete, negative control (verified packing at s+1e-3) 33/33 per variant; reduction, range, CPU speedup, ms/node, log-log slope (0.93-1.08) in RESULT section 3."
  },
  {
   "name": "n=17 Knuth estimates inside the validated regime",
   "reached": false,
   "detail": "0 of 12 runs (E1/Burns/S007 x base, f+, f+p, pcsg30) validated; 1 of 60 repeats has relvar/N < 0.1. No estimate reported; replaced by distribution-free 99.9 % lower confidence bounds (Markov on repeat means, DKW)."
  },
  {
   "name": "n=17 structure of the node tests",
   "reached": true,
   "detail": "Root-closure profiles (no closure above depth 11-13 in 800 dives/profile), exact sub-instance reductions (E1/Burns depth 17, S007 depth 18, censoring-aware lower bounds), hard-core runs, closing-threshold profile (median node bound about 4.0 at depths 6-12)."
  },
  {
   "name": "g11 support-potential lemma at node level (added in attempt 4)",
   "reached": true,
   "detail": "Prop. node form + LP form (BEWIESEN): sound with disjunctive link values, implied by the full hull LP. Partial hull cuts measured: hc 1.37x, f+hc 3.20x, f+p+hc 11.04x on 33 trees; no shallower closures at n=17."
  },
  {
   "name": "negative controls and independent re-checks",
   "reached": true,
   "detail": "33/33 per variant on validation trees; n=17 path controls with genuine Phi-polished packings 54/54 + 18/18; injected unsound tightener/closer detected 4/4; re-checks are an independent FLOAT code path, not exact arithmetic."
  }
 ],
 "claims": [
  {
   "claim": "Literal (f): a lower bound of the B1 chain bound over a node box never exceeds L, so the literal chain test never closes a node.",
   "status": "BEWIESEN",
   "evidence": "tex Lemma lem:vacuous (every point of a node box is a family of unit squares in C_L; B1 does not use disjointness).",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/tex/g6_node_bounds.tex"
   ]
  },
  {
   "claim": "Disjunctive chain test and its box tightening (f+) are sound for all packings satisfying S1-S3.",
   "status": "BEWIESEN",
   "evidence": "tex Prop. prop:chain (octagon lemma + Bellman-Ford sums of valid inequalities); Remark: contains B1 on the relations forced at the node.",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/tex/g6_node_bounds.tex"
   ]
  },
  {
   "claim": "Node form of g11's support-potential lemma with disjunctive link values is sound, and the node LP with all disjunctive hull facets implies it.",
   "status": "BEWIESEN",
   "evidence": "tex Prop. prop:tree (induction of g11 Thm. support-potential lemma; a linear function has the same minimum on a set and its convex hull).",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/tex/g6_node_bounds.tex"
   ]
  },
  {
   "claim": "Stable-pile normalisation: if a packing exists, a minimiser of Phi=sum(x_i+y_i) over packings with the same angles and side (S2/S3) exists, can be relabelled to satisfy S1, and at every minimiser (1,1) lies in the cone of each square's contact normals; the support closure (g) and essential-contact forcing (g+) are sound for this nonempty class.",
   "status": "BEWIESEN",
   "evidence": "tex Prop. prop:support and Cor. cor:force (compactness, single-square translation, Farkas; S2/S3 as virtual normals; closed squares, contact allowed).",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/tex/g6_node_bounds.tex"
   ]
  },
  {
   "claim": "(h) the localised charge test is sound given the S8-verified certificate semantics; it cannot close any node whose box contains a configuration of table charge <= M.",
   "status": "BEWIESEN",
   "evidence": "tex Prop. prop:charge and Remark (the numbers 0.577/0.591/0.574 M are FLOAT).",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/tex/g6_node_bounds.tex"
   ]
  },
  {
   "claim": "Validation trees (33, n=5..10): f+ 2.98x (CPU 3.23x), g+ 1.04x, h 1.00x, p 6.92x, f+p 9.59x (CPU 7.08x), pcsg30 13.66x, pcs 20.96x (CPU 6.25x), hc 1.37x, f+hc 3.20x, f+p+hc 11.04x; all constant factors (beta 0.93-1.08).",
   "status": "FLOAT",
   "evidence": "complete DFS runs with controls 33/33 each; results/table_validation.md, real_summary.json, code/hc_rows.py, code/scaling.py.",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/results/table_validation.md",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/results/real_summary.json"
   ]
  },
  {
   "claim": "No n=17 Knuth run (12 runs, 60 repeats) is in the validated regime relvar/N<0.1 for all repeats; no n=17 tree-size estimate is reported.",
   "status": "FLOAT",
   "evidence": "results/est17_*.json; RESULT section 4.2.",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/results"
   ]
  },
  {
   "claim": "99.9 % lower confidence bounds on the float engines' n=17 trees at L=U-1e-4: base >= 8.2e14 (E1), 6.6e12 (Burns), 1.3e16 (S007); every measured variant >= 1.4e12 / 2.2e11 / 8.0e12 nodes.",
   "status": "FLOAT",
   "evidence": "distribution-free Markov bound on 5 repeat means (tex Prop. prop:mm, BEWIESEN as probability statement) applied to FLOAT Knuth samples; results/lowerbound17.json.",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/results/lowerbound17.json"
   ]
  },
  {
   "claim": "At n=17 no variant closes a node above depth 11 (S007) / 12 (E1) / 13 (Burns); hull cuts do not change the first closure depth.",
   "status": "FLOAT",
   "evidence": "rootclose17 M200+M600 (14,645/13,082/15,682 base nodes) and rootclose17hc M200 (re-run reproduces stored f+/f+p profiles exactly).",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/results"
   ]
  },
  {
   "claim": "Exact n=17 sub-instances at depth 17: pooled reductions E1 13.9x (f+) / 82x (f+p) / 96x (pcsg30) over 35 complete pairs (conservative censoring-aware 8.2x / 43x / 50x), Burns 9.5x / 54x / 58x; hard core 5/50 (E1), 3/20 (Burns) censored for all variants; pre-screen biases toward easier sub-instances.",
   "status": "FLOAT",
   "evidence": "results/subtree_*.jsonl, subtree_summary.json, subtree_censaware.json, subtree_table.md, hardcore17_E1_d17_s5.json.",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/results/subtree_table.md"
   ]
  },
  {
   "claim": "Closing thresholds: at depths 6-12 the median node bound of base, f+, f+p, f+hc, pcsg30 is L* in [3.975, 4.025) (gap to U 0.65-0.7); smallest gap at depth <= 12 is 0.2-0.3 (E1), 0.4 (Burns), 0 for one S007 node; median gap <= 0.01 only from depth 19-26.",
   "status": "FLOAT",
   "evidence": "code/gap17.py, results/gap17_*_M100.json, gap17_E1_M101.json, gap17_table.md.",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/results/gap17_table.md"
   ]
  },
  {
   "claim": "With node bounds of types (f), (g), (h) the fixed-angle LP cell covering is out of reach of the programme budget (>= 13-950 CPU-years per profile and L even for the best variants), consistent with S2.3 NO-GO.",
   "status": "VERMUTUNG",
   "evidence": "extrapolation from FLOAT lower confidence bounds and measured per-node costs; angle boxes not measured.",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/RESULT.md"
   ]
  },
  {
   "claim": "Negative controls pass: every variant finds a verified packing at s+1e-3 on 33/33 trees; 72/72 n=17 path controls; chain closures confirmed 137/137 and 60/60 by a separate float LP path.",
   "status": "FLOAT",
   "evidence": "results/real_*.json, control17.json, control17hc.json, check_f17.json; logs/check_f.log.",
   "files": [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/results/control17.json",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g6-engine-bounds/results/control17hc.json"
   ]
  }
 ],
 "open_issues": [
  "No exact (rational/interval) re-verification of any closure; all node counts are counts of FLOAT engines.",
  "n=17 Knuth estimates not validated; only distribution-free lower confidence bounds are reported.",
  "Sub-instance samples are small and pre-screened (biased to easier sub-instances); the hard core is characterised only by caps (one E1 depth-17 sub-instance resists 240 s CPU per variant).",
  "Stage-0 angle BOXES (not points) were not measured; their trees are presumably larger (VERMUTUNG).",
  "(g) and (h) not tried as branching rules; local theorems (LOCAL-E1, pocket, Burns open type) not implemented as node closures; polygon form of the node-level tree iteration not implemented separately (only partial hull cuts).",
  "Process note: one 450 s wait loop (attempt 4) was started in the harness background mode, which keeps its own task log under /private/tmp (harness-managed; no data, code or result of this strand was written there). All other waits were foreground loops with timeouts <= 420 s."
 ],
 "cpu_hours_used": 4.62,
 "gate_report": "reduction on validation trees (33 complete S2.1 trees n=5..10, geomean over the 19 trees >=1e3 nodes, FLOAT): (f)=literal test 1.00 (provably vacuous) | disjunctive chain closure 1.05x | as box tightening f+ 2.98x (1.52-5.85; CPU 3.23x) | +hull cuts (LP form of the node-level support-potential lemma) 3.20x (CPU 2.89x); (g)=support closure 1.001x | essential-contact forcing g+ 1.04x (max 1.27x; CPU 0.89x); (h)=1.00x (0 closures in all 33 trees); best combo=f+ with chain-aware probing (fplus_pcs_B) 20.96x nodes (CPU 6.25x); best CPU fplus_p_B 9.59x nodes / 7.08x CPU (gated pcsg30 13.66x / 6.83x; f+p+hull 11.04x / 6.84x); all constant factors (log-log beta 0.93-1.08); n17 estimates (validated?)=NO: 0 of 12 Knuth runs (E1/Burns/S007 x base,f+,f+p,pcsg30; L=U-1e-4) validated (1 of 60 repeats has relvar/N<0.1), no estimate reported; 99.9% lower confidence bounds instead: base >= 8.2e14 (E1) / 6.6e12 (Burns) / 1.3e16 (S007), every variant >= 1.4e12 / 2.2e11 / 8.0e12 nodes (>= 95 / 13 / 950 CPU-years) per fixed-angle profile and L; no closure above depth 11-13; exact depth-17 sub-instances: E1 f+ 13.9x / f+p 82x / pcsg30 96x pooled (conservative 8.2x/43x/50x), Burns 9.5x/54x/58x, hard core 5/50, 3/20; median node bound at depths 6-12 about 4.0 (gap to U 0.65-0.7); per-node ms=validation medians base 0.240, f+ 0.208, g+ 0.273, h 0.254, f+p 0.345, pcsg30 0.478, pcs 1.05, hc 0.332, f+hc 0.246, f+p+hc 0.396 | n=17 live: base 0.52-0.56, f+ 0.56-0.68, f+p 1.69-1.84, pcsg30 1.85-3.76, pcs ~37; (h) +0.04-0.05 per call",
 "key_numbers": [
  "f+ 2.98x nodes / 3.23x CPU (validation, FLOAT)",
  "fplus_pcs_B 20.96x nodes / 6.25x CPU",
  "fplus_p_B 9.59x / 7.08x CPU",
  "g+ 1.04x, (g) closure 1.001x",
  "(h) 1.00x, 0 closures in 33 trees and 25,004 n=17 tests",
  "hc 1.37x, f+hc 3.20x, f+p+hc 11.04x",
  "n=17: 0/12 Knuth runs validated",
  "n=17 best-variant lower bounds 1.4e12 (E1), 2.2e11 (Burns), 8.0e12 (S007) nodes at 99.9 %",
  "no n=17 closure above depth 11-13",
  "depth-17 sub-instances pooled: E1 13.9x/82x/96x, Burns 9.5x/54x/58x",
  "median node bound at depths 6-12: about 4.0 (gap 0.65-0.7 to U)",
  "CPU used 4.62 of 10 CPU-h"
 ],
 "next_steps": [
  "Do not pursue the fixed-angle LP cell covering with these node tests (consistent with S2.3 NO-GO); use f+ and chain-aware probing as cheap sound propagators inside contact-graph/KKT enumeration (G5) or word-type certificates (g11) instead.",
  "A test that closes nodes at depth <= 12 must certify about 0.3-0.7 more side length than the LP/chain bounds there; candidates: excising basins with LOCAL-E1, the pocket theorem and the Burns open type, or global (counting) arguments that are not localised to a node box.",
  "If any node test from G6 is used in a proof, re-verify its closures in interval/rational arithmetic (the current re-checks are float).",
  "For any future tree-size question at n=17, report distribution-free lower confidence bounds (DKW / Markov on repeat means) rather than Knuth means."
 ],
 "corrections_to_prior_work": [
  "Draft RESULT (02:11) said all 12 n=17 Knuth runs have relvar/N 0.12-1.00 per repeat; one E1 pcsg30 repeat has 0.096. Corrected: 0 of 12 runs validated, 1 of 60 repeats below 0.1.",
  "Draft E1 depth-17 reductions 8x/68x/76x (seed 5 only) are superseded by seeds 5+7: 13.9x/82x/96x pooled over complete pairs, conservative 8.2x/43x/50x.",
  "The weak Burns reductions reported at depth 15 (1.5x/7x) were a depth effect: at depth 17 Burns gives 9.5x/54x/58x, like E1.",
  "STATE.md timestamp: batch18 was launched at 04:37:55, not 04:40."
 ],
 "summary": "G6 implemented and measured the three requested node bounds on its own copy of the S2.1 fixed-angle LP cell engine; proofs are in tex/g6_node_bounds.tex (English, closed unit squares, contact allowed, angles in (-45,45], S2.1 symmetry rows explicit). (f) The literal chain test, a lower bound of B1's chain bound over the node box exceeding L, is provably vacuous: every point of a node box is a family of unit squares in the container and B1 holds for all such families. A useful chain test must use disjointness. The disjunctive chain test (arcs from the decided face or the union of box-feasible faces, Bellman-Ford propagation) is sound; as a pure closure it gives 1.05x on the 33 validation trees, as box tightening f+ 2.98x (CPU 3.23x), and inside pair-face probing up to 20.96x nodes (best CPU 7.08x with f+p). After g11's news, a node form of the support-potential lemma was proved together with the fact that the node LP with all disjunctive hull facets implies it; partial hull cuts add little (f+hc 3.20x, f+p+hc 11.04x, no CPU gain). (g) The stable-pile normalisation is proved (Phi-minimiser exists, satisfies S1-S3 after relabelling, and (1,1) lies in the cone of every square's contact normals, with S2/S3 as virtual normals); the resulting support closure and essential-contact forcing are sound but weak: 1.001x and 1.04x (max 1.27x), 0.1-0.3 % of n=17 base nodes. (h) The localised S8 charge table closed 0 nodes on all 33 trees and in 25,004 n=17 tests; near-packings of E1/Burns/S007 have table charge about 0.58 M even for point boxes, so (h) is inert where the tree is hard. All gains on n<=10 are constant factors (log-log slope 0.93-1.08). At n=17 (E1, Burns, S007; L=U-1e-4) no Knuth run is in the validated regime (0 of 12; 1 of 60 repeats), so no estimate is reported; distribution-free 99.9 % lower confidence bounds show every variant still needs at least 1.4e12 (E1), 2.2e11 (Burns), 8.0e12 (S007) nodes per fixed-angle profile and L, i.e. 13-950 CPU-years at measured cost. Exact sub-instance runs show the chain-based variants act strongly deep in the tree (depth 17 pooled: E1 13.9x/82x/96x, Burns 9.5x/54x/58x), but nothing closes above depth 11-13, a hard core resists all variants, and a closing-threshold profile shows that at depths 6-12 the median node bound of every variant is about 4.0 (four squares in a row), 0.65-0.7 below U and below even the area bound. Conclusion: consistent with S2.3's NO-GO, node bounds of types (f), (g), (h) do not make the fixed-angle covering feasible; a shallow-node test must gain 0.3-0.7 in side length. Controls: 33/33 per variant, 72/72 n=17 path controls, 197/197 chain closures re-checked by a separate float LP path; nothing is VERIFIZIERT-EXAKT. CPU 4.62 of 10 CPU-h."
}
```
