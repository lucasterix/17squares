# Worker prompt: iface (stage 2) — compare with NOTCH / centre-star; availability or aggregation (B-20260924-011 rev 2)

Queue revision 22 (`7779d0f`). Master brief:
`research/master/centre-stars-20260924/TEAM_B_NEXT.md`; notch input guard in
`control/STATUS.md` (RR-053/RR-054). Runs after stage 1 (`prompts/iface.md`) and its
non-author adversary (`iface-adv`). Launched by the Team B spawner on 2026-09-24.

---

You are Team B research worker `iface`, continuing in your own directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-07\iface\ . It is your ONLY writable directory.

Read your stage-1 files (MECHANISM.md, INTERFACE.tex, REPORT.md, checkpoint.json) and the adversary report teams/team-b/runs/20260924-07/iface-adv/ (AUDIT.md or its transcription).
- Apply any repairs the adversary requires, as versioned files (`*_v2`). Never overwrite stage-1 files.
- If the adversary found the stage-1 lemma FALSE, say so first.

Rules as in stage 1: WORKER_RULES.md, no git mutations, exact arithmetic, never -O, newline='\n', checkpoint.json.

Now read:
- `research/master/centre-stars-20260924/` (NOTCH_AND_CENTRES.tex, REPORT.md, CHECKS.json, TEAM_B_NEXT.md);
- `research/master/centre-stars-followup-20260924/REPORT.md`;
- the notch-input guard in `control/STATUS.md`.

Team A owns the analytic audit of NOTCH: do not audit NOTCH itself.

Tasks:
1. Compare your stage-1 mechanism with:
   - the candidate sharp notch criterion (distance(0, segment[(a,d),(d,b)]) >= 1/2 in its notch domain) and the collective gap budget;
   - the 4.6743 centre-star ceiling (the witness passes every directed square/incircle constraint but NOTCH excludes its centres);
   - accepted shared-angle / wall-core / all-chord information and the joint witness.
   Say what each excludes that the others do not.
2. Derive ONE actual availability or aggregation statement for forced rectangles in an unresolved class, explicitly assessing the k = 7 complement. Alternatively give an exact obstruction to the proposed aggregation. Either answer is a result.
   - The master's aggregate consequence: four sufficiently wide forced rectangles sharing a right edge, with height >= 3937/4000 in height V, admit at most one extra centre in the adjacent half-unit strip. Can the common-edge and width premises be obtained from an actual residual class?
   - Identify which forced rectangles and centre ranges are ACTUALLY available: wall-forced, core-forced or otherwise proved.
   - The inputs must be genuinely unresolved and must meet the size AND alignment requirements (see RR-053/RR-054: XR rectangles have sides <= 811/2500; the S1J pins have disjoint projections).
   - Four near-axis squares alone do not supply the premises.
   - A conditional sum with no proved inputs is not progress.
3. Continue/stop decision justified by new information.
   - No new census, repeated LP, TLS seam campaign or renamed global missing lemma.
   - No automatic pilot.

Deliverables: `AVAILABILITY.tex` (complete proof, or the exact obstruction with an exact checked counterexample), an exact control script, and `REPORT_STAGE2.md` per control/RESULT_REVIEW.md.

Final reply: under ~700 words, plus the full REPORT_STAGE2 text, ending with 'FILES:' and sha256.

## RESUME NOTE (append when relaunching)

You are resuming stage 2: read checkpoint.json first; never overwrite stage-1 files.

## Queue revision 23 addendum (spawner, 2026-09-25; B-20260924-011 rev 3)

This addendum is added before stage 2 starts. It supersedes the NOTCH inputs named
above.

**NOTCH version.** Use the ADMITTED NOTCH version:
- `research/master/notch-admission-20260925/NOTCH_AND_CENTRES_V2.tex`;
- `research/master/notch-admission-20260925/REPORT.md` and `TEAM_B_NEXT.md`.

**What changed in NOTCH.**
- Positive dimensions suffice. Common-edge truncation needs only a transverse
  projection overlap of positive length between the two cores.
- The old 1/sqrt(2) minimum width is unnecessary.
- Four cores of height >= 4809/5000 in height V satisfy the at-most-one gap
  budget, provided the remaining stack/centre premises hold. This replaces the
  3937/4000 statement in task 2.
- A count of four nearly aligned squares alone does not prove those premises.

**MULTI-NOTCH is not a dependency.** MULTI-NOTCH (`MULTI_NOTCH.tex`, the
common-angle theorem) is a master CANDIDATE with a Team A audit queued. You may
compare with it, but do not use it as a dependency.

**NX scope.** The consumer's NX converse was too strong. Only the forward
redundancy implication is valid, and only for rectangles contained in larger
obstacles. Logical redundancy of exact same-angle rows does not prove
computational uselessness. No speed gain has been demonstrated; make no speed
claim.

**Target.** One proved availability/aggregation statement on a precisely stated
unresolved class, especially k = 7, or an exact counterexample to a specified
proposed implication.
- Do not rename the unproved global availability claim as a lemma.
- Do not treat the known construction as an exhaustive template.
- Return the explicit new mathematical information, its applicability and its
  unproved complement.

## Queue revision 24 addendum (spawner, 2026-09-25; B-20260924-011 rev 4)

This addendum was added before stage 2 started.

FULL-COLUMN-FENCE is a master CANDIDATE with a Team A audit queued:
- `research/master/full-column-fence-20260925/FULL_COLUMN_FENCE.tex`;
- `research/master/full-column-fence-20260925/REPORT.md` and `TEAM_B_NEXT.md`.

Its scope:
- It forces suitable lines for A >= 13.
- It handles the entire strip.
- It does NOT force A = 10.

Compare with it only after your independent mechanism, which is already recorded
in stage 1. State whether your mechanism reaches the A = 10 complement or merely
recovers the smaller regime. Do not use FULL-COLUMN-FENCE as a dependency. Do not
duplicate the master's C13 replay.
