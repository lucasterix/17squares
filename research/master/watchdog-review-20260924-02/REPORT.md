# Watchdog review 2: free-disk mechanism and exact verifier defect

24 September 2026. Baseline main: 995a141936d2d025707f205b80f5a80d9b784cfc.
New Team A delivery inspected through 6e3b8861083be25e480fabc97db39c87753dab46
(substantive release 2a0b546e; subsequent cut3 erratum 6e3b8861).
Team B is unchanged at 2aa767005e6283eafeb351d6904dbf6f92c9ecb0; its WIP
backup is not a release. The current master policies are unchanged from the
previous review. No team worktree was modified and no extra worker was launched.

**Bounds unchanged: 461300/99853 < s17 <= U.** No new claim is admitted to
the packing-theorem registry. This checkpoint classifies a delivered mechanism
and confirms a concrete defect in its currently unused helper.

## RR-20260924-010: SI20FD / P2, O4

**Validity:** independently audited candidate, with fresh master checks of
outer coverage and applicability of the reported defect. Full new tree replay
and complete master proof admission were not performed.

**Contribution:** candidate proof ingredient; no additional actual 17-square
packing class is excluded beyond accepted C14-SI20-FULL. The candidate is not
a new unrestricted bound or a result for k>=4.

### Exact domain and reason it is useful

For L<=V=11689/2500, the proposed empty class K consists of fourteen
near-axis closed unit squares (tilts <=1/64, Fix cores for constant holes
H={(1,1),(2,2)}), a square T1 satisfying the cell-0101 rows, a square T2
satisfying cell-0202, and a free open disk D of radius 1/2. The sixteen squares
have disjoint interiors and lie in [0,V]^2; D also lies there and misses them.
T1 and T2 have unsigned tilts in (1/64,pi/4]. Contact is permitted.

In a C14 packing with the two specified T cells, the open inscribed disk of
the third exceptional square is such a D. This explains precisely how the
mechanism introduces information from the seventeenth object, beyond a model
that only constrains sixteen squares. It is an actual-body/free-space mechanism
using C14 structure and exact linear contradiction trees, not an independent
global proof route with all structural premises removed.

The nine affected C14 multisets are already within accepted SI20-FULL. But
K uses a disk in place of the third square: emptiness of this enlarged class
is stronger than its packing corollary. We do not claim that the complete
K-emptiness assertion is logically subsumed by the accepted packing theorem.
It may be useful as a reusable ingredient even with zero new packing coverage.

The old producer text has stale lower-bound, pending-SI20 and candidate-C14
wording. Current canonical STATUS controls those statuses. C14 foundations
and SI20-FULL are accepted; remaining work on this alternative concerns its
own proof, precise row dependencies and certificate consumption. The historical
label does not create a new unproved foundation or retract an accepted one.

### Checks actually performed

Read the producer statement, non-author findings and analytic arguments relevant
to the disk reduction, rank restriction, support rows and coverage. Inspected
the defective support function and the auditor's coverage code. Copied source
files directly from the immutable Git tree, with hashes in PROVENANCE.json.
All eight compressed certificates, the proof and fd_core match their entries
in the producer manifest (manifest-check.txt). Other manifest entries were
not claimed checked by this selected comparison.

Freshly ran the non-author `xa_verify.py cover` on all eight pinned certificate
files. It checks the disk-radius bound, every job header's centre/radius,
the four sign combinations of tilt coverage, and the closed cover of
F'={Lambda<=x<=y, x+y<=V}. Result:

- 469 disk-centre boxes and 17,321 jobs;
- 16,792 T1-only strips, 368 T2-only strips, 161 all-tilt jobs;
- **zero pair-tilt jobs** (the cover checker rejects such a job);
- all outer coverage checks pass.

This is `cover-replay.txt`. It is not a fresh verification of the millions
of interior tree leaves. The delivered non-author full-tree audit remains
evidence at the independently-audited-candidate stage. Its nine fixed exact
sixteen-square free-radius controls are also delivered evidence; no fresh
master replay of those nine geometries is asserted here.

### Next decision

Do not continue computation on si20 or spend hours repeating its redundant
alternative tree proof merely to raise a counter. Defer full admission until
a concrete new consumer makes it useful. Preserve the existing interaction
worker; compare its output with this mechanism at the next design boundary.

Before any residual pilot, name one still-open target and state which missing
constraint D adds. If a proposed control specifies only a reduced relaxation
point, restore or quantify the omitted centres/angles: inability to fit D in
one arbitrarily completed configuration says nothing about all completions.
For a fully specified exact sixteen-square configuration, a certified maximum
free radius below 1/2 excludes only that configuration's completion by a
seventeenth square. A uniform new box exclusion needs uniform hypotheses.

Only after this cheap test and justified added information may one bounded
pilot be considered. The unused pair-tilt helper must be repaired and checked
before pair-tilt reuse; alternatively a consumer can explicitly forbid such
jobs. Neither a failed search nor a surviving reduced witness is a blanket
method ceiling. The k>=4/k=7 complement remains untouched.

## RR-20260924-011: F1 / exact soundness defect, not a packing obstruction

**Validity:** the reported counterexample is confirmed against the actual
pinned producer function by master. **Contribution:** technical/soundness
progress, with a precise reuse gate; no change to packing bounds.

`fd_core.phi_rel_low` claims a lower bound on
phi(D)=|cos D|+|sin D| for D=sigma1*t1-sigma2*t2. It takes the minimum of
corner values unless sin(D) crosses zero. Because the rational angle box
extends slightly beyond pi/4, opposite-sign tilts can make D cross pi/2.
There phi equals 1, while every corner value may be greater than 1.

Exact instance: both half-angle intervals are [41/100,41422/100000], signs
(+,-). Set m1=m2=828427/2000000. Then m^2+2m<1, so both true unsigned tilts
are below pi/4, and sin(t)>1/64, so they exceed the lower threshold. The
actual producer function returns

8578910417927838559 / 8578721864985961441,

whereas the support sum at these true tilts is

21961330772079050243560241 / 21961326095303774107560241.

The first fraction is strictly larger. `check_f1.py` imports the pinned
producer function and proves these comparisons exactly; `f1-replay.txt`
records the positive rational excess. The auditor independently supplied
this counterexample; this master check verifies it against the source itself.

The defective helper is called by the two-tilted-square row constructor.
Fresh outer-coverage inspection confirms this particular release never
constructs such a job. Therefore F1 is not a counterexample to SI20FD's
executed certificate, much less to the separately accepted SI20-FULL proof.
The producer's generic T-T paragraph in PROOF.md also needs a correction
before that paragraph can justify future reuse.

### Candidate repair and its exact domain

For boxes 0<=m_i<=M<1, sigma_i in {-1,1}, put t_i=2 atan(m_i),
beta=2 atan(M)<pi/2. The extrema of D occur at corners, by monotonicity.
If signs agree, D lies in [-beta,beta], where cos D>0 and sin D is strictly
increasing. A zero of sin D is detected by its corner signs. If signs differ,
D has one fixed sign and |D| lies in [0,2beta] with 2beta<pi; cos is
monotone in |D|, so a zero of cos D is detected by its corner signs. A zero
of sin in this latter domain can only be D=0, also detected at the boundary.

If either corner range brackets zero, the universal bound phi>=1 is safe.
Otherwise the connected D interval lies entirely in one quadrant. On that
interval phi''=-phi<0; its minimum is at an endpoint, and those endpoints
are corners. Thus the minimum corner value is a valid lower bound.

This proves the proposed additional cos-zero guard for the stated domain.
`check_f1.py` also runs 8,100 exact finite sanity checks; those samples are
not the proof. This is a master proposal for non-author review, not a silently
patched producer release. A reusable checker must enforce its declared input
domain and test same/opposite signs, zero crossings and boundary contacts.
Preserve frozen bytes and version the repair with a corresponding prose fix.

## Other delivery and persistent follow-up

Team A's cut3 erratum at 6e3b8861 adopts RR-008: uncovered angle-box points,
not established feasible full-relaxation models; nine summary-only jobs;
no-gain scoped to cff8876f. This is a wording/scope correction, not new coverage.
Queue 14 is acknowledged in the handoff, but its formal next-run receipt
is still promised, not assumed delivered.

The handoff identifies the generated round-2 summaries in release asset
`team-a-c14r2-certs-20260924.tar` under `team-a-c14r2-20260924`, with per-file
pins in RELEASE_R2_FILES.txt. The old pending reconstruction task is updated:
first consult the immutable release locator/full hash and obtain only the
needed pinned summaries. No release download or full round-2 replay was
performed in this pass. Do not substitute the mutable work4 collection.

Team B's addenda/FD2 work remains awaited; no duplicate audit is requested.
SI20FD full admission is deferred for relevance, not put on an automatic
replay loop. New actual smaller packings, contradictions to accepted results
or useful many-tilt information retain priority.

## Reproduction of this bounded review

`python3 research/master/watchdog-review-20260924-02/check_f1.py`
replays the actual-function counterexample and the finite repair controls.
For outer coverage, extract the eight `run/r0` through `run/r3` certificate
files listed in PROVENANCE.json from its source commit using `git show`, check
their manifest hashes, and run `inputs/xa_verify.py cover` with those eight
paths. The checker imports the adjacent copied `xa_geom.py`. No network or
active team checkout is required. No full tree traversal or TeX compilation
is claimed at this checkpoint.
