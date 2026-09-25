<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the iface-2b-check final
reply (workflow wf_d9a05d76-c45). -->

# CHECK: iface-2b-check (non-author), B-20260924-011 stage 2b

**Verdict: CONSISTENT except for one factual defect, D1.** No theorem depends on D1, but it needs a repair in new versioned files.

**Object.** Files checked, by sha256:
- AVAILABILITY_v2.tex 71a4c636…
- INTERFACE_v3.tex 7d3bfbd5…
- CONSOLIDATION_v2.md 462f9826…
- check_2b.py 38c4726b…
- CHECKS_2b.json 3cbe310a…
- claim_2b.json c192f252…
- the REPORT_STAGE2B text in the producer's reply

I read UNIT-CHORD-FENCE (UCF) at c62907d0 only to compare against. I did not audit it.

**(1) Repairs: all present and correct.**
- From iface-adv: R1; R2 with the caps; R3(a); R3(b); R4 noted as not applied; the closure counterexample kept.
- From iface-notch-adv: W1, W2, C1–C3, N1, N2.
- Recomputed with my own exact code: the caps, the ten C2 pairs, the C3 distances, the C1 overlap and ordering checks (14 instances; M² identical to CHECKS_STAGE2), and the closure example.
- The R3a measurements (1.446e-13, 4.033e-13, Φ*−U = 1.1636e-13) reproduce.

**(2) Frozen files.** `git diff 61e946bb` shows that only checkpoint.json changed. Its old content is byte-identical to checkpoint_stage2.json (d0d34359, the committed version). This is acceptable because the rules require updating checkpoint.json (M1).

**(3) UCF comparison: accurate.**
- UCF (1) needs a full line, which is forced only at A≥13. Cor 4.2 is the same result as UCF Lemmas 2–3.
- Prop 7.1 holds for every A, including A=10, but only as a weaker necessary condition. At A=10 nothing forces a full line, an empty band or at-most-one.
- Prop 7.1 couples the four lines of one phase and needs no choice. Rejecting a configuration needs one common phase, the same form as UCF's B₀∩…∩B₃ test. The converse (a simultaneous choice) is correctly not claimed, consistent with RR-065.
- A logical gain over UCF (1) is proved. There is no gain over the full per-line budget model, and no speed claim is made.
- Cor 4.2 is correctly attributed to UCF. **M2:** "before UCF was published" cannot be verified. 5c3aff0e was committed at 01:08 and reached the local origin/main at 01:12; AVAILABILITY.tex was last written at 01:18. Suggest keeping only "from inputs at 7228c84b".

**(4) New exact claims.**
- **Prop 7.1 proof: no gap found.** (i) Owners have chord ≥1 by Lemma 2.1(c), owners and X are disjoint, and the line budget gives n_k+E_k≤L. (ii) φ is lower semicontinuous, so {κ_k≤m} = {E_k>L−m−1} is open and the failure set is open; a generic phase then gives the contradiction.
- **E1V controls (own exact code).**
  - At all 84 producer phases, chords computed by exact slab intersection confirm: owners ≥1, band members ≥φ, line totals ≤V.
  - (7.1) also holds at the single non-generic column phase and at 400 further phases per axis.
- **Verified exactly:**
  - Prop 7.3: constants 6689 and 7071; κ=(4,2,2,4); band 0 empty at every phase.
  - Example 7.4(i): κ=(2,2,2,3) at a₀ and at a₀±10⁻⁵.
  - Per-line slack minima 0.165825 and 0.085817.
  - Minimum slack 1 for both model witnesses.
- **D1 (false claim).** "Σκ−10 = 1 exactly at all 84 sampled phases" is wrong.
  - At 9 of the 42 column phases (669521/820000 … 28353/32800), κ=(4,3,2,3), so the slack is 2.
  - The producer's own CHECKS_2b.json records these values. The script only tests the minimum, and the minimum of 1 is correct.
  - The wrong sentence appears in five places: AVAILABILITY_v2 Example 7.4(ii) (including "one capacity unit away"), CONSOLIDATION_v2 §3, REPORT §2, claim_2b.json and checkpoint.json.
  - Repair: "minimum 1; slack 2 at nine column phases".

**(5) Forbidden computation: none.** check_2b.py has no LP, box work or census, and discovery/ is unchanged since stage 1.

**Minor.**
- **M3 (C3):** the centres of squares 3 and 4 lie beyond the ends of the facing edges (|dy| is 0.503, and 0.56–0.60). The quoted values are distances to the edge lines. Distances to the edge segments are larger, so the ">1/2" conclusion stands.
- **M4:** REPORT_STAGE2B.md is listed as evidence but is not on disk. The spawner needs to save it from the reply.
- **M5:** in the blocked premise, "i.e. a fourth owner" loosely paraphrases "total owner chord ≥ L−2(√2−1)".

Both TeX files compile in %TEMP% with no errors, overfull boxes or undefined references (10 and 9 pages). Replaying the author's script, with its output redirected to my directory, gives a byte-identical CHECKS_2b.json.

**Replay**

    python teams/team-b/runs/20260924-07/iface-2b-check/check_iface_2b.py
    python teams/team-b/runs/20260924-07/iface-2b-check/replay_author_2b.py
