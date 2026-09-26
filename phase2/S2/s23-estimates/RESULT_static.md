# RESULT p2-s23-estimates (plan item S2.3: stage-0 cost estimates, variants a-e, GO-evidence protocol)

Directory: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s23-estimates`, 26/27 Sep 2026.
Everything in this file is **FLOAT** (a cost pilot with a floating-point engine; no estimate is a bound), except
where a line carries another label.  The one distribution-free statement used for the No-Go side is the Markov
lower bound of S2.1 (Lemma 2b, BEWIESEN): with R independent N-dive Knuth estimates X_r, |T| > min_r X_r / 2 with
probability >= 1 - 2^-R (it needs only that the dives sample the same tree as a complete search; checked by
regression/replay tests, not proved for the float engine).

## Instrument
- S2.1 engine and estimators, copied byte-identically (`s21_copy/`, `code/engine.py`, `code/estimator.py`;
  SHA-256 equal to S2.1's MANIFEST: engine.py 762ad329...c9c, estimator.py b9caf37e...686, profiles.json
  37e38764...f87).  S2.1's files were not modified.
- `code/engine23.py`: subclass Engine23 (same node evaluation; adds the chain-first rule (e), path dives, subtree
  DFS, exact state save/restore for SS, max-margin LP slack).  Regression (tests23.py, exit 0): identical complete
  trees (10 / 1 800 / 12 548 nodes) and 30 identical n = 17 dives against S2.1's engine.
- Estimator: Knuth, uniform child, N dives per estimate, R independent repeats (SeedSequence seeds), as validated
  in S2.1 (N = 1e4).  Validity per S2.1 RESULT section 3.3: relvar/N < 0.1 = typical estimate; otherwise at best a
  LOWER-biased indication (Knuth median ratio 0.6 at relvar/N in [1,10), 0.4 at [10,30)).
- Charge engine for (d): S8's own exact engine (cert_a.py, engine_a.py, charge_engine.py; copied unchanged into
  `code/s8_copy/src`), data Kleddamag v1.1.0 (MIT licence, Copyright (c) 2026 Kleddamag and contributors;
  certificate SHA-256 5f4f0988...8dda; licence text `code/s8_copy/data/KLEDDAMAG_LICENSE`).

## Patterns (fixed angle profiles, signed, one D4 normal form: angles in (-45, 45], profile fixed up to a -> -a)
| pattern | exact multiset (deg) | source | own float optimum / anchor |
|---|---|---|---|
| E1 | 10 x 0; 6 x -39.8049589797678 (block, = theta0 - 90); 1 x +36.62378638344659 (square 7) | S2.1 profiles.json (phase1/shared/e1_exact.json) | U = 4.675530093604551 |
| Burns | 11 x 0; 6 x +39.63188122755317 | S2.1 profiles.json (basins_all.json[1]) | L_B = 4.677648294965 |
| S007 | 9 x 0; 6 x +41.92759036707054; 1 x +37.40982849298279; 1 x +21.6009612978844 | S2.1 profiles.json (basins_all.json[7]) | 4.681689518562 |
| cross_pert | frame ring of the 4x4 grid, counter-clockwise from the bottom-left corner, alternately +2, -2 (6 x +2, 6 x -2); s(5) corner squares BL, BR, TR, TL = +1, -1, +1, -1; s(5) centre square 44 (= 45 - 1). Multiset {+2: 6, -2: 6, +1: 2, -1: 2, 44: 1}, 5 classes, not mirror-symmetric mod 90 | construction (`code/profiles23.py`) replacing the exact cross 16 x 0 + 1 x 45 (excluded at L <= V by the repo's F15) | LP-polished local optimum of the construction 4.775507272632 (an upper bound on the profile optimum; FLOAT) |
| Trump11 (n = 11 calibration) | 6 x 0; 5 x -40.1819372903297 | S2.1 | s11 = 3.877083590022815 |

Symmetry rows (S2.1 Lemma 1): K* = smallest class (E1: square 7; Burns: the tilted class; S007: 37.41; cross_pert: the
44-degree square); (S3) applies to none of the four n = 17 patterns.

## Variants (all use S2.1's violated-restricted fail-first rule `failfirst_viol` unless (e) is on)
- (a) base: LP + FBBT propagation, `failfirst_viol`.
- (b) word closure (open forcing cells, `closures23.WordCellClosure`; soundness Lemma 3 of `tex/s23_closure_lemmas.tex`):
  - E1: E1 contact word = all 20 contacts of E1 among the 16 non-rattler squares (candidates = tight faces), bound =
    word-LP value 4.6755300936046 = U (FLOAT); this is the fixed-angle form of the E1 type (pocket theorem type)
    together with the LOCAL-E1 neighbourhood information (the word forces E1's contact graph);
  - Burns: S4's 11 links L1..L11 in tree form at the exact Burns angles (all relative link angles and frame tilts 0),
    mapped onto our anchor by the D4 element rot90*refl, bound L_B (Burns word theorem, BEWIESEN at exact angles);
  - a node closes if some rotation image and injective class-respecting role assignment put every link's box range
    of Delta strictly inside its open cell (margin 1e-9).
- (c) ball closure (S2.1 design, hypothetical for r > 0.01): all 13 E1 core boxes inside [t_k - r, t_k + r]^2 for a
  rotation image of E1 centred in [0, L]^2; r in {0.01, 0.03, 0.05}.
- (d) static charge table: exact frozen-weight minima (Kleddamag v1.1.0 weights, S8 engine) on a 64 x 64 grid of
  closed cells of each interval envelope, per profile angle and per T = L; node closes iff sum_i m_i > M
  (soundness Lemma 5 of the tex note).  Control anchor at T = 4.640020: root closes for every pattern.
- (e) chain first (`Engine23(branch='chainfirst_viol')`): among the pairs violated at the LP vertex, first 'stack'
  pairs (both in the block class) with a box-feasible face of normal +-u, then 'corner' pairs (one block square),
  then the base rule.  u = chain direction: E1 50.195 deg (chain lemma direction theta0), Burns 39.632 deg (S4 chain
  3|14|1|4|6 mapped to our frame), S007 41.928 deg (block normal with the largest spread of block centres);
  cross_pert: block := the 12 frame squares, u := axis directions (tolerance 3 deg) -> 'ring first'.
- comb: all cuts applicable to the pattern at once: E1 b + c(r = 0.03) + d + e; Burns b + d + e; S007 and
  cross_pert d + e.
