# rti-adv — final reply

Provenance: transcribed by the Team B spawner from the final reply of `rti-adv` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents. The full audit is `AUDIT.md` (written by the adversary).

**rti-adv final reply: audit of TEAM-B-R02-RTI (queue task B-20260922-002 rev 2)**

No load-bearing objection was found. Three wording repairs are needed and one addendum sentence is missing. The master must still inspect the argument before promoting it.

**Verdicts**

| Item | Verdict | Note |
|---|---|---|
| P1 (Theorem RTI and corollary) | SOUND-WITH-REPAIR | Cosmetic. The proof of (c) says M_X is a closed interval; when w_X = 1 it is open. The measure is unaffected. |
| P2 (E1 TI-tight, exact in K) | SOUND | Every number reproduced independently. |
| P3 (exact B2 families, Corollary B2) | SOUND | Two wording repairs, W1 and W2 below. |
| (C) record and the 42-motion scan | Evidence, labelled correctly | Not re-verified (H5 rays, H6 Farkas multipliers). |
| Contact inventory | SOUND | Documentation only. |
| Addendum compliance | Compliant, one sentence missing | The CM9/F15 coverage-difference sentence is missing (INCOMPLETE, wording only). |

**How I checked (no producer code imported, no git mutations)**
- **Own number-field arithmetic (`ak.py`).**
  - P_t is read from the archive, not copied from the producer.
  - Signs use a different enclosure from the producer's: split each polynomial into positive and negative parts, both monotone on (0, ∞).
  - The root is proved unique in [3/8, 1/2]: P_t′ is sign-definite there. The producer's `kfield.py` only identified the root through the 4.9e−60 agreement.
- **E1 rebuilt (`ae1.py`).** Rebuilt from the archive formulas with my own parser. It matches the 60-digit data to 4.9e−60. E1, E1p and E1pp are exactly admissible.
- **Own capacity kernel (`acap.py`).** It uses a different ordering and splitting logic and a closed-form floor integral.
- **P2 (`ap2.py`).**
  - band(1) = 4 and above(1) = 6 exactly at E1, E1p and E1pp; vert = 10 exactly at E1p and E1pp.
  - The h-slopes match: band = 4 + 3τ above h = 1 and 4 − 4τ below it; above = 6 − 4.0667τ above h = 1.
  - All 17 capacities in the H1–H5 list are exactly tight at E1.
- **P3 (`ap3.py`).** All six families pass: family A at E1 and E1p (τ0 = 2⁻¹⁰), rays H1 and H2 (2⁻¹²), rays H3 and H4 (2⁻¹³).
  - Admissibility of the seven squares was checked at τ = 0 and τ = τ0. Margins are affine, so this covers the closed interval.
  - Every capacity was computed as an exact affine function p + qτ.
  - As a second method, I evaluated each capacity directly in K at τ0 and τ0/3, without the affine machinery. The values equal p + qτ exactly.
  - Every p and q matches the producer's log. c14 = 1 − 2.2τ and c16 = 1 − 33.34τ fail along H4, as stated.
- **Supplement (`ap3b.py`).** Along ray H4, every capacity except the cells c14 and c16 holds. That includes the slack halves of the x = 1 and x = L−1 fault lines. Y15B stays admissible: U − 2 − Y15B = 0.562.
- **P1 tests (`ap1.py`).**
  - |M_X| = ℓ(w_X) holds exactly on 200 random (square, frame) pairs.
  - The inequality holds on E1V and E1R (L = V) and on E1 (in K, L = U) in six frames and two families, and at the fault split.
  - It holds on 61 random exact slide-to-contact packings: 488 instances, 7 exactly tight.
  - All five failing controls fail, as they must.
- **Producer replays.** Run unchanged in a scratch mirror, so nothing was written into `rti/`:
  - `rti_check.py`: ALL PASS
  - `tight_e1.py`: PASS
  - `contacts_inventory.py`: DONE
  - `b2_family.py`: PASS in 369 s; the regenerated JSON is identical to the delivered one.
  - `RTI.tex` compiles to 9 pages with no warnings.

**Attack-first list**
1. **Chord claim for nearly common orientations: SOUND.** Chords of different F-squares are disjoint because their interiors are, whatever the orientations.
2. **Cut hypothesis (C) for tilted F-squares: SOUND.** A vertex on the cut line was tested.
3. **Whether the kernel routes every comparison through the jets: SOUND.** `Jet` has no rich comparisons, and products or divisions of τ-dependent quantities are refused. The guards are `assert` statements, so the "never `-O`" rule matters.
4. **Fault-height conventions: SOUND-WITH-REPAIR (W1).**
5. **`kfield` sign enclosures: SOUND.**

**Repairs to request**
- **W1.** "The unshifted height is the extreme admissible one" is false for the y15-bottom line: Y15B = 2.1135 > 2, and 2 is the lowest admissible height for that split. For some cuts, such as RR_v at y ≥ L−1, the unshifted height is actually the most lenient choice. B2 only needs one admissible joint choice of heights. Replacement: "the unshifted heights are one admissible joint choice realised by E1".
- **W2.** "All ten tight TI capacities" should read "the ten tight strip and fault-line capacities". The seven cell capacities are also tight, and c14 and c16 fail along H4.
- **M_X wording** in the proof of (c), as in the verdict table.
- **Suggested.** Put the five-line chord proof into P1 so it no longer depends on the master-pending Lemma A.
- **Suggested.** State the coverage difference: none. The E1 neighbourhood lies outside CM9 (largest tilt about 50.2° > 9°) and outside F15 (only 10 near-axis squares).
- **Note on the prompt.** The rti prompt asks for the fault line to hold "at EVERY admissible height". No family can meet that literally, because E1 itself fails for every h ≠ 1 near 1. The producer's one-height reading is the condition non-exclusion actually requires.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\rti-adv\`:
- AUDIT.md
- checkpoint.json
- ak.py
- acap.py
- ae1.py
- ap1.py
- ap2.py
- ap3.py
- ap3b.py
- logs/ (ae1.json, ap1.log, ap2.log, ap2.json, ap3.log, ap3.json, ap3b.log, producer_files_sha256.txt, producer_replays_tail.txt)

---

## FULL AUDIT (AUDIT.md text)

# AUDIT: rti delivery (TEAM-B-R02-RTI), by the internal non-author adversary rti-adv

- **Auditor:** Team B worker `rti-adv`, run 20260923-01, launched with the rev-4 notes. I did not author the object. I made no git mutations and imported no producer code; all checkers here are new.
- **Object:** `teams/team-b/runs/20260923-01/rti/`, an uncommitted working copy on `codex/team-b` on top of `1d02937`.
  - SHA-256 values of the audited working-copy files are in `logs/producer_files_sha256.txt`. For example, `RTI.tex` is 7f7f8e8b…, `cap_kernel.py` ff9077c3…, `b2_family.py` b9a9900b…, and `logs/fo_rays.json` f8f997d6….
  - The producer's final reply was also examined.
- **Rules checked:** `WORKER_RULES.md` (20260923-01), `WORKER_RULES_ADDENDUM.md` (20260923-02), and the rti section of `rev4-resume-notes.md`.
- **Overall verdict:**
  - P1 (Theorem RTI and its corollary) is **SOUND-WITH-REPAIR**. The repair is cosmetic.
  - P2 (exact TI-tightness of E1) is **SOUND**.
  - P3 (the exact B2 families and Corollary B2) is **SOUND**. Two wording repairs are needed: W1 and W2.
  - Section (C) and the scan are evidence and are labelled correctly. I did not re-verify them.
  - The contact inventory is **SOUND**. It is documentation only.
  - No load-bearing objection was found. The master must still inspect the argument before promoting it.

## Replay (repository root, Python 3.12 stdlib, never `-O`)

| Command | Last line | Time |
|---|---|---|
| `python teams/team-b/runs/20260923-01/rti-adv/ae1.py` | `AE1: DONE` | 2 s |
| `python teams/team-b/runs/20260923-01/rti-adv/ap2.py` | `AP2: PASS` | 13 s |
| `python teams/team-b/runs/20260923-01/rti-adv/ap3.py` | `AP3: ALL REQUIRED HOLD` / `AP3: DONE` | 73 s |
| `python teams/team-b/runs/20260923-01/rti-adv/ap3b.py` | `AP3B: DONE` | 16 s |
| `python teams/team-b/runs/20260923-01/rti-adv/ap1.py` | `AP1: PASS` (seed 20260924) | 69 s |

What each script does:
- **`ae1.py`** checks that P_t has a unique root in [3/8, 1/2]. It then rebuilds E1 in K and confirms agreement with the 60-digit data to 4.9e−60. It also verifies admissibility of E1, E1p and E1pp exactly and lists their contacts.
- **`ap2.py`** re-checks P2 and all 22 capacities in `fo_hier.caps` at E1, E1p and E1pp. It also computes the h-jets.
- **`ap3.py`** re-certifies every B2 family independently.
- **`ap3b.py`** checks the slack halves of E1's fault lines, above(2), whether Y15B stays admissible, and the displacement rates.
- **`ap1.py`** tests RTI: Lemma A in the frame, E1V, E1R and E1, random packings, and negative controls.

Logs are in `logs/`.

**Own machinery.**
- `ak.py` implements K = Q[t]/(P_t), with P_t parsed from `archive/legacy_workspace/root_exact2.py`.
  - The sign enclosure differs from the producer's mean-value bound. I split N = N⁺ − N⁻ and use that both parts are monotone on (0, ∞), so N⁺(a) − N⁻(b) ≤ N(t0) ≤ N⁺(b) − N⁻(a).
  - Uniqueness of the root is proved exactly: P_t′ is sign-definite on all 64 dyadic subintervals of [3/8, 1/2].
  - Jets are checked at 0⁺ and at τ0, and the code raises explicitly on failure.
- `acap.py` is a different kernel.
  - Inside each vertex slab, the boundary functions are ordered just to the right of u0: by value, with ties broken by slope.
  - For each adjacent pair, the order is checked at u1. If it fails, the slab is split at that pair's crossing.
  - The floor integral is evaluated in closed form.
- **Producer replays.** I reran them unchanged in a scratch mirror, so that nothing was written into the producer's directory. All print their claimed last line:
  - `rti_check.py`: RTI CHECK: ALL PASS, 100 s.
  - `tight_e1.py`: TIGHT E1: PASS, 41 s.
  - `contacts_inventory.py`: CONTACT INVENTORY: DONE, 5 s.
  - `b2_family.py`: see "Producer B2 replay" at the end.
- `RTI.tex` compiles to 9 pages with no warnings (MiKTeX, built in scratch).

## Item 1: exact obstructions and existence claims (P3, Theorem B2): SOUND

I re-certified every family with my own code and without jets from the producer (`ap3.py`).

**Families checked.**
- Family A is rebuilt from its verbal definition in RTI.tex §4, per unit decrease of L:
  - 13, 3 and 0 move by s(−s, c);
  - 7 moves by (0, −10);
  - 8 and 4 move by 10c(s, −c);
  - 5 moves by (−1, 0).
- Family A is checked at base E1 and at base E1p, with τ0 = 2⁻¹⁰.
- The rays are read from `logs/fo_rays.json` as data. The rotation entries are checked to be exactly 0. Ray H1 and ray H2 use τ0 = 2⁻¹², and ray H3 and ray H4 use τ0 = 2⁻¹³.

**(a) Admissibility on the closed interval [0, τ0].** For each pair, all four vertex margins with respect to one edge line are affine in τ. I checked them to be ≥ 0 at τ = 0 and at τ = τ0 exactly. The vertex coordinates lie in [0, L(τ)] at both ends. The orientations are exactly unit. Result: all 21 pairs are separated in every family.

**(b), (c) Capacities.**
- All 22 capacities of `fo_hier.caps`, plus above(1 + τ/4) for family A, were computed as exact jets p + qτ with p, q in K.
- Every required capacity holds on (0, τ0] in all six families.
- **Different enclosure.** I also evaluated the capacities directly and exactly in K at τ = τ0 and τ = τ0/3, with no jets. These values equal p + qτ exactly for every capacity and every family. That confirms, independently of any jet logic, that the capacity is the stated affine function at those points.
- Every p and q agrees with the producer's `b2_family.log`/`.json` to the printed precision.
- The failing capacities are exactly as reported. Along ray H4, c14 = 1 − 2.2000τ and c16 = 1 − 33.3433τ. Family A also fails RL_v, RR_v, RL_h, c15, c14, c16, x<1 band and x>L−1 band. These are not in its level, and the producer names only the last two.

**Supplementary checks (`ap3b.py`).**
- Along every family, the slack halves of E1's single fault lines at the unshifted heights hold. These are the x=1 right half (horizontal lines, cut x ≤ 1, requirement 6) and the x=L−1 left half (cut x ≥ L−1, requirement 7).
- Along ray H4, every non-cell capacity holds:
  - the 10 of H4;
  - RT_h, band2 and band(y15t);
  - the two slack halves;
  - vert and horiz.
- Only the cells c14 and c16 fail. This supports the producer's "missing datum" description, as a statement about the relaxation.
- U − 2 − Y15B = 0.56207 > 0, so Y15B ≤ L(τ) − 2 on every interval.
- The maximal centre-displacement rates are 10.000, 7.874, 3.234, 27.569 and 36.543. The producer's 3.235 and 36.55 are valid upper bounds (rounding).

**Transparency note.** My first kernel sorted the functions at the sub-slab midpoint. On family A at E1p it raised a structure break at τ ≈ 1.1·10⁻⁴. The cause was a crossing of two chord-end functions that moves through that kernel's own midpoint. It is an artifact of that ordering rule, not a capacity breakpoint. With the right-of-u0 order, the whole interval (0, 2⁻¹⁰] certifies, and the direct evaluations confirm it. So the "structure constant" argument depends on the kernel, but the affine claim does not.

**Corollary B2.** The logic is correct. To refute a level-Hk exclusion argument, it suffices to give one admissible joint choice of fault heights at which every level inequality holds. The unshifted E1 heights are such a choice (E1 realises them). With ℓ ≤ 1, the RTI versions with near-axis families are implied, because such an argument must also allow tilt 0.

The rti prompt literally asks for the fault line to hold "at EVERY admissible height". No family can satisfy that literal reading: by P2, E1 itself fails the 4|6 split for every h ≠ 1 near 1. The producer's reading (one admissible height, with family A also covering [1, 1 + τ/4]) is the condition that non-exclusion actually requires.

**Wording repairs.**
- **W1 (RTI.tex §4 and item 4 of the attack list).** "For a split fault line the unshifted height is the extreme admissible one" is false for the y15-bottom line.
  - Y15B = 2.113460 > 2, and 2 is the lowest admissible height for the 6|4 split.
  - For several cuts the unshifted height is the most lenient admissible one, not the extreme restrictive one. Examples are the RR_v cut y ≥ L−1 and the RT_h cut x ≤ 1.
  - The claim is not load-bearing. Also, above(2) ≥ above(Y15B), and above(2) = 4 + qτ holds with q > 0 along A, H1, H3 and H4.
  - Repaired sentence: "the unshifted heights are one admissible joint choice (realised by E1; Y15B ≤ L(τ) − 2 on the interval); an argument that only uses the level inequalities cannot rule it out."
- **W2.** "H4 = all ten tight TI capacities" is imprecise.
  - The producer's own capacity list has 17 capacities exactly tight at E1, which I verified: the ten, plus the seven H5 cells.
  - Two tight TI cell capacities, c14 and c16, fail along H4.
  - Repaired phrase: "the ten tight strip and fault-line capacities (the seven tight cell capacities form H5)".

## Item 2: proved statements

**P1, Theorem RTI: SOUND-WITH-REPAIR (cosmetic).** I checked each step:
- The frame isometry carries Lemma A over. w_X is the projection length on both axes.
- For the equality |M_X| = ℓ(w_X), I re-derived the chord formula. The chord length is 1/cos on the middle part and (w/2 − |v|)/(sin·cos) outside, so the chord is ≥ 1 exactly when |v| ≤ ℓ(w)/2.
- Chords of distinct F-squares are disjoint because their interiors are, whatever their orientations.
- The container, the obstacles (via Y = cl int Y) and the cuts (int X is connected and misses the cut line) are handled correctly.
- The count per component is at most ⌊|σ|⌋.
- The integrand is a step function, and Tonelli applies.

Repair: RTI.tex, proof of (c), says "the chord length … is a continuous … function, so M_X is a closed interval". This is false when w_X = 1. The open chord is empty on the two edge lines, so the length jumps from 1 to 0 there, and M_X is an open interval of length 1. The measure and measurability are unaffected. Replace with "M_X is an interval (closed if w_X > 1, open if w_X = 1)".

Tests (`ap1.py`):
- |M_X| = ℓ(w_X) holds exactly on 200 random (square, frame) pairs.
- The inequality holds exactly on:
  - E1V and E1R at L = V, and E1 in K at L = U;
  - the axis family and the 50.195° family;
  - six frames: vertical, horizontal, the Φ-frame u, the Φ-frame u⊥, and rational rotations with half-angle tangents 1/80 and −1/50;
  - the fault split at the bottom-row top.
- It also holds on 61 random admissible mixed packings, built with exact slide-to-contact moves. These give 488 instances with random families, including near-common and tilted families, random frames, random ranges, and admissible cuts through F-vertices. The maximum lhs/cap is 1.000000, and 7 instances are exactly tight. The tilt-ε corollary holds on every instance without a range or cut.

Corollary (i)–(iii): **SOUND**.
- (i) Because ℓ is decreasing on [1, √2] and w_X ≤ cos ε + sin ε, it follows that ℓ(w_ε) = cos ε + sin ε − sin 2ε.
- (ii) The band form holds for tilted squares below the line, because M_X ⊆ [0, h]. The above form uses the cut with (C), and each F-square lies on one side of the line.
- (iii) If O ⊆ O′, then Σ⌊|σ′|⌋ ≤ Σ⌊|σ|⌋.

Suggestion: the only use of the master-pending Lemma A (370fcae) is this elementary chord identity. Including the five-line proof would make P1 self-contained. As it stands, the dependency is declared correctly.

**P2, TI-tightness of E1 in K: SOUND.** I reproduced every number independently, with my own K and my own kernel (`ap2.py`):
- **At E1:** vert = 10.037570791824, horiz = 10.634780546854, band(1) = 4 exactly, above(1) = 6 exactly.
- **At E1p and E1pp:** vert = 10 exactly, horiz = 10.603472233783.
- **Flex amounts:** σ = 0.0240519264565 and gap = 0.0480519264565. E1p and E1pp are admissible exactly.
- **h-jets at E1**, on (0, 2⁻¹²]:
  - band(1 + τ) = 4 + 3τ and band(1 − τ) = 4 − 4τ;
  - above(1 + τ) = 6 − 4.0667τ and above(1 − τ) = 6 + 2.0333τ.
- **At E1p and E1pp**, band(1 + τ) = 4 + 2τ.
- Hence the 4|6 split fails for every h ≠ 1 with |h − 1| ≤ 2⁻¹².
- All 17 capacities of H1–H5 are exactly tight at E1. vert, horiz, RT_h, band2 and band(y15t) have slack.

Minor: the producer's `kfield.py` does not prove that the root in [3/8, 1/2] is unique. It identifies E1 through the 4.9e−60 agreement, which is adequate. `ak.root_unique()` now proves uniqueness. The producer's mean-value enclosure, |N(t0) − N(a)| ≤ 2⁻ᵏ Σ i|n_i| on [0, 1], is correct.

**Section (C) and the scan: evidence, labelled correctly; not re-verified here.** I did not re-derive the window gradients, the H5 branch rays, or the H6 Farkas multipliers.
- The 12 linearised rows are consistent with the exact contact inventory among the tilted squares. The tilted–tilted closed-intersection pairs are (0,5)s, (0,8)s, (3,8)s, (3,13)s, (4,8)s and (7,8): 5 segment contacts × 2 rows + 1 point contact + the wall row of 5 = 12 rows.
- In the scan, the inadmissibility of every single motion is forced by 5's wall contact and the (0,5) contact under dL = −1. So the scan carries little evidential weight about capacities beyond the derivative coefficients it lists.

**Contact inventory: SOUND (documentation).** My own exact SAT classification in K (`ae1.py`) gives:
- **E1:** 22 closed-intersection pairs, identical to the producer's list, including the 9 segment contacts; 29 wall zeros.
- **E1p:** adds (9,13), a point contact, for 23 pairs.
- **E1pp:** adds (4,13)s, for 24 pairs.
- (1,9) and (12,14) have no common point.

## Item 3: the producer's attack-first list

1. **RTI chord claim in the frame for nearly common orientations: SOUND.** Disjointness of the chords needs only disjoint interiors. The measure identity is exact. Near-common families were tested.
2. **Cut hypothesis (C) for tilted F-squares: SOUND.** (C) constrains the whole projection. A vertex on the cut line is allowed and was tested. The band form holds for tilted squares.
3. **lin-mode kernel routing: SOUND.**
   - On reading the code, `Jet` defines no rich comparisons, so every decision goes through `sgn`/`floor`. τ-dependent products and divisions are refused.
   - The same values come out of an independent kernel with a different ordering logic, and direct evaluations at two points confirm them.
   - Note: these guards are `assert` statements and would vanish under `-O`. The producer states "never -O", which is consistent with AGENTS.md.
4. **Fault-height conventions: SOUND-WITH-REPAIR (W1).**
5. **kfield sign enclosures and contact classification: SOUND** (see P2 and the contact inventory).

## Item 4: negative controls

- RTI holds on E1V, E1R and E1 in every tested frame and family.
- No statement excludes E1 or its copies at U or V. P3 and the (C) record exclude nothing.
- My five failing controls all violate the inequality, as they must:
  - five coincident F-squares;
  - an F-square on top of an obstacle;
  - a cut through F interiors;
  - a square outside the container;
  - seven overlapping near-common tilted squares, with lhs 6.37 > 4.
- The producer's five controls also violate it.

## Item 5: scope, dependencies and the addendum

- **Labels.** Partial results are not labelled as coverage. The B2 families are called relaxation witnesses, not packings, and none of them completes E1's cell pattern. Each fails a strip or cell capacity: A fails RL_v, H1 RL_v, H2 above1, H3 xL1_right, and H4 c14 and c16.
- **Float evidence** is labelled as such.
- **Dependencies** are declared: Lemma A at 370fcae (master review pending), and TI at fdb7ade with its adversary at 43c3251.
- **No restated target.** (B1) is not claimed. Gaps (a)–(d) are stated, including the need for a nonlinear argument and a global bridge.
- **Active set.** None is asserted. The inventory documents its 0-based indexing, its data (E1 in K, E1p, E1pp), its definition (closed intersection) and multipliers. The producer reports all 20 H6 multipliers positive (not re-verified here); the inventory itself makes no statement about stresses.
- **Coverage difference against the accepted CM9/F15: INCOMPLETE (wording).** The delivery says nothing is excluded, but it does not state the difference explicitly. The correct statement:
  - The coverage difference is empty.
  - The small E1 neighbourhood studied lies outside the CM9-excluded set (τ1 ≈ 50.2° > 9°) and outside the F15-excluded set (only 10 near-axis squares, fewer than 15).
  - So no work was done inside an accepted excluded set.
  - The RTI tilt-ε corollary applied to 15 or more near-axis squares would fall inside F15. It is not claimed, so this is fine.
- **Heading.** The REPORT section "Coverage gained" lists tools and obstructions. It should read "coverage: none (tools/obstructions: …)".
- **Replay times.** Those in `claim.json` (60 s, 27 s) differ from the reply (91 s, 40 s). This is trivial.

## Producer B2 replay

- I reran `b2_family.py` unchanged in the scratch mirror. It printed `B2 CERTIFICATE: PASS` in 369 s.
- The `logs/b2_family.json` it regenerated is identical, as parsed JSON, to the delivered file.
- The last lines of all four producer replays are in `logs/producer_replays_tail.txt`.
