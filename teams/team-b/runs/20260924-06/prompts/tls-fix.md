# Worker prompt: tls — finite versioned corrections of TEAM-B-R05-TLS (B-20260924-009 rev 5)

Continued producer. Queue revision 17 (brief
`research/master/spatial-structure-20260924/TEAM_B_NEXT.md`, section "Delivered B
work: finite repairs before reuse"; master REPORT.md section "TLS session 1").
Launched by the Team B spawner on 2026-09-24. To resume, relaunch with this text
plus the RESUME NOTE.

---

You are Team B worker `tls`, producer of TEAM-B-R05-TLS. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\tls\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md (no git mutations; newline='\n'; update checkpoint.json). Report .md writes may be blocked: put the report text in your final reply.

Read the adversary audit teams/team-b/runs/20260924-05/tls-adv/AUDIT.md and the master's comments (`git show origin/main:research/master/spatial-structure-20260924/REPORT.md`, "TLS session 1").

Versioned corrections ONLY (no new search, no new scan, no mathematical extension): write `TLS_v2.tex` (the committed TLS.tex at ec6d3f2 stays byte-identical) with:
1. the window lemma: justify the needed inequality (delta < 2 sqrt2 - 2, so that phi(sqrt2) = sqrt2 - delta/2 > 1) explicitly from the hypotheses;
2. the positive-control "thinness" example: the original dilation example leaves the container; replace it by the admissible wall-centred dilation (verify it exactly with a small new versioned script if needed);
3. attribution corrections (the chord lemma is Lemma C of H16.tex at 370fcae, not "Lemma A"), the dependence of thresholds on L, and label Team A's PIN' as unadmitted;
4. the actual-contact distinction: E1 has 22 closed contacts; the count 24 includes two support-line equalities without geometric contact (teams/team-b/runs/20260923-02/e1-contacts/);
5. replace every stale "EXT461 pending" label: 461300/99853 < s_17 is master-accepted.
Also a `claim.json` addition of `*_as_repaired` fields only (never rewrite original statements), and `WORDING_FIX_V2.md` (if allowed; else in the final reply) listing every change with line numbers and sha256 of changed/new files, confirming all other files are byte-identical to ec6d3f2. Compile TLS_v2.tex in %TEMP%. Final reply under ~300 words.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json first; never modify committed evidence files.
