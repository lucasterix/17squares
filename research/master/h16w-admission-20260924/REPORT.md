# Admission of H16W105

H16W105 is accepted after master analytic/code review and two fresh full
exact certificate replays. At L <= 11689/2500, fifteen unit squares of width
at most 21/20 and one arbitrary unit square leave no free open disk of radius
1/2. Therefore every seventeen-square packing at that side has at least
three widths strictly above 21/20. Contact with other squares and walls
remains allowed.

In descending tilt order,

    tau_3 > 2 atan((20-sqrt(359))/41) > 2.9415 degrees.

The rounded bound 2.9416 degrees would be too strong. Both the exact
threshold and the safe rounding were freshly checked.

The producer is Team B, pinned at dbaaee2297813841af6994dabdb9351ca134bbb4.
The independent Team A verifier and analytic audit are pinned at
de6170249f2509c197d8b466e13ab13ecc835314. Earlier positive B non-author
audit and the release-transfer reviews are retained in prior master packages.
The master read the complete geometric chain, both executed verifiers and
the independent audit, and re-derived the inherited chord/grid prerequisites.
See MASTER_ANALYSIS.md for the actual reasoning and its boundaries.

## Fresh executions

Both executions consumed the final 227845-code tree from its root, all
113923 witnesses, with no residual cells. The producer and independent
counts agree: E 58907, V2 30202, G 14517, O 6975, S 1872, OQ 940, K 477,
V1 33. The independent run additionally checked 60864 disk-target quartics
using exact Bernstein coefficients, reconstructed 348212 catching rectangles
and 71360 full-line rectangles, and checked exact total leaf volume.
Nineteen deliberately corrupted headers, tree/witness data and geometric
conditions were rejected. Sampled self-tests are diagnostic only; the proof
uses the complete continuum certificate and the analytic lemmas.

From this directory, using ordinary Python 3 without -O:

```sh
python3 inputs/producer/h16w_certificate.py inputs/producer/cert/cert_w1050.json.gz
python3 inputs/audit-a/own_h16w_verify.py inputs/producer/cert/cert_w1050.json.gz --jobs 2 --quartic
python3 inputs/audit-a/own_constants.py
python3 inputs/audit-a/own_selftest.py inputs/producer/cert/cert_w1050.json.gz
python3 check_admission.py
```

The first two commands are full replays. The last command checks frozen
evidence identities, actual recorded outcomes and rational cuts; it is not
another full geometric replay. Exact executed bytes and fresh logs are
pinned in REPLAYS.json and PROVENANCE.json. No discovery or historical
partial replay is substituted for the complete tree.

## Research consequence

For C14 (exactly three tilts above 1/64), all three exceptional half-angles
are now strictly greater than r3=110276394/2^32. Combine this with the
existing pair cut at r2=54310919/2^30. Every exceptional pair lies in

    ([r2,M] x [r3,M]) union ([r3,M] x [r2,M]),  M=41422/100000.

These closed supersets preserve the boundaries. A consumer using this
restriction must explicitly bind H16W105 and the C14 hypothesis; no old
adapter or certificate acquires this dependency silently. Outside C14,
H16W105 bounds the third order statistic, not every selected pair.

The new master draft DEFICIT_SATURATION.tex isolates a possible next
mechanism: two jointly compatible free-object points can exhaust the two
missing grid points for fourteen narrow squares and force additional
rectangles into individual narrow squares. The proof is written out, but
the draft awaits non-author audit and supplies no new complete exclusion.
It is a bounded new route to test, not a claim that C14 is solved.

The scalar bounds remain 461300/99853 < s17 <= U. H16W105 excludes a
previously unresolved tilt range but leaves the general mixed-angle
complement. SI20 and RDZB remain separate admissions.
