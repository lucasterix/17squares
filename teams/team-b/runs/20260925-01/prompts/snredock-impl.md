# Worker prompt: snredock (part 1) — implementation and immutable preregistration (B-20260923-004 rev 11)

Queue revision 28 (`6943f6e`). Master brief and gate:
`research/master/construction-gate-20260925/TEAM_B_NEXT.md` and `REPORT.md`
(RR-075/076, finding M4). Proposal:
`teams/team-b/runs/20260924-06/retro/PROPOSAL_NEXT_v1.md` (commit `bdf5c334`), with
the check `teams/team-b/runs/20260924-06/retro-check/CHECK_ADDENDUM_v2.md` (P1-P3).
Launched by the Team B spawner on 2026-09-25. To resume, relaunch with this text
plus the RESUME NOTE.

---

You are Team B construction worker `snredock`. Part 1 is IMPLEMENTATION AND PREREGISTRATION ONLY. You run no Stage 0, no smoke and no Stage P. Only tiny unit tests of your own functions are allowed, at most 2 CPU-min in total, labelled as unit tests.

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260925-01\snredock\ . It is a new versioned directory.
- Never modify anything outside it.
- Existing kernels and old outputs stay byte-for-byte unchanged.
- Copy the inputs you need into `inputs/`, with sha256 and source commit.

Rules:
- Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/CONSTRUCTION_RULES_v2.md and `git show origin/main:templates/EXPERIMENT_GATE.md`.
- No git mutations and no `git fetch`; use the existing origin/main refs.
- Python stdlib + Node; no dependency downloads.
- newline='\n'; checkpoint.json; never -O.

Build, with every file versioned and hashed:

1. **`sn_redock_v1.js`**: the rigid-group engine. It calls `teams/team-b/runs/20260924-04/cons-obst/lib/core_v1.js` UNCHANGED, via a pinned copy with a verified sha256 of d517369f….
   - Specify exactly:
     - the rigid coordinate expansion (group centroid, group frame, fixed internal offsets and internal frames);
     - frame rotation and reflection (the D4 elements);
     - translation;
     - the energy/overlap convention, which must be the core_v1.js energy on the expanded 17-square poses;
     - how D4 elements and continuous rotations can describe the same pose, and how duplicates are detected so that they never inflate distinct success counts. Use a canonical pose key on the EXPANDED poses, unordered by square label within identical-shape groups only if justified.
   - A negative energy or a small floating residual alone is never success.
2. **The M4 correction.** Group motion does NOT preserve k = 7 or the component graph (master exact countercheck: `research/master/construction-gate-20260925/CLASS_INVARIANCE_CHECK.json`; rotating {2,6,9,15} by (3/5,4/5) gives k: 7 → 11).
   - Every output record recomputes, from its actual poses, k (tilts > 1/64 rad, decided exactly where claimed) and the short-neighbour graph (exact |c_i − c_j|^2 < 5/4 in rationals when exact).
   - Initial group labels are recorded only as a parametrization.
   - No k = 7 theorem is ever applied to a search state.
3. **Admission path.** Exact admission, reusing:
   - `teams/team-b/runs/20260924-06/retro/exact_admit_n_v2.py`;
   - the master verifier `research/master/open-search-20260923/verify_rational_packing.py`;
   - `reference_U.json`;
   - Team A's `admit_indep_R2.py` for any L < U claim;
   - for the Stage-P target, `--reference rat:11689/2500`.
   Pin the full commit, path and sha256 of every one. A branch name, or a v1 pin when v2 runs, is insufficient.
4. **Retention.** Per CONSTRUCTION_RULES_v2, retain:
   - the best candidate;
   - every near/below-threshold state, with its raw numeric original before any repair;
   - the metadata of failed and unrun starts;
   - the seed source in every record.
5. **Controller `pilot_controller_v1.py`.**
   - It enforces aggregate CPU caps across subprocesses: Stage 0 <= 10, smoke <= 10, Stage P <= 30 CPU-min; total <= 50 CPU-min; <= 60 elapsed minutes for the executed pilot; <= 3 processes.
   - It records CPU, summed per-start wall time and elapsed controller time separately.
   - It keeps an append-only ledger that survives termination (fsync each line).
   - On timeout it stops and lists unrun starts; these are neither successes nor failures.
6. **`prereg.json`**, written and hashed BEFORE any stage CPU. It contains:
   - the sha256 of every executable/input with its full commit and path;
   - the P1-P3 repairs:
     - P2 (and P1) are FUNCTIONALITY gates, not power or superiority tests;
     - the balanced alternating P1/P2 execution order is fixed in advance;
     - full pins;
   - fixed thresholds of 80/100 (P1 mild) and 10/100 (P2 scramble), unchanged;
   - the perturbation distributions from the proposal and the seeds;
   - the per-start evaluation and iteration limits, as a RULE: the smoke measures cost, and final limits are frozen in a separate `prereg_final_limits.json` before Stage P, derived by a preregistered formula from smoke cost only and never from outcomes;
   - stop rules S1-S5 (S3: any exact L < U → stop, preserve bytes, deliver admission evidence);
   - the explicit statement that Stage W is NOT authorized.
7. **Integration controls**, implemented and NOT yet run beyond unit tests. They will run in Stage 0 after the non-author code check:
   - (1) Expanded rigid poses preserve internal geometry and unit frames, including reflections. The energy agrees with unchanged core_v1.js on the same expanded poses; state the bit-equality criterion, or a justified explicit tolerance, before P.
   - (2) E1V passes at side <= V through the NEW admission wiring. The nonpacking W and both SAC17 pose choices are rejected through the actual new path.
   - (3) Retention keeps the best candidate and failed/unrun metadata. Negative controls cannot produce a false admission.
   - (4) Bounds are enforced across subprocesses, and termination does not lose the ledger. Test this with an injected tiny cap.
   - Also an M4 control: reproduce the master's k 7 → 11 exactly through your classifier.

Deliverables: the code, `prereg.json` with its sha256 in checkpoint.json, and `IMPLEMENTATION.md`. IMPLEMENTATION.md describes the parametrization, the duplicate rule, the pins, the controls and exact replay commands. If its write is blocked, put the full text in your final reply.

Final reply: under ~500 words plus full texts, ending with 'FILES:' and sha256.

## RESUME NOTE (append when relaunching)

You are resuming part 1: read checkpoint.json; never alter prereg.json once hashed (write prereg_v2.json with a reason instead).
