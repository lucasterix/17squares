# Constant SI12: exclusion of the fourteen non-hole single types

This is a scoped computer-assisted proof using the already admitted analytic
foundation C14-FOUND and the structure-independent separation lemma S2.
It does not exclude the whole SI12 orbit.

## Statement and conventions

Put V=11689/2500, epsilon=1/64 radians, s=3937/4000,
d=V-4s=3693/5000 and gamma=V-4=1689/2500. Consider seventeen
closed unit squares with pairwise disjoint interiors in [0,L]^2, L<=V.
Suppose exactly three have unsigned tilt greater than epsilon, and the
other fourteen have tilt at most epsilon. In the C14 constant-hole class
with H={(0,1),(1,2)}, every exceptional square has one of the four signed
types 0001+, 0001-, 0102+, 0102-, in the C14 typing defined below.
Consequently only twenty multisets of three signed types remain. The same
statement transfers by isometry to each of the eight members of this hole
orbit. These labels describe fat-interval incidences, not containment of
an entire square in a hole.

Positions and signs are unrestricted within this class. Contacts are allowed,
including all angular and positional subdivision boundaries. An L<V packing
is considered inside [0,V]^2; the constant-hole hypothesis is with respect
to the C14 construction in this latter square.

## Exhaustive typing for this representative

C14-FOUND gives fourteen contained axis-parallel cores, one at every
occupied cell of the 4 by 4 grid, with fixed lower-left-coordinate ranges
[ks,ks+d] and [ls,ls+d]. Its wall/chain implications give the W14
four-covered open sets. The unchanged independent kernel reconstructs

    X4=(172481/64000,11811/4000)
       union (147339/40000,1261187/320000),
    Y4=(3693/5000,7937/8000)
       union (147339/40000,3937/1000).

For an exceptional square of width w in [1,sqrt(2)], its open fat interval
is the set of parallel section parameters where its chord exceeds gamma.
Its length is f=w-gamma(w^2-1)>=sqrt(2)-gamma. This last inequality follows
also by differentiating in w: 1-2 gamma w<0 on [1,sqrt(2)]. The accepted
chord argument requires the fat interval to avoid the corresponding
four-covered open set.

Every complementary component except the following is of length at most d:

    Jx=[0,172481/64000],
    Jy=[7937/8000,147339/40000].

Indeed, the two other x lengths are d-63/8000 and d-1347/320000;
both other y lengths are d. Moreover
(d+gamma)^2=(7071/5000)^2=49999041/25000000<2.
Thus no such shorter component can contain a fat interval. Every exceptional
square uses Jx and Jy.

Write C_k=(ks+d,(k+1)s) for the open phase bands. Jx meets precisely
C_0,C_1 and Jy meets C_1,C_2. Each connected gap left after removing these
bands has length at most d. For Jx the three lengths are d,d,
d-3867/320000; for Jy they are d-63/8000,d,d-63/8000.
An exceptional fat interval must therefore meet at least one of the two
bands on each axis. Give it label 0,1 or B on x, according as it meets only
C_0, only C_1, or both; give it label 1,2 or B on y. Prefix each label
with the component index 0 and concatenate. The nine cells are

    0001,0002,000B,0101,0102,010B,0B01,0B02,0B0B.

Each has two orientation signs. Weak endpoint inequalities in the typed
centre bounds retain contacts. The generic C14 typing implication needs
only an admissible type for each actual square, not uniqueness of every
relaxation label.

## Actual configurations imply the checked single-square relaxations

Fix one of the three exceptional squares and retain its centre and angle,
together with the fourteen shared core centres. Drop the other two
exceptional squares. Dropping them weakens the necessary conditions.
C14-FOUND supplies the typed centre bounds, wall constraints, poke/window
disjunctions, square/core separation and the coupled core variables. W+
may tighten the core ranges for this actual occupied-cell set; the kernel
retains the W14 typing intervals while tightening only core positions.
S1 is valid for the thirteen selected diagonal core pairs. S2 supplies
twelve necessary separating alternatives for this exceptional square and
each near-axis square. S2 concerns the actual near-axis centre, which is
also the centre of its contained core. Its proof is independent of H.

The original source labels S2 a candidate; this is obsolete. S2 was
separately admitted in the SI20 integration, whose complete proof and
non-author analytic/kernel audits are inherited here. Neither the SI20
orbit conclusion nor any unaccepted SI12 pair statement is a premise.

Use m=tan(t/2). For epsilon<t<=pi/4,

    1/128 < m <= sqrt(2)-1 < 41422/100000.

The left inequality follows from tan x>x for 0<x<pi/2; the last follows
by squaring 1+41422/100000. Thus the closed interval
I=[1/128,41422/100000] covers every actual exceptional tilt, with safe
overcoverage at both ends.

## Exact certificate premise, freshly verified

The source is immutable commit 1be0956d81204ec5c2e43305dadb2a8391a5b620,
directory teams/team-a/runs/20260924-06/c14r3-si12. PROVENANCE.json binds
all forty-two copied files, including fourteen headers, fourteen compressed
certificates and the original pin list. Each pair of certificate/header
hashes agrees with that pin list. The five executed generic checker/union
files are byte-identical to the already admitted SI20 independent kernel.
The copied kc_strong.py is not an executed dependency and is not required.

The new adapter was read in full. Its changes are the source root, pin
list and the SI12 representative/header check. Allowed devices, signs,
dimensions, independently generated cells and record checking are unchanged.
The union adapter replaces the hardcoded SI20 hole set only when generating
the typed universe. No sign symmetry is invoked: each of the fourteen
single-type jobs is checked separately, with sym01 false and no derived job.

The inherited kernel rebuilds genuine necessary interval rows, checks every
disjunction branch and closed split, and accepts only a strict rational
Farkas contradiction or a proved empty box. Fractions determine every
exclusion. Printed floating margins are informational only. The master
has already audited these generic rules and their analytic implications;
this integration checks their specific SI12 inputs and transfer.

The fresh master execution used absent outputs, with assertions enabled,
under a pre-recorded cap of ninety child CPU seconds and 120 elapsed
seconds. It checked all 535 original records, comprising 16186 exact
leaves, in about 2.24 child CPU seconds. There were no FAIL, UNSUPPORTED,
MISSING or empty leaves. Each record is bound to the original compressed
file, decompressed line hash and exact angle box. Input hashes were
rechecked after execution. All leaf counts reconcile by job and in total.

Actual row-use families were tc, ta, pk:np, pk:hi and pk:lo. The header's
additional valid strengthening flags do not turn into unsupported premises.
The independent union code and a separate master closed-interval sweep
both cover every endpoint and every interval between consecutive roots
throughout I for all fourteen signed non-hole types. This is not a
measure-only or finite-sample test. See CHECKS.json, MASTER_VERDICTS.json,
MASTER_CLOSURE.json, master_records.jsonl and EXECUTION.json.

The legacy captions `si20-kernel-check` and `producer_commit=431e83c` in
MASTER_VERDICTS.json are unmodified inherited strings, not the provenance
of this execution. The source and executed code are bound by PROVENANCE.json
and EXECUTION.json. No historical PASS cache was used as proof input.

## Conclusion and precise complement

Any actual exceptional square of a certified non-hole type would yield a
point in a relaxation just proved empty over all of I, a contradiction.
Only 0001+/- and 0102+/- remain. There are binom(4+3-1,3)=20 multisets
of three remaining signed types, independently enumerated by the closure
check. This proves the statement. Reflections/transposition carry the
constant-hole construction and unsigned-tilt convention to the orbit;
orientation signs are both covered, so the conclusion transfers.

Three squares in two remaining unsigned cells force a same-cell pair.
Excluding all six possible signed same-cell pairs would suffice to finish
SI12, but those pair exclusions are NOT proved here. The old partial pair
worker remains stopped. Nothing here treats moving-hole classes, all other
constant-hole structures or k>=4. In particular it gives no information
about the whole k=7 class and does not improve either scalar bound.

The relationship to the UNION of all other admitted exclusions has not
been fully classified. The admitted new item is this exact SI12 type
restriction, not a claimed count or percentage of globally new packings
excluded. Accepted WB95 may independently discard part of its angle domain.
