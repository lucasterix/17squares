# Worker prompt: cons-frame — reuse repairs (B-20260923-004 rev 8)

Continued producer. Queue revision 17 (brief
`research/master/spatial-structure-20260924/TEAM_B_NEXT.md`; master REPORT.md
section "Construction and frame elimination"). Launched by the Team B spawner on
2026-09-24. To resume, relaunch with this text plus the RESUME NOTE.

---

You are Team B worker `cons-frame`, producer of the frame-elimination census. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\cons-frame\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260923-02/CONSTRUCTION_RULES_v2.md (no git mutations; newline='\n'; update checkpoint.json; <= 2 processes). Report text in the final reply.

Read the non-author check teams/team-b/runs/20260924-05/cons-check-cons-frame/CHECK.md (in particular its finding N1) and the master's comments.

Repairs before any reuse (do NOT rerun the completed census or re-check the 666 exports):
1. CAPCACHE defect: a sorted-square key stores order-dependent square indices, so a relabelled configuration can select the wrong physical core. Repair it in NEW versioned runner/tool files (never edit files a completed batch used), and add an explicit permutation (relabelling) control: the same physical configuration under several square permutations must give identical cache hits and identical selected cores; a deliberately mismatched permutation must be detected.
2. Raw retention: on every runner and pilot path, retain the raw numeric original BEFORE repair/dilation, alongside the repaired/dilated export (new versions of the retention code; negative control per rules v2).
3. Corrections of the report (as `REPORT_CORRECTIONS_v2.md` if allowed, else in the final reply): the alleged float-versus-exact capacity discrepancy (L3 export V2a-S971) is misdiagnosed — the cause is the index mapping; correct the "3x" statement (ratio 4.6 with 90% CI [2.23, 10.50]; a 3x advantage is not established); keep the scope label (restricted; excludes nothing); replace stale "EXT461 pending" labels.
Deliverables: the versioned files, the permutation control and its output, the retention control, the corrections file, checkpoint.json. Final reply under ~400 words plus the full text, with sha256 of new files.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json first; never modify files used by completed batches.
