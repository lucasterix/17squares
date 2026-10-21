<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/wp147-analytic-f0

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f0/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f0/REPORT.md, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f0/clip_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f0/clip_check_out.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f0/REPAIR_CLIP.tex

## Derivation

RESOLUTION: REPAIR. This is WP147 audit item 3 (containment clip), finding 0 of wp147-analytic. The defect is in the wording of the proof: two sentences quantify over too many placements. The Proposition statement, the algorithm, the frozen certificate and the recorded default run are all unchanged. Only item 3 is closed here.

Scope and inputs.
- Objects: WP_THEOREM.tex (sha256 2c37e05a…), wp_verify.py (30cd14c9…) and WP_L1176_256.txt (b91dc884…), all at master commit 04b96a7. I re-hashed all three and they match PROVENANCE.json. Producer: Team B, 58f2fd1.
- Setting: closed unit squares S(c, 2 arctan tau) in [0,L']^2 with L' = 147/32, boundary contact allowed.
- Scales: the certificate has K = 14, so box coordinates are at scale 2^48 (S = 48) and tau at scale 2^46 (T = 46). TM = 1697/4096.

1. The disputed step.
- Section (B) of WP_THEOREM.tex says that "every admissible placement of the box stays in the clipped box", and that an empty clipped box "contains no admissible placement".
- The Proposition proof tracks tau over [0, TM] and repeats that parenthesis.
- The frozen code does the following. Lines 66-73 compute R = floor(2^S r(t0)). Lines 80-85 replace x0 and y0 by max(·, R) and discard the box if x0 > x1 or y0 > y1. Line 162 splits children from the clipped box.

2. Derivation from the definitions.
(i) Containment bound.
- For tau in [0,1), theta = 2 arctan tau lies in [0, pi/2), so cos theta >= 0 and sin theta >= 0.
- The vertex x-coordinates are c_x + (e1 cos − e2 sin)/2 with e1, e2 = ±1. Their minimum is c_x − r(tau), where r = (cos + sin)/2 = (1 − tau^2 + 2tau)/(2(1 + tau^2)). The y-coordinates work the same way.
- So containment in [0,L']^2 gives r <= c_x <= L' − r and r <= c_y <= L' − r.

(ii) Monotonicity of r, without calculus.
- Exact polynomial identity (check P1): (1+2b−b^2)(1+a^2) − (1+2a−a^2)(1+b^2) = 2(b−a)(2 − (1+a)(1+b)).
- Hence r(b) − r(a) = (b−a)(2 − (1+a)(1+b)) / ((1+a^2)(1+b^2)).
- So r is increasing on [0, √2−1] and decreasing on [√2−1, 1).

(iii) Direction of the floor.
- r(t0/2^T) = (2^{2T} − t0^2 + 2^{T+1} t0) / (2(2^{2T} + t0^2)). Numerator and denominator are both positive for t0 < 2^T.
- So the code's integer quotient is floor(2^S r(t0)), which is at most 2^S r(t0).
- Check P4 confirms this on 2,005 dyadic values of t0, including the edge values. That check is a sample; the algebra above is the proof.

(iv) Lemma C (the repaired clip).
- Call (c, tau) required if c lies in [0,L'/2]^2, tau lies in [0, √2−1], and S lies in [0,L']^2. By Lemma d4, only required placements need to be covered.
- Take any box with 0 <= t0 <= t1 < 1 and any rho <= r(t0). A required (c, tau) in the box has t0 <= tau <= √2−1.
- So c_x >= r(tau) >= r(t0) >= rho, and also c_x >= x0. The same holds for c_y. Therefore (c, tau) lies in the clipped box.
- Consequences:
  - Boxes that straddle √2−1 keep every required placement.
  - A discarded (empty clipped) box contains no required placement.
  - A box with t0 > √2−1 contains no required placement.

(v) The TM overshoot.
- (1+TM)^2 − 2 = 4417/16777216 > 0 and TM < 1, so the top-level boxes cover [0, √2−1] in tau.
- The extra range (√2−1, TM] can only cause spurious failures of a run. It can never cause a false acceptance.

3. The original wording is false (exact certificates in clip_check.py).
- C1 re-derives the auditor's example. Take the box [0,L'/2]^2 × [13575/32768, TM], with √2−1 < t0, and the placement c = (r(TM), r(TM)), tau = TM.
  - The placement is contained, and its lowest vertex touches both walls exactly. It lies in the box.
  - r(t0) − r(TM) = (TM − t0)((1+t0)(1+TM) − 2) / ((1+t0^2)(1+TM^2)), about 4.89e-9, which exceeds 2^-48. So the clip removes the placement.
- C2: the box [X, X+1]^2/2^48 × [t0, TM], with X = floor(2^48 r(TM)), is discarded even though it contains that contained placement.
- C3/C4: the same removal happens for tau-intervals that repeated bisection of the default top box [7TM/8, TM] produces: [TM(1−2^-13), TM], and the straddling interval [TM(1−2^-12), TM].
- In every case the removed placement is not required.
- I did not determine whether the recorded traversal actually processed such a box. That is not needed, because Lemma C holds for every box.

4. The repair (drop-in LaTeX in REPAIR_CLIP.tex).
- Step 1: define required placements.
- Step 2: replace Lemma clip by Lemma C (i)–(iii).
- Step 3: in (B), say "every required placement stays in the clipped box; an empty clipped box contains no required placement".
- Step 4: rewrite the Proposition proof to track only required placements:
  - A required placement lies in some top-level box.
  - At each processed box it lies in the clipped box (Lemma C), so that box is not empty and is not discarded.
  - If the box is split, the two halves are subsets of the clipped box whose union is the clipped box, so the placement lies in a child.
  - VERIFIED means every tree is finite with no failed leaf, so the descent ends at a closed box.
  - Every counted point was certified on a clipped ancestor box that contains (c, tau), so by Lemma surely it lies in S. The counted points are distinct. So the weight is at least W0.
- Step 5, comment-only errata in wp_verify.py:
  - Docstring lines 38-40 say r is "increasing in t" and that "admissible placements … satisfy c >= r(t0)".
  - The printed label reads "empty(inadmissible)".
  - These change no decisions. Record them as errata, or fold them into Team B's repaired commit, since editing the frozen file would change its hash.
- The author's own Remark rem:tm already states the correct restricted version. The repair makes (B) and the Proposition consistent with it.

5. Effect on the recorded default run: none. Lemma C holds for every box, so VERIFIED still implies hypothesis (a).

Dependencies still open. The repaired Proposition also depends on:
- item 1: the weight theorem;
- item 2: Lemma d4;
- item 4: Lemma surely and its exact tests;
- item 5: traversal, distinctness, fail and give-up semantics, and WP-1 under the default options;
- item 6: the independent replay of the certificate.

Negative control: 147/32 = 4.59375 < U, so nothing here excludes E1.

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/resolve/wp147-analytic-f0/clip_check.py
- Expected output: 24 PASS lines, then "ALL CHECKS PASS", exit code 0.
- Standard library only (Fraction and integers); no producer code is imported.
- No TeX engine is available, so REPAIR_CLIP.tex was checked structurally only.
- Disclosure: my first draft of check C4 used the wrong constant (0.1414 instead of 1.4142). It failed; the fault was in the test, not the lemma, and I fixed it.
- Files: the harness refused the REPORT.md write, so the full report is in REPORT.txt. The REPORT.md in the directory is only the stale early skeleton.
