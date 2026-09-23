<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/wp147-analytic-f2

- resolution: **repair**
- severity_if_defect: proof-gap
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/WP147_ARTICLE_REPAIR.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/wp_results_lower_PROPOSED.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/check_article_repair.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/check_article_repair_out.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/info_frozen_copy/wp_verify.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/info_frozen_copy/tiny_1_10_1_0.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/info_frozen_copy/run_grid0.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/info_frozen_copy/run_default.txt

## Derivation

RESOLUTION: REPAIR (wp147-analytic-f2; object: wp147-analytic finding on audit item 7 and brief item 6, verdict REPAIRABLE)

As written, WP_THEOREM.tex does not prove s_17 >= 147/32. I supply an explicit repair (R1-R6) and prove it is enough (Theorem suff in WP147_ARTICLE_REPAIR.tex). After the repair, the article proves "(C) => s_17 >= 147/32". (C) is the named certificate-check premise. The 147/32 claim is NOT refuted, and no method ceiling is needed.

PINS (my own sha256 of the git blobs): wp_verify.py 30cd14c9...f6836, WP_THEOREM.tex 2c37e05a...0b860b0, WP_L1176_256.txt b91dc884...5d588f. Each equals PROVENANCE.json, MANIFEST.json, the 58f2fd1 blob and the 04b96a7 blob. The auditor's claim is confirmed.

DEFECTS, each checked exactly:
- D1: The three \input targets wp_results_{lower,ceiling,structural}.tex are absent from the whole tree at 58f2fd1 and at 04b96a7. The text contains no 147, 1176, 4.59375, 1848, 75264, total or hash, so the theorem is never stated.
- D2: There is no certificate identity.
- D3: The Proposition "prints VERIFIED => (a),(b)" has no hypotheses and is false. Counterexample: certificate "1 10 1 0" with --grid 0. Frozen lines 274-280 create no task and line 307 prints VERIFIED, yet [0,1]^2 in [0,5]^2 has weight 0 < W0 = 1, and E1 is a packing at U < 5. The same holds for --tgrid 0 and --maxfail 0 (line 290). I also ran the --grid 0 case on a hash-checked copy, for information only; with default options the same certificate is rejected.
- D4: The (B) sentence "every admissible placement of the box stays in the clipped box" and the proof's tracked interval tau in [0,TM] fail when t0 > sqrt2-1. Counterexample: t0 = 13575/32768, with (t0+1)^2 > 2 and t0 < TM. The placement c = (r(TM), r(TM)), tau = TM is contained, but floor(2^48 r(t0))/2^48 > r(TM), so the clip removes it. A second example uses a top box's x-range. Neither box is claimed to occur in the recorded run.
- D5: The proof never shows that the counted points are distinct.
- D6: The title claims "a certified ceiling" whose witness file is missing. The lower-bound chain refers only to lem:shrink, thm:weights, lem:d4, lem:clip and lem:surely, and to no ceiling or structural label.

REPAIR:
- R1 rewrites (B) with rho(t0) = floor(2^S r(t0))/2^S <= r(t0). A REQUIRED placement is one that is contained, has c in [0,L'/2]^2 and tau in [0,sqrt2-1]. When t0 <= sqrt2-1 every required placement stays in the clipped box; when t0 > sqrt2-1 the box holds none.
- R2 weakens the hypothesis of lem:d4 to tau in [0,sqrt2-1]. Its existing proof already ends there.
- R3 replaces prop:verifier with two propositions:
  - Prop closing: if every top box of the tiling (g, tg >= 1) has a closing tree, every required placement has weight >= W0. In a closing tree, children lie inside the parent's clipped box and cover it, candidate lists shrink by the certified points, certified points pass the exact tests on the clipped box, and every leaf is empty or closed. Proof: the top boxes cover the domain. r is nondecreasing on [0,sqrt2-1], so c >= r(tau) >= r(t0) >= rho and each placement stays in each clipped box. It descends to a closed leaf, and the certified sets along its path are pairwise disjoint.
  - Prop verifier: under the hypotheses grid, tgrid, maxfail >= 1, nsq = 17, CPython, exit 0 and VERIFIED, the frozen code yields (A), (b) and a closing tree for every top box. This follows from frozen lines 66-73, 76-145, 148-196, 215-243 and 264-308: every break follows fails.append, main breaks only when len(fails) >= maxfail >= 1, and the children [a,m], [m,b] cover [a,b]. D3 shows these hypotheses are necessary for the frozen file.
- R4 is a drop-in results file (wp_results_lower_PROPOSED.tex). It gives the identity: K=14, Lint=75264, W0=10^9, n=1848, L'=147/32, 227 orbits of size 8 and 8 of size 4, total 16,973,646,912, slack 26,353,088. It adds Theorem thm:147, the status of (C) and the replay command.
- R5 moves the ceiling and structural sections to a separate note or a "not used" appendix, and retitles the article.
- R6 is wording only.

SUFFICIENCY: after R1-R6, every step is one of three kinds:
1. A lemma of the article. I re-derived all of them: shrink, weights, d4, clip, surely (fixed corners, exact quadratic criterion, equality accepted), closing and verifier.
2. An exact integer identity about the certificate.
3. The premise (C).

The recorded run used the argparse defaults 16/8/1/17 (lines 249-254), so Prop verifier applies. R4 fixes D1 and D2, R3 fixes D3, R1-R3 fix D4, Prop closing fixes D5, and R5 fixes D6. I also checked the auditor's claim that its conditional English proof is complete, and found no gap.

REMAINING:
- (C) rests only on master's execution record. The record is self-consistent: R - Rem = 2(374871+909+0) - 749512 = 2048, the number of top boxes. It is still not independent. The actual certificate verdict waits for the independent replay (wp147-kernel/shards/merge); the merge has not delivered.
- WP-1 against a pinned repaired commit waits for B-20260923-003.
- Master acceptance, G and the Lean objective remain open. 147/32 < 4.6755 < U, so E1 is not excluded.

REPLAY: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/check_article_repair.py prints "checks: 35 failures: 0" and "ALL ARTICLE-REPAIR CHECKS PASSED". The LaTeX was checked for structure only; no TeX engine is available.

The full report text is in REPORT.txt; the harness refused REPORT.md.
