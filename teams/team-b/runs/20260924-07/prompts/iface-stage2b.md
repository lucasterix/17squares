# Worker prompt: iface (stage 2b) — UNIT-CHORD-FENCE comparison (B-20260924-011 rev 5)

Queue revision 25 (`61ef939`). Master brief:
`research/master/interface-integration-20260925/TEAM_B_NEXT.md`. Stage 2 had
already started when revision 25 arrived. Following the queue policy ("stage-2
update only; preserve active workers") it was not interrupted. This bounded
addendum runs AFTER stage 2 and its adversary `iface-notch-adv` have delivered.
Launched by the Team B spawner.

---

You are Team B research worker `iface`, continuing in your own directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-07\iface\ . It is your ONLY writable directory.

Rules: WORKER_RULES.md; no git mutations and no `git fetch` (use the existing origin/main refs; the spawner fetches); exact arithmetic; never -O; newline='\n'; checkpoint.json. Never overwrite stage-1 or stage-2 files; new files get the suffix `_2b`.

Read, in this order:
1. Your stage-1 and stage-2 files and checkpoint.json.
2. The audits `../iface-adv/` and `../iface-notch-adv/` (AUDIT.md or their transcriptions). Apply their required repairs as versioned files if not already done.
3. `research/master/interface-integration-20260925/`: TEAM_B_NEXT.md, REPORT.md, UNIT_CHORD_FENCE.tex (an author candidate with a Team A audit queued; it is NOT a dependency), MULTI_NOTCH_V2.tex and FULL_COLUMN_FENCE_V2.tex (both admitted in the precise scopes of REPORT.md).

Tasks (bounded, analytic, no new campaign):
1. Compare UNIT-CHORD-FENCE's centre-only condition with your own mechanism. The condition: a full four-core line has an empty central band of radius 3693/10000 and at most one other centre in the band of radius 1/2; for A >= 13, some line at each phase satisfies both.
   - State exactly whether your mechanism addresses the A = 10 / k = 7 complement, or only recovers the A >= 13 regime.
   - If it addresses A = 10, give the precise class and proof status.
2. Separate the two kinds of offset choice: linewise offset choices versus one simultaneous choice. Linewise choices do not prove a simultaneous one.
3. Keep two things separate: logical information gain (new excluded configurations) and potential evaluation savings (redundancy of exact rows). Claim no speed gain without a demonstration.
4. Update the stage-2 continue/stop decision if this comparison changes it.

Do NOT:
- run a new census, a large LP or an FD2/TLS campaign;
- replay C13;
- audit UNIT-CHORD-FENCE itself (Team A owns that audit).

Deliverable: `REPORT_STAGE2B.md` per control/RESULT_REVIEW.md, plus an exact control script only if a new exact claim is made.

Final reply: under ~500 words plus the full text, ending with 'FILES:' and sha256.

## RESUME NOTE (append when relaunching)

You are resuming stage 2b: read checkpoint.json first.
