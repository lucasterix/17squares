# Brief: c14-cut3 (queue A-20260924-013 revision 1, priority 4)

**Accepted by master** (research/master/h16w-admission-20260924/MASTER_ANALYSIS.md at e0e12a3, lines ~133-141):
in the exactly-three-exceptional C14 class, EVERY exceptional half-angle m = tan(t/2) exceeds
r3 = 110276394/2^32 (from H16W105: w(r3) < 21/20, and w is increasing up to sqrt2 - 1). Combined with H16-R3,
- every pair of exceptional squares lies in [r3,M]^2 intersected with ([r2,M] x [r3,M]) union ([r3,M] x [r2,M]);
- every triple has all three coordinates >= r3 and at least two >= r2;
where r2 = 54310919/2^30 and M = 41422/100000. Keep the cut boundaries closed and keep all overlaps. This is an
analytic domain reduction. It is NOT an automatic authorization of an unreviewed kernel adapter, and it must NOT be
applied to pairs outside C14 (four or more exceptional squares).

Task, in this order:
1. **Exact comparison before any tiling.** Baseline: the round-2 merge at cff8876f
   (`teams/team-a/runs/20260923-03/c14r2-merge/`, on-disk certs/ and the open-box lists in the job summaries) and the
   per-orbit ledger `teams/team-a/runs/20260924-06/c14-residual-ledger/` (ledger_jobs.json: the residual jobs of
   si 12, si 4 and si 138 at L2).
   - For every residual job, take its OPEN boxes (depth-exhausted '-' and time-limited 'T').
   - Decide EXACTLY (Fraction) whether each box lies entirely outside the cut domain, meets it only partly, or lies
     inside it. Mind the sign convention: m is a signed half-angle in the job coordinates, and the cut is on |m|;
     re-derive the mapping from C14X.md / the kernel code and state it.
   - Report per job, per sign class and per multiset: boxes removed, boxes reduced, boxes unchanged.
   - Report which sign classes or multisets become fully covered by (certificate + cut), and which residuals are
     unchanged. A "no gain" result is a valid deliverable.
2. **Adapter only if needed.** If some class closes only with the cut, the certificate plus the cut must be bound by a
   consumer adapter. The adapter pins the hypothesis (exactly three exceptional squares, H16W105 and H16-R3 as the
   master-accepted sources), every coordinate, the closed boundaries, and the executed module hash. It must extend the
   repaired rank-cut adapter `teams/team-a/runs/20260924-01/resolve/adversary-rks1-f1/c14_rankcut_s1red_repaired.py`
   (sha256 d02989df...) or be a new versioned module. Do NOT modify any existing file.
   A non-author scope-and-boundary audit follows, run by the spawner.
3. Do not rerun previously closed domains, and do not launch a broad replacement tiling. If boxes that the cut
   REDUCES but does not remove need new tiles, only estimate the cost; do not run them. The next planning boundary
   decides.
4. Note: si 4 has a running continuation (`teams/team-a/runs/20260924-06/c14r3-moving/work4`, started 16:06) that
   changes si 4's open boxes. Use the frozen cff8876f state as the baseline, and optionally report the current work4
   state separately, read-only.
5. Controls: E1 lies outside C14. Check the 23 relaxation witnesses against the cut domain; a witness inside the cut
   domain is expected to stay unexcluded.

Bounds: 461300/99853 < s_17 <= U. Use at most 2 compute processes.
