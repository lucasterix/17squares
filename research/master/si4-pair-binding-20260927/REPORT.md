# RR-20260927-120: one full SI4 pair bound to inputs and replayed

27 September 2026. Baseline a4ff5837250c077013992f03b90c1ef72362057f.
No new released Team A/B commits. Category: **Absicherung** of an existing
restricted certificate, with source recovery. No global bound change or
newly claimed complete packing-class exclusion. O4; examinations P0/P2/P8.

## What was checked

The required job mpairs_04_0e111e12-0e111e12_mm has only 193 compressed bytes,
one root and eight leaves. Its original bytes were available in Team A's
existing local artifact directory. They were read without changing any team
file, and their full hash was matched against the immutable original and
round-2 manifests before use:

    125ceba2393b6b32d5a53dc77b8dd1a2dad67b1e81fa7b6a30917bbfec7e248d

The original pair summary and entire original kernel-B verify.json also
matched their immutable manifest hashes. Extracted individual records are
retained with whole-source digests and exact selectors. The base pair summary
equals the merged round-2 entry exactly. Its signed single input has one
F interval J = [1162941/3200000,20711/50000]. The whole pair root equals J x J,
so no root-union algorithm or subdivision assumption is needed here.

Both unchanged kernels freshly checked the entire certificate: all eight
separating-axis alternatives, each with a positive exact single-row margin.
The full B job driver also checked the F-product and root coverage, and its
result equals the original individual B record. No other geometric tree or
single-certificate arithmetic was rerun. The script has a 45-second cap and
finishes in well under one second.

The first draft harness incorrectly required the independent centre bounds
and margins to be equal. They use different valid rational upper bounds on
sqrt(2), so equality is not a mathematical requirement. The final check records
both enclosures, verifies their inclusion and separately proves each exact
margin positive. This is a harness correction, not an error in either kernel.

METRIC_PROOF.md supplies a simple geometric explanation: the two centres lie
in one rectangle of width <39/40 and height <1/100, whose squared diameter is
<38029/40000<1. Their inscribed open half-unit disks must overlap. This uses
the already admitted label bounds and checks all rational endpoint estimates.

## Previously acquired evidence recovered

RR119 correctly said the SI4 round-3 release alone supplied only 12 of the
66 selected triple summary bodies. The separate round-2 summaries had already
been downloaded, checked and committed in watchdog-review-20260924-04, in
gzip form. This bounded review located those existing inputs; no network or
large archive acquisition was needed. All **66/66 selected triple summary
bodies** now match their individual A-record digests (59 old and seven new).
This is summary binding, not execution of those geometric certificates.

The selected pair has a new content-bound complete A/B replay, and the number
of supplied certificate-byte bindings in the 222-job ledger grows from 31 to
32. All other pending arithmetic, coverage and individual B obligations remain.
No historical ledger or frozen input is overwritten.

## Remaining gap and decision

The pair excludes precisely its signed typed J x J domain. The partial single
certificate excluding its complementary angles remains an unadmitted geometric
premise, as do the other required jobs. Therefore **full SI4/C14, the conditional
189/190 count, k7 and OPT remain unproved**. The global interval stays
23099/5000 < s17 <= U.

Next bounded master step: reconcile the source and independent execution for
the exact partial single msingles_04_0e111e12_m (70 boxes, 898 reported leaves)
with the already checked partition and its F interval. A small fresh replay
may be justified only for this named input if historical binding is inadequate.
This is not authorization for all 222 jobs. Reuse the finished pair check.

A007 remains closed; its next-run citation records this checkpoint. A030 and
B016 keep their original inputs, revisions and caps; receipt/start remains
unconfirmed. All older pending/deferred work and construction STOP gates persist.
