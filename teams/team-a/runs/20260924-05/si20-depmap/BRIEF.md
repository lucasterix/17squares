# Brief: si20-depmap (queue A-20260923-007 revision 4; bounded consolidation)

Goal: give master ONE compact, exact dependency map for integrating the candidate SI20 closure
(release `team-a-si20-20260924`, `teams/team-a/runs/20260924-04/si20-release/SI20_RELEASE.md`).
No new geometry, no repeated audit, no new leaf replay.

Inputs (read-only): the producer `teams/team-a/runs/20260923-04/c14-orbit20-2/`, its adversary
`xaudit-c14-orbit20-2/`, the non-author kernel `teams/team-a/runs/20260924-04/si20-kernel-check/`, the closure
audit `teams/team-a/runs/20260924-04/si20-closure-audit/` with `resolve/si20-closure-audit-f0/`, and the accepted
C14-FOUND: `research/master/.../MASTER_LEMMAS.tex` at f2ed548 (find the exact path with git ls-tree at f2ed548).

Deliver `DEPMAP.md` plus `depmap.json`:
1. Statement of SI20 exactly as released (quantifiers, L <= V, closed squares, boundary contact).
2. For each proof step (typing, S1 rows, S2, W+, the pk/tt/tc/ch/lc/hc rows, domain union, the 14 single types,
   the 6 same-cell pair types, the pigeonhole over 1140 multisets): the lemma it uses (C14-FOUND item by its label in
   MASTER_LEMMAS.tex, or S2 as a candidate), the file(s) that certify it, their sha256 (recompute), which kernel row
   type checks it (producer kernel and non-author kernel), and which audit verdict covers it.
3. The kernel/union files: every module executed by both kernels with sha256; the union and closure JSON files;
   the release asset members that contain them (list the tar members; do not re-upload).
4. Check and state that the rank-cut adapter is NOT a dependency of SI20 (grep; name any file that imports it).
5. Wording: find every place (producer, adversary, audits, release note) where the S2 demonstration/witness text could
   be read as "the witness survives every S1 row"; quote the line and propose the corrected wording (do not edit the
   frozen files; write the proposals into DEPMAP.md).
6. The exact residual C14 list after SI20 (si 12, si 111/120 partial, moving {30,138}, {4,136}) as stated in the
   release; flag any inconsistency between documents.
Keep it compact (DEPMAP.md under ~250 lines). Bounds context: 461300/99853 < s_17 <= U accepted; OPT and G open.
