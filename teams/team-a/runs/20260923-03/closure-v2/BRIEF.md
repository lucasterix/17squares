# Brief — closure-v2 (repaired write-up of the fifteen-core closure; documentary repairs only)

Inputs (read-only):
- Pinned original: `teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex`
  and `claim.json` at `7bac6d4` (sha256 c3809c47c0e61327...). NEVER edit these;
  they are pinned evidence.
- Team A adversary `teams/team-a/runs/20260923-01/xaudit-closure-writeup/`
  (RESULT.md and REPORT.txt: text repairs T1-T4, CERT-PROVENANCE, CONSTANTS).
- Resolutions `teams/team-a/runs/20260923-01/resolve/xaudit-closure-writeup-fw5f0/`
  (CONSTANTS replacement text, rs_constants.py) and the pinned replays
  `teams/team-a/runs/20260923-01/closeout/pin-route2/` and `pin-route3/`.
- Team B cross-audit of Route I: `git show ac19a81:teams/team-b/runs/20260923-01/xaudit-a-fifteen/AUDIT.md`
  (producer of the audit `9bb200c`). Findings D1-D4 and F1.

Write `FIFTEEN_CORE_CLOSURE_v2.tex` and `claim_v2.json` in THIS directory:
1. D1: fix the optional argument at line 184 of the original so it compiles:
   `[lem:gaps, with the master's repair {$E\subset[0,L]$}]`. Search the whole
   file for any other `]` nested inside an optional argument and fix those too.
2. D2: apply Team A's T1-T4 text repairs exactly, including removing the false
   C2 sentence ("chord lengths ... vary continuously") at lines 93-94 and in
   the Prop. R sketch (line 276), replaced by the correct statement
   (continuity only at strict pokes).
3. CONSTANTS: replace lines 80-85 and replay item 2 with the resolver's
   replacement text (rs_constants.py, 228 checks).
4. CERT-PROVENANCE: cite the non-author, hash-pinned replays of Routes II and III
   (pin-route2: 24 files, 3,086,627 leaves; pin-route3: 41 files, B0 and B1
   VALID) and Team B's regeneration and replay of Route I.
5. D4: "with separate producers and non-author verifiers".
6. F1: add a remark that Route I X-mode depends on STRUCT only through W1-W5,
   Pin and the X-lines (Team B re-derived these from TKPG and SAT), stated as
   the cross-auditor's finding for master's decision. Do not upgrade any
   status.
7. Audit record section: list Team A's adversaries (xaudit-joint-x-decide,
   xaudit-joint-lp-decide, xaudit-core-plus-x, xaudit-closure-writeup,
   audit-shared-deps), the pinned replays, and Team B's cross-audit (Route I
   SOUND; document SOUND-WITH-REPAIR; Routes II and III not audited by B).
8. D3: `claim_v2.json` with `producer_commit` set to the commit of the original
   (`7bac6d4`) and an `independent_audit` array with every audit and its
   verdict. Status stays `candidate`.
NO mathematical change: the theorem statement, domain, constants and proofs
stay the same except where a listed repair says otherwise. No TeX engine exists
here: check brace and bracket balance, environments, labels and refs with a
script, and say so. Also write `CHANGES.md` (or `.txt`): one line per change,
with the original line numbers, the reason, and the source finding.
