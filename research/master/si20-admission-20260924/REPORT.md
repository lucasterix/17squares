# SI20 admission

C14-SI20-FULL is accepted after master analytic/kernel review, a fresh full
independent geometric replay, and exact closed-domain union and counting.
No seventeen-square packing at L<=11689/2500 can have exactly three tilts
above 1/64 and a constant two-hole set in orbit si20. That orbit contains
{(1,1),(2,2)} and {(1,2),(2,1)} in the four-by-four core grid.

The existing C14-FOUND theorem supplies the core, typing and coupled-row
foundations. The master re-derived the additional S2 full-square separation
inequality and checked its twelve alternatives against the independent
kernel. MASTER_ANALYSIS.md contains the proof chain and the code review.
The producer and non-author audits retain authorship credit; the master
work integrates and checks their result rather than claiming its invention.

## Evidence

The producer collection is pinned at 431e83ccd300b35ddd68913445e46a7c6f35e41d.
The independent kernel is pinned through 62e782b7 in PROVENANCE.json;
the nineteen-step dependency map comes from de617024. Every imported file
matches its recorded SHA256. The release tarball is unnecessary for this
replay: the certificate and code bytes are frozen directly from Git.

Two fresh shards of the independently written verifier cover all 4854
records in all 34 jobs: 7732624 exact leaves, no FAIL, UNSUPPORTED or missing
record. The shards started with absent output files; no previous result
was resumed. The master checked all load-bearing code and reran negative
controls and 300 exact contacts for each of S1/S2. The first ad hoc control
wrapper misunderstood a tuple return value and failed before writing a
result; the corrected, saved replay_controls.py supplies the recorded run.
Finite controls are diagnostics, not the continuum proof.

Fresh angle-union checking closes fourteen single types and six same-cell
pair types. Its rational strip sweep covers the entire closed angle domain,
including boundary lines. Only equal-type pairs use label exchange; all
transformed certificates are directly rechecked under their own headers.
Three surviving exceptional squares would occupy only two cells, so two
would form an excluded same-cell pair. Independently, all 1140 multisets
have an explicit excluded single or pair.

## Reproduction

Run ordinary Python 3 without -O from this directory. Use new filenames
for a fresh run, because the inherited shard driver resumes an existing
output file.

```sh
python3 inputs/teams/team-a/runs/20260924-04/si20-kernel-check/sk_verify.py 0 2 fresh0.jsonl
python3 inputs/teams/team-a/runs/20260924-04/si20-kernel-check/sk_verify.py 1 2 fresh1.jsonl
python3 inputs/teams/team-a/runs/20260924-04/si20-kernel-check/sk_closure.py fresh_verdicts.json fresh_closure.json fresh0.jsonl fresh1.jsonl
python3 replay_controls.py
python3 check_admission.py
```

The first two commands traverse the geometric certificates. Check their
record contents, not just process exit codes: the inherited driver can
write a failed verdict and still exit zero. The final command binds the
frozen master records to exact headers, certificate lines and boxes, then
freshly recomputes the complete angle union. It does not rerun all geometric
leaves. REPLAYS.json identifies the actual invocations and their code/log
hashes. CHECKS.json is the master reconciliation result.

## What changes

SI20 is now a proved exclusion, independently of H16W105 and the rank-cut
adapter. It can be removed from future C14 residual lists. The original
round-2 merge's si20 residual is superseded by this stronger W+/S1/S2
theorem, not by changing its historical counts.

This does not admit the complete 19/21 constant or 188/190 moving merge.
That separate result needs its own coverage/enumeration integration. Si12,
moving residuals and configurations with four or more exceptional tilts
remain separate. E1 has seven exceptional tilts and is outside C14.
The unrestricted bounds remain 461300/99853 < s17 <= U; OPT and G are
unresolved.
