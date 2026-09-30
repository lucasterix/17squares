# RESULT sb2-cert: SEMI-Burns, part 2 (exact certification engine)

- **Dir:** /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb2-cert
- **Time:** 30 Sep 2026, 14:56 – 20:15 CEST
- **CPU:** about 3.1 CPU-h of the 5 CPU-h cap, all at nice 19 with one compute process at a time.
  - producer 4634 CPU-s;
  - checkers 2648 CPU-s;
  - the rest is probes, NLPs, aborted layers and controls.
- **Alert:** none. No packing of 17 squares below U was found or computed. The only sub-U objects are FLOAT 8-square
  sub-packings, which are not packings of 17 squares.
- **Manuscript:** tex/semi_burns.tex, compiled to tex/semi_burns.pdf with `tectonic -C`, exit 0.
- **MANIFEST.json:** SHA-256 of all code, specs, manifests and logs, plus a combined hash per certificate directory.

## Gate report

SB2 gate:

- **Method chosen:** (c) g10 chain certificates applied to the POCKET sub-packing.
  - The pocket is {3,14,11,10,16,13,9,4} in F2 labels.
  - The other 9 squares are dropped by the sub-packing lemma.
  - The pocket is tiled by adaptive binary parameter trees over sb1's 'pslide' chart. Its parameters are the collective
    block rotation beta and the slides of 14 along u, 4 along v and 16 along x.
- **Certified radius (r_p, r_a):** five layers.
  - A = (0.05, 1 deg), beta in [-3.5, +0.25] deg, slides s14 [-0.15, 0.05], s4 [-0.26, 0.05], s16 [-0.08, 0.05].
  - B = (0.05, 1.5 deg), beta in [-1, -0.5].
  - C = (0.05, 2 deg), beta in [-3, -1].
  - E = (0.06, 1 deg), beta in [-1.5, -0.25].
  - F = (0.06, 1 deg), beta in [-3, -1.5].
  - B, C, E and F use the family-extent slides s14 [-0.13, 0.03], s4 [-0.235, 0.01], s16 [-0.06, 0.02].
- **Margin:** L > L* = 4675540093604551/10^15 >= U + 1e-5. Exactly, L* - U_hi - 1e-5 = 4.8e-17.
- **Certificates, checker and negative controls:**
  - 747 leaf certificates over 680 root cells, with 0 open.
  - g10's independent checker check_chain.py accepts 747/747.
  - The new independent cover checker check_cover.py exits 0 on all 5 layers. It checks the tiling and the containment of
    every chart piece in its certificate box, with positions in exact rationals and angles in mpmath.iv and in flint arb.
  - Negative controls: 75/75 as expected, 15 per layer.
  - Producer non-vacuity holds: the Burns cell does not close at target L_R + 1e-4.
- **Free squares:** handled by dropping them (sub-packing lemma). No slot lemma is needed. The theorem holds wherever the 9 free
  squares are: rattlers, chain slides, 2-stack, alternative chain realisations.
- **Band covered:** yes for the collective block rotation in [-3.5, +0.25] deg. With r_a the block angles range over
  [-5, +1.25] deg around Burns.
  - FLOAT: all 207 sb1 family members with L-T < 0.01 lie inside the union of the layers (88/88, 68/68, 51/51 by bin), and
    50/92 of those with L-T in [0.01, 0.03).
  - Not covered: beta > 0.25 deg (the chain binds there and is free in the chart), beta < -3.5 deg (the E1 branch), and
    r_p >= 0.075.

## What is proved

**Theorem (SEMI-Burns, pocket form; tex Theorem 2).** Status: BEWIESEN modulo VERIFIZIERT-EXAKT.

*Statement.* Let P be a packing of n >= 8 closed unit squares in [0,L]^2 (in particular n = 17). Suppose that for some
g in D4 (acting on [0,L]^2), some injective labelling pi of the pocket K, and some layer X in {A, B, C, E, F}, the poses
of the pocket lie in the chart set C_X of Definition 1:

- positions are compared with the exact Burns F2 reference, anchored at the corner (0,0);
- 14, 4 and 16 each have their slide interval, widened by ±r_p;
- the other pocket squares lie within ±r_p;
- block angles are within r_a of theta_ref + beta for some beta in I_beta;
- frame angles are within r_a of theta_ref, modulo pi/2.

Then L > L* >= U + 1e-5.

*Hypotheses.* None on the free squares, none on L, and no Kleddamag bound.

*Proof.*

1. The sub-packing lemma (BEWIESEN) reduces the claim to the 8 pocket squares.
2. The cover lemma (VERIFIZIERT-EXAKT by check_cover.py): the parameter trees tile I_beta × I_14 × I_4 × I_16. Every leaf's
   chart piece lies in its certificate box B_0.
3. The chain lemma: g10 Theorem CHAIN with Lemmas OCT, WALL, CHORD, PAIR-LIN, PAR2, FORCE and TIGHT (BEWIESEN in
   g10-local-tables, valid for any n), with every instance re-verified by check_chain.py. In every B_0 there is no 8-packing
   with side <= L*.

**Handover (for the frame programme).**

- *Centred placement* (BEWIESEN, tex Section 8). For P with side L in [L_min, T], the translate P + ((T-L)/2)(1,1) is a
  packing in [0, (T+L)/2]^2 with (T+L)/2 <= T < L*. The theorem therefore applies to it. The transfer loss from stretched
  coordinates is at most (T-L_min)(T-1)/(2T) = 0.0061; anchored placement would cost 0.0139. This step uses Kleddamag's
  L_min (EXTERN).
- *Exact handover test:* code/sb_handover.py. It searches D4 and injective labellings, checks positions in exact rationals
  and angles in arb and iv, and requires a common beta for the block squares.
- *Converter:* code/bnb2_to_node.py converts untied bnb2 nodes.

## Key numbers

**Layers.** The CPU-s columns are producer / checker (user).

| Layer | Spec | (r_p, r_a) | beta (deg) | Roots | Leaves | Open | check_chain | CPU-s |
|---|---|---|---|---|---|---|---|---|
| A | v3 | (0.05, 1) | [-3.5, 0.25] | 240 | 249 | 0 | 249/249 | 895 / 643 |
| B | v5 | (0.05, 1.5) | [-1, -0.5] | 40 | 40 | 0 | 40/40 | 316 / 194 |
| C | v6 | (0.05, 2) | [-3, -1] | 160 | 218 | 0 | 218/218 | 2767 / 1338 |
| E | v8 | (0.06, 1) | [-1.5, -0.25] | 120 | 120 | 0 | 120/120 | 408 / 289 |
| F | v9 | (0.06, 1) | [-3, -1.5] | 120 | 120 | 0 | 120/120 | 249 / 177 |

**Interface study (FLOAT sampling, exact verdict per node).** Grid nodes are built around the 207 family members with
L-T < 0.01. Pocket-square cells have width W; angle cells are 1 deg with a 0.5 deg offset; the conversion uses the centred
placement.

| W | Nodes handed over |
|---|---|
| 0.05 (standard 2c) | 146/207 |
| 0.04 | 172/207 |
| 0.025 | 182/207 |

With 1-degree cells aligned to integer degrees the counts are 176/207 at W = 0.025 and 0/207 at W = 0.05, even with
layers E and F. This is an alignment artefact:

- frame squares at theta ≈ 0 fall into [0, 1] or [-1, 0] deg;
- these cells exceed r_a = 1 D, which is just below 1 deg, in layers A, E and F;
- a layer with r_a slightly above 1 deg (for example 1.05) would remove this.

The frame programme's tan-half-angle cells are not aligned to integer degrees, so the offset grid is the representative
case.

**Engine comparison on small balls (FLOAT classification; each closure has an exact certificate).**

- g10 pocket only, target U_hi:
  - (0.05, 1 deg) closes with one chain in 0.9 s;
  - (0.1, 0.1 deg) closes with one LP in 0.1 s;
  - (0.2, 0.1 deg) and (0.1, 0.25 deg) stay open, because options are unforced at large r_p;
  - (0.05, 1.5 deg) at beta = 0 stays open (-1.5e-4 at 60 evaluations).
- g10 all 17 squares:
  - (0.05, 1 deg), (0.05, 1.5 deg) and (0.03, 2 deg) each close with one chain in 3–8 s;
  - (0.1, 1 deg) and (0.05, 2 deg) stay open;
  - with the 9 loose squares widened to (0.1, 5 deg), a (0.05, 1 deg) core stays open (-1.2e-3).
- S4.2 open type (Burns word, positions free under cells) has window 0.1 deg. The FLOAT limit of that relaxation is 0.22 deg
  common and 0.449 deg per direction (S4 scout).
- S1.3 node system: not ported. It is built for margin 0 (growth function, STRUT/SLIDE lemmas); a positive margin does not
  need it.

**FLOAT falsifier (sb1's NLP with N = 8, restricted to the pocket).** Minimal L - U inside the chart:

| Layer | Starts | min L - U |
|---|---|---|
| A | 200 | 8.27e-4 |
| B | 60 | 1.03e-3 |
| C | 60 | 1.03e-3 |
| E | 60 | 1.27e-3 |
| F | 60 | 2.82e-3 |

All values are well above the certified 1e-5. The minimiser is a collective block rotation to beta + r_a.

**Limits of the pocket (FLOAT).**

- Pocket alone at (0.05, 1 deg), beta = 0: min L ≈ U + 1.0e-3, reached by a collective rotation of +1 deg.
- The basin-stressed 8-set of g10 (stressed.json) with free angles: L_B - 7.8e-3 < U. It is not a valid core.
- Excluded corners (not claimed): s16 < -0.064 and s4 < -0.208 at beta <= -2.5 deg with r_a = 2 deg; beta in [-4, -3.5] with
  r_a = 1 deg (deficits 1.4–2.9e-3, towards the M2/L3/E1 axis); r_p = 0.075 at beta in [-0.25, 0] (deficits 8e-4 to
  5.9e-3); r_a = 3 deg.

## Claims

| Status | Claim | Evidence | Files |
|---|---|---|---|
| BEWIESEN mod VERIFIZIERT-EXAKT | SEMI-Burns (pocket form): every packing of n >= 8 unit squares whose pocket lies (after D4 and relabelling) in one of the certified layers A, B, C, E or F has L > 4675540093604551/10^15 >= U+1e-5. No hypothesis on the 9 free squares, on L or on Kleddamag. | Sub-packing lemma. g10 CHAIN theorem, instances accepted by check_chain.py 747/747. check_cover.py exits 0 on 5 manifests: tiling and containment, positions exact, angles in iv and arb. | tex/semi_burns.tex; data/spec_v{3,5,6,8,9}.json; data/manifest_v*.json; certs/v{3,5,6,8,9}/; logs/check_v{3,5,6,8,9}.log |
| VERIFIZIERT-EXAKT | Negative controls behave: 75/75 over 5 layers. Chain tampering is rejected (target raised to 4.68, tightening bound, B0 enlarged, next box shrunk, multiplier halved, final removed). Cover tampering is rejected (root removed, r_a +10%, r_p +10%, beta range extended, certificates swapped, reference SHA, target claim). The positive controls pass. | code/nc.py exit codes. | runs/nc_v{3,5,6,8,9}/nc_results.json |
| VERIFIZIERT-EXAKT | Producer non-vacuity: the Burns-centred cell does not close at target L_R+1e-4. Burns F2's pocket is a genuine 8-packing inside it. | tile.py ncp (40 evaluations, open) | runs/ncp.jsonl |
| VERIFIZIERT-EXAKT | Exact handover tests, 13/13 as expected. | See the handover detail below. | code/sb_handover.py; runs/handover/ |
| BEWIESEN | Centred-placement transfer: P+(T-L)/2 is a packing in [0,(T+L)/2]^2 with (T+L)/2 <= T < L*, and the transfer loss is <= 0.0061. | tex Section 8 | code/bnb2_to_node.py |
| FLOAT | Family coverage: the union of layers contains 207/207 sb1 family members with L-T < 0.01 and 50/92 in [0.01, 0.03). | sb1 gauge.py, read-only | code/famcov2.py; runs/famcov_union.json |
| FLOAT | Interface: grid nodes handed over: 146/207 at W = 0.05 (standard 2c cells), 172/207 at 0.04, 182/207 at 0.025. | famnodes.py; exact verdict per node | runs/famnodes_all.jsonl |
| FLOAT | Engine comparison: the g10 pocket sub-packing reaches (0.05, 1–2 deg) with beta + r_a <~ 1.25 deg. S4.2's open-type relaxation is limited to about 0.2–0.45 deg. S1.3 is not needed for a positive margin. | probes | runs/probe_batch*.jsonl, runs/ptube_batch1.jsonl, runs/tile_x*.jsonl |
| FLOAT | Pocket-only NLP falsifier: min L - U over the charts is 8.3e-4 (A), 1.03e-3 (B, C), 1.27e-3 (E) and 2.82e-3 (F), all above 1e-5. | code/pocket_nlp.py (copy of sb1's NLP with N = 8) | runs/pocket_nlp_v*.json |
| FLOAT | The atlas basin's g10-stressed 8-set is not a rigid core with free angles: 7.8e-3 below L_B within (0.05, 1 deg). The S4 pocket loses only 1.1e-3. | rigid_nlp.py, rigid2.py, defmode.py | code/ |
| OFFEN | sb1's recommended ball SB-rec (r_p 0.15, r_a 2 deg, beta in [-6, 3] deg). | The pocket alone cannot carry it. It needs the chain squares (1, 6, 8), probably with a slot hypothesis, and handling of beta > 0.25 deg and r_p >= 0.075. | none |
| VERMUTUNG | With the chain squares 1, 6, 8 in sb1's slots added as boxed squares, beta up to about +3 deg becomes certifiable. | The chain bound f(b) binds there (sb1 profile). S6's slot angle range is wide. | none |

Handover detail for the exact tests:

- Pass, as expected: F2 itself; the f10c4 shadow (g = 5); the mirror (g = 1); the 90 degree rotation (g = 6); both sign twins at
  ±0.4 deg; scrambled free squares; exact point nodes of the f10c4 and f11c3 shadows.
- Fail, as expected: L3, E1, square 14 moved by 0.2, block rotated by +3 deg.

## Corrections to prior work

- **e3-burns-rim** ("the Burns branches of 2a/2b are NOT closable with the current leaves"). A leaf type now exists that
  closes every node whose 8 pocket squares are localised into a certified layer, whatever the other 9 squares do. That
  includes slides, rattlers, 2-stack and alternative chains, so the δ-family's multi-square slides and sign twins are no
  obstruction. What remains is to localise the pocket squares to about 0.05 in position and 1–2 deg in angle. By sb1, rim
  siblings currently have pocket angle classes of at least 3.1 deg.
- **g10 stressed.json** (basin "Burns", stressed squares [0,3,4,11,12,13,14,15]). This set is the stress support at FIXED
  angles only. With free angles it is not a rigid sub-packing (FLOAT). Use the S4 pocket instead.
- **sb1-chart SB-rec.** Its radii are FLOAT-feasible for the full 17-square problem but not certifiable by the pocket alone:
  its corners reach pocket configurations within about 1e-3 of U. The certified chart is the union of layers A–F given above.
- **Own errors, fixed:**
  - The first NC T2 weakened the claim instead of strengthening it and was legitimately accepted. It was replaced by a +1/100
    claim, which is rejected.
  - sb_handover.py chose the wrong 2π representative of beta, so every node failed, including F2 itself. The positive controls
    caught this. After the fix, 13/13 behave as expected.

## Open issues and next steps

1. **Frame-programme integration.** Add a leaf type "SEMI-Burns" that passes when sb_handover.py returns PASS on the node.
   - Untied nodes: convert with code/bnb2_to_node.py (centred placement, needs L_min).
   - Tied nodes (2a/2b): resolve them into sign pieces of the canonical images first.
   - Localise the pocket squares to cells of about 0.05 (layers E and F need beta <= -0.25 deg) or 0.025–0.04 (layer A), with
     angle cells of 1 deg. sb1 reports rim-sibling angle classes of at least 3.1 deg, which must be split first.
2. **Extending the chart.** To reach beta > 0.25 deg and r_p >= 0.075, add the chain squares 1, 6, 8 (a slot hypothesis or a
   slot lemma) as boxed squares in the g10 cells. The pocket alone is exhausted there.
3. **r_p = 0.06 for beta in [-0.25, +0.25].** Not certified: probes stay open at the slide corners.
4. **beta < -3.5 deg** (towards the E1 branch). This needs a hand-off to SEMI-E1 or more squares.

## Files

- **Code:**
  - producer: code/tile.py, code/prod.py, g10src/ (verbatim copies of B2's g10: assemble.py, tighten.py, ratgeom.py,
    window_chain.py);
  - checkers: code/check_cover.py (new, independent), check2/check_chain.py and check2/check_node.py (verbatim g10 second
    checker);
  - handover: code/sb_handover.py, code/bnb2_to_node.py;
  - tests: code/handover_tests.py, code/nc.py, code/famnodes.py, code/famcov2.py;
  - FLOAT tools: code/bgeom.py, rigid_nlp.py, rigid2.py, defmode.py, g10probe.py, ptube.py, pocket_nlp.py, nlp8.py;
  - tex generators: code/gen_tex.py, code/gen_small_tex.py; manifest: code/mkmanifest.py.
- **Data:** data/spec_v{3,5,6,8,9}.json (layers A, B, C, E, F); data/spec_v7.json (layer D, aborted); data/manifest_v*.json.
- **Certificates:** certs/v3 (249), certs/v5 (40), certs/v6 (218), certs/v8 (120), certs/v9 (120). Aborted runs are in
  certs/*_aborted and are not used.
- **Logs:** logs/check_v*.log, logs/prod_v*.out, runs/prod_v*.jsonl, runs/nc_v*/, runs/handover/, runs/famnodes_all.jsonl,
  runs/famcov_union.json, runs/pocket_nlp_v*.json.
- **Manuscript and state:** tex/semi_burns.tex and .pdf; STATE.md; MANIFEST.json.
