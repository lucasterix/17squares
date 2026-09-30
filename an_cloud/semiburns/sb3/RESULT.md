# RESULT sb3-handover — SEMI-Burns part 3: handover and closure (30 Sep 2026, 20:05–22:40 CEST)

- **Dir:** /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb3-handover
- **Alert:** none. No configuration with side below U was found or computed.
- **CPU:** about 1.7 CPU-h of the 3 CPU-h cap. All runs used nice 19 with one compute process at a time; the
  breakdown is in STATE.md.
- **German note:** deliver/SEMI_BURNS_FUER_CLOUD.md.
- **Bundle:** deliver/sb3_bundle (code, data, vendor, test certificate, selftest.sh, MANIFEST.sha256).
- **Hashes:** MANIFEST.json covers 133 files plus one combined hash per certificate directory.

## Gate report

**SB3 gate:**

- **Handover checks, untied/tied: both built and verified.**
  - Untied: path A code/sbh_core.py and path B code/sbh_check.py. The 623-node suite gives the same verdict in both
    paths on every node. NCs 32/32. End-to-end bnb_certify 7/7.
  - Tied: code/tsb.py with the independent checker code/check_tsb.py. NCs 21/21. End-to-end tbnb_certify on e3's real
    tree 5/5.
- **Rim siblings closed: 0/447.**
  - Direct closure: 0/447.
  - Position splits only: 0/279.
  - Position and angle splits: the member window kid closes in 223/447 siblings.
- **Remaining: all 447 siblings are still open.**
  - 223 have a closed member kid.
  - 56 have a member whose kid did not close.
  - 168 have no Burns member below T+0.03.
- **Certificates and NCs.**
  - 228 tied SEMI certificates pass check_tsb with exit 0: 212141 n2 proofs, 1367 SEMI survivors.
  - Combined SEMI+g10 certificates pass with exit 0: 8/8 + 13/13 + a sample of 8/8, with 610 g10 chains.
  - NCs 32/32 + 21/21. The final regression exits 0 throughout.
- **Patches.**
  - deliver/leaf_ext_semiburns.patch: bnb_certify through c3 leaf_ext.
  - deliver/tbnb_certify_ext_semiburns.patch, plus a _combined variant against chainfix v2 sbx_fix2.

## Summary

The task was to hand frame-programme nodes over to SEMI-Burns (sb2-cert Theorem 2, pocket form) exactly, and to test
this on the Burns rim siblings.

**Untied handover (bnb2, 2c).**
- A witness tiles [L_min, T] into L-pieces. Each piece carries:
  - g in D4, using a3a's and tg10's convention in the stretched frame at side T;
  - tau in [0,1];
  - a layer X out of A, B, C and EF = E ∪ F (E and F differ only in their adjacent I_beta);
  - a labelling pi of the 8 pocket squares.
- Transfer: z' = xi·L/T + tau·(T−L) are the centres of g_L(P) + tau·(T−L)(1,1), which lies in [0,T]². The proof is in
  the note, §1.
- The chart rows are affine in z', and z' is bilinear in (xi, L). So the 8 corners of box × L-piece are checked in
  exact Fractions.
- Block angles use the exact per-packing condition for a common beta, in pairwise form. Frame angles lie within r_a.
- Path A searches and re-verifies the witness with Fractions and arb. Path B verifies it with its own D4, Fraction
  half-planes, mpmath.iv and half-angle reference angles.

**Tied handover (tbnb, 2a/2b).**
- It follows d1's design: image cover, WLOG anchor and n2 nogoods.
- Survivors are closed by untied witnesses. Optionally there are core-first partial survivors on the pocket classes,
  and SEMI leaves inside g10 piece trees (code/e3sb.py).
- The checker check_tsb.py is check_tg10 v1.1 extended by path B.

**Integration.**
- code/sbh_ext.py is pure Python and calls both paths as subprocesses. deliver/leaf_ext_semiburns.patch adds the
  status excluded_semiburns, a hook after SEMI-E1 and a post-hoc kind.
- code/tsb_ext.py + code/tsb_cli.py + deliver/tbnb_certify_ext_semiburns.patch add excluded_semiburns_tied.
- Both certifiers were run end to end with tampering controls. The tied one ran on e3's replayed tree: 86 family
  splits plus 77 exact carve splits below the shadow-level twin r.1.0.0.

**Rim siblings.**
- Reconstruction of r.2:
  - r.2 was rebuilt exactly with tbnb's split replay, which reproduces d1's r.1 siblings 131/131.
  - Every r.2 sibling is the r.1 sibling with hugL instead of hugR. Under the tied semantics this is not a D4 image,
    so e3's r.1 members lie in 0/65 r.2 siblings.
  - For r.2 the guides are r.1 members with the zone square set axis-parallel.
- Closure results:
  - Direct: 0/447. 363 are structurally impossible because fewer than 8 squares have an angle range of 8° or less.
  - Position splits only: 0/279.
  - All 17 squares localised to ±0.01 and ±12 t-cells (58–83 tied cuts): 223 member kids close exactly. These are all
    members with L−T < 0.005, 58/64 below 0.01 and 63/113 below 0.03.
  - Pure tied SEMI needs this full localisation, because otherwise wrong image assignments survive the pair nogoods.
    With a g10 fallback the member kids close up to ±0.05/±2°, but from ±0.03 on g10 carries almost everything.
- No sibling closes, for three reasons:
  - The complements dominate: r.1.0.0 has 124 complement kids, of which only 3 are empty.
  - 34 census members lie outside the certified chart. Hypothetical layers with r_a 2° over I_beta, or beta down to
    −6°, would admit 20 resp. 12 of them.
  - e3's blocked siblings contain such out-of-chart near-packings.

## Claims

| Status | Claim | Evidence |
|---|---|---|
| BEWIESEN mod VERIFIZIERT-EXAKT + EXTERN | Theorem U: an untied node with a valid witness contains no packing with L in [L_min, T]. | Transfer, corner and beta lemmas in note §1, plus sb2 Thm 2. EXTERN: Kleddamag L_min; sb2's inputs. |
| BEWIESEN mod VERIFIZIERT-EXAKT + EXTERN | Theorem G: the tied leaf is sound. This covers full or partial survivors, and SEMI or g10 pieces. | d1's leaf argument, the sub-packing lemma and Thm U; n2 check_proof. |
| VERIFIZIERT-EXAKT | Paths A and B agree on 623 nodes. NCs 32/32. | runs/test_untied_final.jsonl, runs/nc_untied.json |
| VERIFIZIERT-EXAKT | 228/228 tied certificates pass check_tsb with exit 0. | runs/checkall_final.jsonl |
| VERIFIZIERT-EXAKT | Tied NCs 21/21. End-to-end tests 7/7 and 5/5. Final regression exits 0. | runs/nc_tied.json, runs/e2e_*.json, runs/final_regress.txt |
| VERIFIZIERT-EXAKT | The r.2 reconstruction is exact; the r.1 replay matches d1 131/131. | code/replay_siblings.py |
| BEWIESEN | r.2 siblings are not D4 images of r.1 siblings: the tied claim is D4-invariant and the corner-zone tilt sign differs. | note §3 |
| VERIFIZIERT-EXAKT | Direct 0/447. Position splits 0/279. Member kids closed: 223. | runs/triage2_*.jsonl |
| VERIFIZIERT-EXAKT | The combined leaf closes member kids up to ±0.05/±2°: 13/13 and 38/40. Checked: 8 + 13 + 8 certificates. | runs/combined_*.jsonl, runs/check_*.jsonl |
| FLOAT / VERMUTUNG | For the 34 out-of-chart members, the extensions needed are r_a 2° (20) and beta to −6° (12). | runs/relax.json |
| OFFEN | Complete closure of any rim sibling. | complements, out-of-chart members |

## Corrections to prior work

- **fa-nearpack / e3.** "f11_c3 r.2 is the mirror image of r.1" does not hold at the node level. Under the tied
  semantics the r.2 siblings are genuinely different nodes, and r.1's census members do not lie in them.
- **sb2 handover prototype.** sb2 applied D4 on [0, L'] after the centred placement, which counts the L-uncertainty
  twice (up to about 0.0078). It also required one common beta for the whole node.
  - sb3 applies g exactly in the stretched frame and then the placement. It checks the 8 bilinear corners and uses
    the per-packing beta condition.
  - This gives the same soundness, and more nodes pass.
- **User premise that SEMI-Burns closes the Burns family and band at once.** Inside the box and tied B&B, SEMI
  closes family kernels cheaply. The branches still require the complement work (LP/nogoods) and chart extensions
  for out-of-chart rim near-packings.
- **Own errors, fixed:**
  - Two vacuous NCs in the first nc_tied: one anchor NC was a valid WLOG, and one tampering changed nothing. Both were
    replaced.
  - The first e3sb version made trims consume depth.
  - A copy through c3's symlinked leaf_ext.
  - window_sep returned 3 values when there was no match.

## Files

- **Code:** code/.
- **Patches, note and bundle:** deliver/.
- **Certificates:** certs/tri_*, g10fb, combined and combined_big. The directories sbleaf, test and ttest are
  exploratory and carry no claims.
- **Runs:** runs/.
- **State and hashes:** STATE.md, MANIFEST.json.
