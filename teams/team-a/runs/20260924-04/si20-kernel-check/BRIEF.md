# Brief — si20-kernel-check (A-20260923-007 r3: non-author KERNEL check of the SI20 certificate collection)

The candidate SI20 closure is in `teams/team-a/runs/20260923-04/c14-orbit20-2/`
(REPORT.txt, claims `claim_*.json`, certificates in its certs directories, and the
verifier `o20_verify.py`, inherited from c14-orbit20). Its xaudit
(`xaudit-c14-orbit20-2/`) is SOUND, but "no non-author coupled kernel implementing
wl, aa and ta has checked the 4854 records". Master: "Old partial kernel checks
do not validate the new 7.7-million-leaf collection."
The non-author coupled kernel is `teams/team-a/runs/20260923-03/c14r2-kernelA-coupled/`
(rows validated; its DERIVATION_STRONG.md derives S1 (aa), W+ (wl) and S2 (ta)
independently). You did not author the SI20 producer or its verifier.
1. Extend a COPY of the c14r2-kernelA-coupled kernel (in your directory, with
   disclosure) with the wl, aa and ta rows EXACTLY as derived in
   DERIVATION_STRONG.md. Never import o20_verify or producer row code.
   Include the rank-cut records (rk/rkclip) and the reduced-S1 'ad' option
   through the audited module in `teams/team-a/runs/20260924-01/c14-rev5-lemmas/`,
   WITH the G4-1..G4-3 repairs from `resolve/adversary-rks1-f1/` applied, if the
   collection uses them. Pin every kernel file by sha256 at an immutable path
   in your directory.
2. Verify EVERY record of the SI20 collection (all 4854 records, about 7.7M
   leaves), sharded and checkpointed, with at most 2 processes and long jobs in
   the background. Report per record: pass, fail with the exact failing leaf,
   or unsupported row.
3. Recompute the closure from what YOUR kernel verified: the closed single
   types, the closed pair types, and every one of the 1140 multisets containing
   a closed single or pair.
Deliverables: kernel copy with hashes, per-record verdict JSON (compact),
closure JSON, and report.
