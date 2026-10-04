# Non-author check prompts for wave 13 (Team B spawner, 2026-09-24)

Each check has its own worker directory, has no git mutations, uses stdlib Python
with exact arithmetic and explicit raises (never -O), writes newline='\n', and
keeps checkpoint.json. It reads teams/team-b/runs/20260923-01/WORKER_RULES.md.
Put the report text in the final reply if .md writes are blocked.

## tls-fix-check  (dir teams/team-b/runs/20260924-06/tls-fix-check/)

You did NOT author TLS. Light diff check of the tls worker's versioned corrections in teams/team-b/runs/20260924-05/tls/ against commit ec6d3f2 (`git show ec6d3f2:<path>`).
1. Every file committed at ec6d3f2 is byte-identical (sha256).
2. TLS_v2.tex fixes the five items listed in teams/team-b/runs/20260924-06/prompts/tls-fix.md.
3. The wall-centred dilation positive control is admissible. Check containment and interior-disjointness exactly and independently, with your own code.
4. The window inequality is actually derived from the stated hypotheses.
5. No claim is strengthened and no new mathematics is smuggled in.
6. claim.json only gains *_as_repaired fields.
Verdict: CONSISTENT / list of defects. Report in under 300 words.

## cons-frame-fix-check  (dir teams/team-b/runs/20260924-06/cons-frame-fix-check/)

You did NOT author cons-frame. Check the versioned repairs in teams/team-b/runs/20260924-05/cons-frame/.
1. Files used by completed batches are unchanged versus 702954e5 / c02f73e (sha256).
2. The new cache key is invariant under relabelling. Write your OWN permutation control: at least 3 random permutations of two committed configurations, plus one adversarial mismatched permutation. Show that the old key reproduces the defect and the new key does not.
3. The raw numeric original is retained before repair/dilation on every runner and pilot path. Give a code-path inventory and run the negative control per teams/team-b/runs/20260923-02/CONSTRUCTION_RULES_v2.md.
4. The corrections: the capacity discrepancy is attributed to index mapping (reproduce V2a-S971 if feasible in under 10 CPU-min); the 3x claim is replaced by the ratio 4.6 with 90% CI [2.23, 10.50], "not established"; the scope label is kept; no stale EXT461-pending wording remains.
No census rerun. Verdict CONSISTENT / defects. Report in under 400 words.

## retro-check  (dir teams/team-b/runs/20260924-06/retro-check/)

You did NOT author retro. Check teams/team-b/runs/20260924-06/retro/.
1. prereg.json predates every step-2 run record (mtimes plus content), and seeds/caps/thresholds were used as registered.
2. Controls (a)-(f) from teams/team-b/runs/20260924-06/prompts/retro.md are genuinely executed. Re-run (b) the n = 17 verifier equivalence and (d) SAC17 rejection with YOUR OWN exact code; re-run 3 random runs for byte-identical determinism.
3. Counts and rates are recomputed from the raw records.
4. SOURCES.md: open the cited public page yourself (reading only; no downloads) and confirm the quoted phrases and values. If unreachable, say so.
5. Any claimed HIT/REDISCOVERY is exactly verified with your own code, or the claim is rejected.
6. The report makes no n = 17 exclusion or bound claim; the 4 CPU-h stop was respected.
Verdict CONSISTENT / defects. Report in under 400 words.
