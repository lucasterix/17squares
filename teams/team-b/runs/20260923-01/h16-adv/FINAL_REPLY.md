# h16-adv — final reply (summary)

Provenance: transcribed by the Team B spawner from the final reply of `h16-adv` (workflow run `wf_b1f97159-14f` (resumption after the third usage-limit stop, 2026-09-23)). The full audit is `AUDIT.md` (written by the adversary).

**Theorem R3, Corollary M and Lemmas A–F are SOUND.** Nothing load-bearing is wrong. I re-certified R3 with my own exact code using a different enclosure method, and it passes. There are five small objections, all about wording, naming or bookkeeping.

**Replay** (from the repository root, exact Fractions):
- `python teams/team-b/runs/20260923-01/h16-adv/adv_r3_thales.py` → `ADV R3 THALES PASS` (about 2 s)
- `python teams/team-b/runs/20260923-01/h16-adv/adv_configs.py` → `ADV CONFIGS PASS` (about 3 s)
- The producer's four replays also all print PASS. I ran them without changes.

**Verdicts by item:**
1. **Refutation claims:** none were made, so there was nothing to check. I checked the four exported 16+disk configurations with my own exact checker. All four are valid, but all have L ≈ 4.70711 > V, so none is a counterexample to H16.
2. **FROZEN packing below U:** none exists. The best sq17 result is 4.7071068, so the freeze rule was correctly not triggered.
3. **Proved statements:**
   - Lemmas A–F, R3 and Corollary M are SOUND. I checked every quantifier, inequality direction and boundary convention by hand, plus an exact test of the chord lemma and exact random stress tests.
   - **Independent certificate for R3.** Lemma E's point q(θ) runs along a circle on diameter PP′ as the tilt changes: q(θ) = (P+P′)/2 + ½·Rot(2θ)(d₁, −d₂), with d = P − P′. On each tilt piece I enclose that arc in the triangle formed by its end points and the crossing of their tangents, all checked exactly. I allow all 64 vertex pairs, use 20 tilt pieces, and a tilt bound h_e = 50581/1000000 that I verified exactly. All 25 junctions are covered by 88 cells.
   - **Controls of my certificate.** It correctly fails at L = 4 + 985/1393 with w0 = 1, where the cross has a free disk. It passes at L = 4.707 with w0 = 1, the tilt-0 case covered by Lemma AX.
   - **The limit is not in the covering step.** Exploring beyond the claim, my covering still passes at w0 = 109587/100000 and at L = 4.6758. The only real limit is that the tight sets T_k become empty at w ≈ 1.0958768, as the producer says.
   - R2 is SOUND and is implied by R3. The LOC claim is correctly withdrawn. CM9 is not used anywhere.
4. **Negative controls:** SOUND.
   - E1 (60-digit data) and both exact files of the E1 packing at V have 7 squares of width > W, so Corollary M is consistent with them.
   - The cross 16+disk configuration and the 17-square cross packing (centre square with half-angle tangent 12/29) are exactly valid at 4 + 985/1393 > V and satisfy every necessary condition.
   - In 60 of my own random exact configurations at L = V, with many wall and square contacts, Lemmas C, D and E hold. Enlarging the loose sets by 0.03 as a mutation test is caught in 60 of 60.
5. **Search records:** SOUND.
   - Everything is labelled DISCOVERY ONLY.
   - The pair, containment and disk penalties are exactly zero for admissible configurations, and the skip thresholds are safe.
   - The residuals are float noise of about 1e−11, and best-L values are never presented as bounds.
   - The 21 records and 5533 s budget match the reply.

**Objections (none load-bearing):**
- **O1:** Lemma names are inconsistent. `claim.json` uses "Lemma S", the scripts and checkpoint use "G,S,B" and "C,D,E", and the reply calls grid covering "B and C". Use the PDF letters A–F everywhere.
- **O2:** "Lemma AX is the case w0 = 1" is imprecise. Lemma AX is a statement about axis-parallel boxes; R3 at w0 = 1 recovers only its tilt-0 H16 disk consequence.
- **O3:** H16.tex says each replay takes under 1 s, but `random_control.py` takes about 3 s.
- **O4:** The reply's "variants with h < 1 cannot reach W" is proved only for the one-parameter symmetric variant in §7 of H16.tex. Keep the tex's "of this type" wording.
- **O5:** `producer_commit` is null. When committing, the spawner should record the commit next to the audit. My audit applies to the SHA-256 hashes listed in AUDIT.md.

**Remaining gap (unchanged):**
- H16 is still open when some square has tilt in (5.7912°, 9.026°]. For packings, the open case is those with L ≤ V that have at least two squares of width > 5479/5000 but at most one of width > W.
- The next method must replace the structure lemma (Lemmas C/D), because the covering step still has room to spare.
- CM9X targets T1 and T2 are not addressed.
- The master should still inspect the argument before promoting it.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\h16-adv\`:
- AUDIT.md
- adv_r3_thales.py
- adv_configs.py
- checkpoint.json
