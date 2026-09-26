# Result: b5-counting-hypothesis

## label
b5-counting-hypothesis

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting

## milestones
- {"name": "Exact numerics of the coincidence", "reached": true, "detail": "Exact integer comparisons: 461300/99853 < 23099/5000 < 231001/50000 < f(45 deg) = 5/2+3/sqrt2 < 149/32. f(45 deg) - 231001/50000 = 0.00130034; f(45 deg) - 461300/99853 = 0.00152925 (code/exact_numbers.py, data/exact_numbers.txt)."}
- {"name": "Forward test: structural decomposition of the fractional witnesses", "reached": true, "detail": "Covered W1192 (149/32, exact depth), the exact-row 4.645 LP, 5 band witnesses at U, the raster LPs at 4.605-4.66, and E1/Burns/45-deg-chain references. Measured tilt bands, diagonal proximity, STACK/INNER chain-contact motifs and pocket-pose mass (code/analyze.py, code/motifs.py; data/analysis_stats_noraster.json, data/motifs.json)."}
- {"name": "Converse test: fixed 45-deg chain plus fractional rest", "reached": true, "detail": "Conditioned point LP with no symmetry and exact vertex-probe depth rows (code/cond_chain.py). Converged at residual exactly 9 (< 11) for the diagonal-centred chain at 4.625 and for E1's chain geometry rotated to 45 deg at f(45)+0.002 and 149/32. Duals were checked with an independent sampler (code/dualprobe.py) plus a drop-one negative control."}
- {"name": "Fresh exact-depth fractional packing at 4.62-4.63", "reached": false, "detail": "Not cheap: the existing polish2 run needed >770 s and stopped at 16.90 at 4.625. Not attempted."}
- {"name": "Exact (interval) certification of the 9-point piercing sets", "reached": false, "detail": "code/pierce_bb.py (breadth-first float-interval B&B over theta, cx, cy) was aborted after 1.7e7 boxes / 3.7 GB. The explosion comes from the boundaries between the overlap regions of different fixed squares."}
- {"name": "Locate the chain angle where conditioned counting stops excluding (47.5-50.2 deg)", "reached": false, "detail": "The E1-type runs at 47.5 and 50.195 deg and the E1-chain control at U did not converge within 300-330 s: primal 9.0-9.76, sampled duals infeasible. They produced no false certificate (the true value at 50.195 deg and at U is >= 11)."}

## claims
- {"claim": "f(45 deg) = 5/2 + 3/sqrt2 = 4.6213203...; exact order 461300/99853 < 23099/5000 < 231001/50000 < f(45 deg) < 149/32; f(45 deg) - 231001/50000 = 0.0013003.", "status": "VERIFIZIERT-EXAKT", "evidence": "Integer test x < f(45) <=> 2(x-5/2)^2 < 9, e.g. 2*106001^2/50000^2 = 11236212001/1250000000 < 9; 2*(69/32)^2 = 4761/512 > 9. Human proof in the note, Lemma 1.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/code/exact_numbers.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/data/exact_numbers.txt"]}
- {"claim": "Piercing lemma (conditioned weak duality): if weighted points y meet the interior of every free unit square (interior-disjoint from a fixed family F of k squares, inside [0,L]^2) with total charge >= 1, then every packing containing F has at most k + sum y squares.", "status": "BEWIESEN", "evidence": "Pigeonhole: the non-fixed squares have disjoint interiors, so each point lies in at most one of them. Written out as Lemma 2 of b5_counting_note.tex. Adding clique/threshold rows only lowers the conditioned value, so exclusions transfer to threshold counting.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/b5_counting_note.tex"]}
- {"claim": "W1192 (149/32, mass 17.087, the only exact-depth witness near the frontier) is not a 45-deg diagonal chain. Band masses: 43-45 deg 1.46 (a chain needs 3), 34-43 deg 2.36, axis 9.81. The share of tilted mass within 0.3 of a diagonal is 0.36, against a uniform baseline of 0.46 and 1.00 for the 45-deg chain.", "status": "FLOAT", "evidence": "Computed by analyze.py and motifs.py. Chain-end motifs are present: STACK 1.07 (a 40.1 deg square touches a 2-stack corner at mid-face) and INNER 1.12 (squares on the diagonal at |u|~1.37 touch a corner square's inner corner); E1 has 3/2. Tilt histogram over 30-45 deg is broad (0.29, 0.54, 0.76, 0.97, 1.88). Caveat: the near-diagonal statistic also does not separate E1 (0.43) from the baseline, so it only tests the literal 45-deg chain.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/data/analyze_noraster.log", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/data/motifs.json"]}
- {"claim": "The fractional witnesses are not pocket-free. Mass near the D4 images of E1's pocket square 7 is 0.08 in W1192, 0.58 in the exact-row 4.645 LP solution and 0.66 in the E1-profile band witness at U.", "status": "FLOAT", "evidence": "template_overlap in analyze.py with tolerance 0.12 on the centre and 2.5 deg on the signed angle.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/data/analysis_stats_noraster.json"]}
- {"claim": "A 45-deg diagonal chain (2-stack, three 45-deg squares, corner square) with the other squares placed only fractionally reaches at most 15 < 17. The conditioned point-LP residual is exactly 9, at L = f(45)+0.002 = 4.62332 (E1-type offsets) and L = 4.625 (diagonal-centred), and also at 149/32 (E1-type).", "status": "FLOAT", "evidence": "Primal 9.000 with exact vertex-probe depth 1. The dual is 9 unit points. Min charge is 1.000 over 1.6e7 internal and 1.2e7 independent random free poses (dualprobe.py, separate SAT/charge code). Negative control: dropping any one of the 9 points exposes a charge-0 free square. Deep-run hashes: 56d393b3... and 85ce6fe6.... Caveat: the first chain45-A dual had a thin hole found at 1.2e7 samples; deep re-pricing found a new dual with the same value 9. Piercing is sampled, not exact.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/data/cond_e1type6_4.62332_v45.000_deep.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/data/cond_chain45_4.62500_v0.207_0.000_0.000_deep.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/data/dualprobe_deep_e1type45.log", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/data/dropcheck_e1type45_deep.log"]}
- {"claim": "At L = U the 45-deg chain conditioned residual is still 9.", "status": "OFFEN", "evidence": "The primal stays 9.000 for both placements, but the duals did not certify: sampled min charge 0.80 (bound 11.29) and 0.00.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/data/deep_e1type45_U.log", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/data/deep_chain45A_U.log"]}
- {"claim": "Hypothesis 'counting sees the chain, not the pocket', in the operational form: the frontier ~4.620 ~ f(45 deg) because near-17 fractional packings there are a 45-deg chain plus a fractional rest.", "status": "WIDERLEGT", "evidence": "Refuted at FLOAT level, not rigorously. (1) The witnesses are not 45-deg chains. (2) Once a 45-deg chain is fixed, even pure point counting excludes it with a margin of 2 squares; threshold counting does at least as well. So counting sees the chain and removes it, and the stall at 4.620 cannot come from 45-deg-chain configurations.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b5-counting/b5_counting_note.tex"]}
- {"claim": "The proximity 231001/50000 ~ f(45 deg) (difference 0.0013) is a numerical coincidence. The counting frontier is set by fractional smearing (half-weighted interleaving near walls and corners), not by a rigid chain.", "status": "VERMUTUNG", "evidence": "Follows from the two FLOAT results above. No R1 (threshold) primal witness was available.", "files": []}

## open_issues
- Exact certification of the 9-point piercing sets is unfinished: code/pierce_bb.py exploded (breadth-first). Needs depth-first search plus a union-of-overlaps test, for example exact octagon/Minkowski arithmetic per theta cell as in the repo's sweep kernels.
- Only 2 placements of the 3-parameter 45-deg chain family (offsets v1, v2, v3 and end slack) are decided. The chain45-B run (v = 0.707, 0.354, 0) did not converge: 8.25 / 8.5.
- The conditioned LP along E1-type chains at 47.5-50.2 deg did not converge within 300 s. It is unknown where the residual reaches 11, i.e. how close conditioned counting gets to E1's tilt.
- At L = U the 45-deg residual is primal 9, but the duals are not certified.
- No fresh exact-depth fractional packing at 4.62-4.63 was computed (too expensive). The forward test rests on one exact-depth witness at 149/32 and several band witnesses at U. Fractional optima are highly non-unique, so one witness is not canonical.
- No threshold/clique (R1) primal witnesses exist. The forward test used pure-point witnesses only; the converse result transfers to threshold counting by monotonicity.
- All sampled dual checks are FLOAT: a thin hole was found in one dual at 1.2e7 samples.

## summary
Question: does counting (point or threshold certificates) stall at about 4.620 (R052 231001/50000; Kleddamag 461300/99853) because it sees the diagonal chain but not the pocket? The trigger was the proximity to the pocket-free chain value f(45 deg) = 5/2 + 3/sqrt2 = 4.6213203. The comparison is exact (VERIFIZIERT-EXAKT): f(45) - 231001/50000 = 0.0013003 > 0.

I ran two tests.

(1) Forward: are the fractional witnesses chain-like? I decomposed the fractional witnesses by orientation, position, chain-contact motifs and pocket-pose mass:
- W1192 at 149/32 (the only exact-depth pure-point witness near the frontier, mass 17.087);
- the exact-row 4.645 LP solution (16.33);
- five band-constrained witnesses at U;
- the raster LPs at 4.605-4.66;
- E1, Burns and 45-deg-chain D4 averages as references.

W1192 has:
- axis mass 9.81, 34-43 deg 2.36, 43-45 deg 1.46 (a 45-deg chain needs 3);
- tilted mass within 0.3 of a diagonal 0.36, against a uniform baseline of 0.46 and 1.00 for the chain.

It does contain chain ENDS:
- a 40 deg square on the medians whose face touches a 2-stack outer corner at mid-face (STACK 1.07);
- about 45 deg squares on the diagonal at |u|~1.37 touching the corner square's inner corner (INNER 1.12; E1 has 3/2).

The tilt distribution over 30-45 deg is broad, and pocket-pose mass is present (0.08 in W1192, 0.58 in the 4.645 LP, 0.66 in the E1-profile witness at U). So the witnesses look like smeared E1/Burns mixtures, not a pocket-free 45-deg chain (FLOAT).

(2) Converse, the decisive test: can a 45-deg chain have its other squares placed only fractionally? I fixed an integral chain: the 2-stack [0,1]^2 and [0,1]x[1,2], three 45-deg squares face-to-face along u from the stack corner (1,2), and the corner square. I then solved the fractional packing LP of the complement with exact vertex-probe depth rows and no symmetry.

Two placements converged to exactly residual 9, each with a dual of 9 unit points (a piercing set):
- E1's own chain geometry rotated to 45 deg, at L = f(45)+0.002 and at 149/32;
- the diagonal-centred chain at 4.625.

Checks on these duals:
- min charge 1.000 over 1.6e7 internal and 1.2e7 independent samples (separate SAT/charge code);
- negative control: dropping any single point exposes a charge-0 free square;
- a thin hole in the first diagonal-chain dual was found at 1.2e7 samples; deep re-pricing gave a new dual with the same value 9.

By the piercing lemma (BEWIESEN, pigeonhole) this means at most 6+9 = 15 < 17 (FLOAT, because piercing is sampled, not exact). Pure point counting therefore excludes the 45-deg chain with a margin of two squares, and threshold counting does at least as well.

At U the primal stays 9, but the duals did not certify. The controls (E1's own chain at U; E1-type at 50.195 deg) did not converge, but produced no false certificate.

Verdict: the hypothesis is NOT SUPPORTED. In its operational form it is WIDERLEGT at FLOAT level. Counting sees the 45-deg chain and kills it, so the 4.620 stall is not a chain phenomenon. The proximity to f(45) is probably a coincidence (VERMUTUNG).

Unfinished:
- the exact piercing check: the interval B&B was aborted after 1.7e7 boxes (3.7 GB);
- a scan over chain placements;
- convergence at 47.5-50.2 deg;
- a fresh exact-depth witness at 4.62-4.63;
- R1 primal witnesses.

Everything is in the label directory: STATE.md, the LaTeX draft b5_counting_note.tex, code/, data/, and MANIFEST.json with 69 SHA-256 hashes.

## key_numbers
- f(45 deg) = 5/2+3/sqrt2 = 4.621320343559643; f(45) - 231001/50000 = 0.00130034 (exact sign); f(45) - 461300/99853 = 0.00152925
- min f = 4.5615528 at 31.367 deg (FLOAT)
- W1192 @149/32: mass 17.087; axis 9.81 | 2-15: 1.72 | 15-34: 1.74 | 34-43: 2.36 | 43-45: 1.46
- W1192: tilted near-diagonal share 0.358 vs baseline 0.456 (E1 0.43, Burns 0.33, 45-chain 1.00)
- W1192 motifs: STACK 1.07, INNER 1.12 (E1 3/2); corners 3.30 (0.826 each); 2-stack partners 3.90; pocket-pose 0.084
- Pocket-pose mass: exact-row 4.645 LP 0.58; E1-profile witness at U 0.66
- Conditioned residual, 45-deg chain: 9.000 at L = 4.62332 (E1-type), 4.625 (diag-centred), 149/32 (E1-type): total <= 15 (FLOAT, sampled duals of 9 unit points)
- At U: primal residual 9.000, duals not certified (min charge 0.80 / 0.00)
- Controls not converged: E1 chain at U 9.76 (true >= 11); E1-type 50.195 deg 9.75; E1-type 47.5 deg 9.0 (dual infeasible)

## next_steps
- Make the 9-point piercing of the E1-type 45-deg chain exact. Use a depth-first interval B&B over (theta, cx, cy) with a union-of-overlaps test, i.e. exact octagon arithmetic per theta cell, reusing the repo's sweep kernels. That would upgrade 'a 45-deg E1-type chain allows at most 15 squares near f(45)' to VERIFIZIERT-EXAKT.
- Scan the E1-type chain family theta in [45, 50.2] deg with better pricing (warm start from the E1 remainder and D4 images of W1192, 1e7-sample fallback) to find theta* where the conditioned residual reaches 11. This gives a conditioned-counting route to MAX-TILT (tilt <= 39.805 deg).
- Scan the 45-deg chain placement family (v1, v2, v3, end slack) for robustness of the residual-9 result.
- Only if a strand needs it: compute a converged exact-depth R1 (points plus 2-of-3) witness at 4.62-4.63 to recheck the forward test beyond pure-point witnesses.

## route_assessment
Chain forcing stays alive as a route, but the proposed link to global counting does not hold. Global counting does not stall because of the chain. Conditioned counting, however, is a sharp tool once a chain is fixed.

Evidence for the route:
- Fixing an integral chain at 45 deg drops the complement's fractional capacity to exactly 9, against 11 needed, with an integral 9-point piercing dual. This margin of two squares is large.
- The mechanism is geometric. A chain at block direction theta splits the container into two wings. Rotating the chain from 50.2 deg (E1, wings hold 4 + 7) to 45 deg shrinks the lower-right wing to at most 5 in the LP.
- This suggests a WING-CAPACITY lemma: for an E1-type chain at theta <= theta0, the wings hold at most 10 squares. Combined with chain forcing L >= f(theta) (f is increasing in theta above 31.4 deg), it would give L >= f(theta0), which is exactly the MAX-TILT direction.

Evidence against, or open:
- The LP did not converge at 47.5 and 50.2 deg, so it is unknown how close to E1's theta = 50.195 deg conditioned counting still excludes. The margin at 45 deg is 5.2 deg of tilt away from E1.
- The piercing is only sampled; one hole was already found and repaired.
- The chain itself must first be forced by other means, since counting does not see it globally.
