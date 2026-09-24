# Worker prompt: er6-plus — wording repairs W1-W4 of TEAM-B-R03-ER6PLUS (continued producer)

Queue task B-20260924-006 revision 3 ("consolidate W1-W4 wording repairs for the
six specified three/four-obstacle and seven five-obstacle cases"). Launched by the
Team B spawner on 2026-09-24. To resume, relaunch with this text plus the RESUME
NOTE.

---

You are Team B research worker `er6-plus`, producer of TEAM-B-R03-ER6PLUS. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-03\er6-plus\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md (no git mutations; newline='\n'; update checkpoint.json).

Read the adversary's audit teams/team-b/runs/20260924-03/er6-plus-adv/AUDIT.md (and FINAL_REPLY.md): W1 (the sentence "a packing in D_T has 11-14 near-axis squares" is empty because D_T is proved empty), W2 ("every bound is sharp" means sharp for the strip-capacity method, not for packings), W3 ("three or four obstacles suffice" means the six listed sets only), W4 (the rho threshold statement; read its exact wording and the adversary's repair). Apply exactly these wording repairs in ER6PLUS.tex (and in claim.json only via new `*_as_repaired` fields; never rewrite the original statement fields). No mathematical change: the checker erp_check.py, erp_kernel.py and every output file stay byte-identical to the committed producer commit `55fc512` (verify with `git show 55fc512:<path>` hashes). Recompile in %TEMP% (never commit build products). Write `WORDING_FIX_W.md` if allowed (otherwise in your final reply): every changed line before/after with line numbers, sha256 of changed files, and the byte-identity confirmation. Final reply under ~300 words.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json first; never modify code or output files.
