# AUDIT — tls-adv (non-author adversary of TEAM-B-R05-TLS)

Provenance: transcribed by the Team B spawner from the final reply of `tls-adv` (relaunch workflow `wf_825ee237-9f2` (queue revisions 13-16, 2026-09-24)); report `.md` writes are blocked for subagents.

**tls-adv final reply (non-author adversary of TEAM-B-R05-TLS, B-20260924-009 session 1)**

**Result:** no load-bearing objection. The lemmas are SOUND; one needs a one-line repair. Every exact number the producer stored was reproduced by my own exact evaluator, with 0 disagreements. The "inconclusive" classification is correct. Several wording errors need a fix before master review. None of them changes a result.

**Verdicts:**
1. **Lemma TLS:** SOUND. This covers the offset parametrisation, the monotonicity in w0, and the chord and hitting lemmas (checked against H16.tex at 370fcae, where the chord lemma is Lemma C, not "Lemma A" as the tls prompt says). It also covers disjointness from closed obstacles and the floor count.
2. **Deep-band lemma, constants and one-body corollary:** SOUND. The window lemma W is SOUND-WITH-REPAIR: the proof uses φ(√2) = √2 − δ/2 > 1, which needs δ < 2√2 − 2. The hypothesis implies this but the text does not say so; the fix is one sentence (details in the audit below).
3. **Events lemma, exact DP and implementation:** SOUND. The four L = 4.9 evaders are confirmed exactly. The "no evader at the target L" statement is SOUND as a record of the stored searches.
4. **Controls:** SOUND. The positive-control "thinness" example is SOUND-WITH-REPAIR: the configuration it cites is not admissible, but an admissible version gives the same conclusion.
5. **Scope:** SOUND on substance, with OVERSTATED wording in three places (admission status, attribution, one constant).

**Replay** (from `teams/team-b/runs/20260924-05/tls-adv/`):
- `python adv_tls.py`
- `python adv_run.py evaders|controls|nearmiss|design|subsets`
- `python adv_deep.py`
- `python adv_e1k.py`
- `python adv_extra.py`, `python adv_extra2.py`, `python adv_e1contacts.py`
- Full log: `out/replay_log.txt`

**For the spawner:** AUDIT.md was not written, because report .md files are disallowed for this worker. The full audit text follows.

---

# AUDIT — tls-adv on TEAM-B-R05-TLS (worker tls, B-20260924-009 rev 2, session 1)

**Object**
- Directory: `teams/team-b/runs/20260924-05/tls/`, uncommitted working copy on codex/team-b at base 70ad794f.
- SHA-256 of the files as they are on disk: TLS.tex `67b8a20c…`, claim.json `96722973…`.
- Pinned inputs are byte-identical to their committed sources: e1v.json (1184c11, `80517f41…`) and the five pack16 files (cbf9cf18).

**Independence**
- I did not import or copy the producer's code.
- For E1 only, I used worker rti's field arithmetic `kfield.K`, imported from its original path (2781838, `00b51ed9…`). I used it for arithmetic only.
- **Evaluator (`adv_tls.py`):**
  - Chord endpoints come from each edge's exact form x = k·y + d, and the two boundary edges on each vertex-free segment are identified from the edge list. This is a different route from the producer's extension from two sample points.
  - Capacity is computed by a direct sweep at every cell. Point cells are kept, so a line through a vertex, where the chord is a single point, splits the free set correctly.
  - The minimum over tight quadruples is found by a monotone DP; a cell may repeat only if it is open.
  - The DP witness is re-checked against the definition of a tight quadruple and re-evaluated directly.
  - As a guard against a pessimistic DP, 200–300 random exact tight quadruples per configuration are checked to lie at or above the DP minimum.

## 1. Lemma TLS: SOUND
- **Offset parametrisation.** Tight ⇔ 0 < s1 < s2 < s3 < s4 < T. The strict inequalities at both ends are exactly the conditions y1 < A and y4 > L − A. Lines stay inside (0, L) because m = A − T > 0.
- **Monotonicity in w0.** A(w) and ℓ(w) both decrease in w.
- **Chord lemma.** The chord profile is 1/c for |v| ≤ (c − s)/2 and (w/2 − |v|)/(sc) beyond. Also ℓ(w)/2 = w/2 − sc ≥ (c − s)/2.
- **Hitting lemma.** H16 Lemma I, as cited.
- **Narrow squares are hit.** The interval J has length ℓ(w) ≥ l, sup J ≥ A(w) ≥ A > y1, and inf J ≤ L − A < y4.
- **Chord misses obstacles.** An open chord of an F-square cannot meet a closed obstacle R, because R is the closure of its interior and interiors are disjoint.
- **Count.** Disjoint open intervals of length ≥ 1 inside one free component σ number at most ⌊|σ|⌋.
- **Width bound.** w_test = 2031/2000 < w0\* < 2539/2500 holds exactly: w0\* ∈ (1.015502294, 1.015502932) from Taylor bounds.
- **Corollary C13.** Its logic is correct. An evader at w_test is an evader at every w0 ≥ w_test. An exclusion needs a quadruple of capacity ≤ 12 that is tight for some w0 ≥ w0\*.

## 2. Deep band, window lemma, one-body corollary
- **Deep band (a)–(c): SOUND.**
  - The identities λ − (c − s) = 2s(1 − δc) > 0 and λ′ = (c − s)(1 − 2δ(c + s)) were checked exactly.
  - At 1200 rational tilts × 3 values of L, the chord at |v| = λ/2 is exactly δ. It is larger than δ just inside that point and smaller just outside.
  - At |v| = ℓ/2 the chord is exactly 1 (the GDEF-ENDPOINT-01 boundary is respected).
- **Constants: SOUND.**
  - The table values of A, l, T, g, m, √2 − δ and θ_D in TLS.tex §2 are reproduced to 6 decimals.
  - The identities g = L − 2A − 2l = 3w0² − 4w0 + L − 3 and m = L − A − 3l hold.
  - The hypotheses of Lemma W hold at all three target values of L. The outer margin never binds, because m < 1 ≤ sup B.
- **Lemma W: SOUND-WITH-REPAIR (cosmetic).**
  - The step φ(√2) = √2 − δ/2 > 1 needs δ < 2√2 − 2, which the text does not justify.
  - It follows from the hypothesis: A, l ≤ 1 gives g ≥ δ, so √2 − δ > g forces δ < √2/2.
  - Add that sentence.
- **One-body corollary: SOUND.**
  - The brackets for w\*(L) at V, U₋ and 461300/99853 are exact: the condition holds at the lower end of each bracket and fails at the upper end.
  - The sharpness remark is reproduced with my own rational square at about 45°: minimum capacity 12 at w0 = 1.030143 and 16 at w0 = 1.030245.

## 3. Exact evaders and the evaluator
**Events lemma, exact DP and implementation: SOUND.** My evaluator reproduces every stored exact value, with 0 disagreements:
- the 9 near-miss files, including the one inadmissible file;
- the 16 exact refinement results;
- all 63 family-search results;
- all 64 subclusters of E1V's seven tilted squares:
  - size 4: none sub-additive;
  - size 5: one, horizontally only;
  - size 6: two, horizontally only;
  - size 7: sub-additive in both directions, losing (6, 6).

**Robustness at w_design.** All 87 stored admissible configurations have the same minimum capacities at w_design = 2539/2500 as at w_test. So every stored "not an evader" verdict also holds at w0\*.

**The four evaders at L = 4.9: CONFIRMED.**
- Each is admissible, with every width > w_design.
- The true minimum capacity is exactly 13/13 in both directions, at w_test and at w_design.
- The random checks never go below the DP minimum.
- Maximum tilts are 41.26°, 42.57°, 44.64° and 21.31°. The report's "22°–45°" should read 21.3°–44.6°.
- These are relaxation witnesses at L = 4.9 > V (positive control), not packings and not target results.

**No exact evader at the target L: SOUND** as a record of what was searched. It is correctly called inconclusive, because the seven-obstacle positive control failed.

**Recommendation for session 2 (not an error in this session).** The evader definition requires widths > w_design, but C13 only requires widths > w0\*. So configurations whose smallest exceptional tilt lies in (1/64, about 0.01566] rad are outside the searched domain.

## 4. Controls: SOUND
- **E1V at V:** admissible, 0 contacts. The minimum capacity is 10/10 at w0 ∈ {1, w_test, w_design}. Per-window minima are H [4,2,1,3] and V [4,1,1,3], and V window maxima are [4,2,2,3], all identical to the producer. The number of cells matches.
- **E1 in its number field K at U:** exact signs confirm 4.6755 < U₋ < U < V. It is admissible, and the minimum capacity is 10/10 with identical window profiles.
  - The "24 contacts" quoted from kfield overcounts. The true number of touching pairs, meaning maximum edge-normal separation exactly 0, is 22.
  - kfield also lists pairs (1, 9) and (12, 14), which are axis squares with a vertex on the line of the other square's edge but a positive separation. This is not load-bearing.
- **Team A's five 14+2 packings:** all 16 squares admissible. Minimum capacity is 14/14 with per-window minima [4,3,3,4].
- **E1V pairs plus mirror images:** 18 of 84 configurations are admissible; best 12/12; no evader.
- **Sharing line:** at the bottom of window 4 the two chords are 0.8465 + 0.8273, against the limit 1 + δ = 1.6756. Confirmed.
- **Positive-control thinness example: SOUND-WITH-REPAIR.**
  - The cited scaling of E1V's cluster about its centroid by 1.001 is not admissible: E1V square 5 leaves the box, already at a factor of 1.0001.
  - An admissible alternative, dilating about the point (L, mean height of the cluster) by 1.0001, raises the exact loss from (6, 6) to (7, 9). The thinness conclusion stands.

## 5. Scope and rev-14 P3 compliance
**Substance: SOUND.**
- No exclusion of C13 is claimed and no coverage is claimed.
- The k = 7 discussion is labelled an assessment. E1 is used as a control, not as k = 7 coverage.
- Evaders are stated to be relaxation witnesses, not packings.
- True capacities are tested for all tight quadruples in both directions, including event boundaries.
- The TLS-4 conjecture and the missing coupling between the two directions are stated as open.

**OVERSTATED wording** (fix before master review; no result depends on it):
- **(a) Attribution.** The report says "Team A's admitted exclusions … CM9, H16-R3, H16W105, FC1-RANK". In fact CM9 and FC1-RANK are the master's, and H16-R3 and H16W105 come from Team B's H16 lineage. At 833d690, no Team A result specific to C13 is admitted.
- **(b) PIN′.** "PIN′ is valid to 17.45°" asserts that a non-admitted lemma is valid. It should read: Team A candidate lemma, reported valid up to 17.45°, not admitted. The decision plan explicitly forbids treating the 17.45° premise as admitted.
- **(c) Existence threshold.** "Tight quadruples exist only for w0 < 1.0959" holds at U₋ and V. At 461300/99853 the threshold w_T = (5 + √(25 − 16δ))/8 is 1.11047.

**Process note on the experiment gate.** Pilot 2 doubled the float budget after pilot 1 found nothing. It and the later method control, positive control and exact refinement were each written up before running, not triggered automatically. The pilot-2 addendum's "no further scan after pilot 2" was nonetheless followed by the method and positive-control scans and the exact refinement.

## Gain, gap, decision
- **(a) Gain versus accepted scopes:** none. The proved lemmas are sound candidates. They make the TLS test exactly decidable and cross-validated by two independent exact implementations. The exact evaders exist only at L = 4.9.
- **(b) Gap:** the TLS-4 conjecture, which would exclude C13, is unproved, and the search behind it is uncalibrated. There is no coupling between the horizontal and vertical line families.
- **(c) Proposed decision:** agree with the producer. Stop, classified inconclusive, unless a queue entry funds a calibrated exact constructive search. Such a search should:
  1. take evaders at w_test and exclusions at w_design;
  2. use the domain of widths > w0\*;
  3. use an admissible seven-obstacle positive control.

The adversary ran no independent evader search.

**Files** (all in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\tls-adv\`):
- adv_tls.py
- adv_run.py
- adv_deep.py
- adv_e1k.py
- adv_extra.py
- adv_extra2.py
- adv_e1contacts.py
- checkpoint.json (includes the verdicts)
- out/*.json, out/replay_log.txt, out/e1k_log.txt
