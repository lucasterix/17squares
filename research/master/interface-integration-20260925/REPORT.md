# Master integration: two admissions, two stopped consumers, one direct chord candidate

25 September 2026. Baseline: main `7228c84ba3937c475308f1d551602c4497b68d1d`.
Team A released mathematics read through `b4eff8cb8eb3e7206eca1a64cad76d0c2a3d5899`;
Team B `fa2d2314b487a953f1b46aa89b26b5af9242104b` is queue-24 receipt only.
The A-018 and A-019 reports and complete independent checkers were read.
Four unchanged independent checkers were freshly executed, each matching its
archived output byte-for-byte. Input commits and digests are in INPUTS.json.
No discovery search, mutable worker checkout or source modification was used.

Bounds remain **461300/99853 < s17 <= U**. No complete global complement is
covered. No improved packing, matching lower bound or k=7 exclusion is claimed.

## RR-20260925-062 — MULTI-NOTCH admitted

Validity: master accepted. Contribution: proof ingredient, with verification.
The non-author audit at A `039f9f47` (read through `bd6133d0`) supplies a complete
analytic check, not merely rational samples. Master accepts the exact
common-angle criterion for finitely many cardinal rectangular notches about
one prescribed centre: the positive-quadrant row hull has distance at least
1/2 from zero if and only if an avoiding orientation exists. An infeasible
instance has a rational certificate on a segment between two input vectors.
Equality is feasible, and repeated or collinear rows are included.

MULTI_NOTCH_V2.tex applies all four audit repairs: explicit use and repetition
of the per-angle NOTCH equivalence; a supporting-line averaging proof handling
all hull degeneracies; the world-frame cardinal table; and exclusion of tilted
notches. The optional uniform-box monotonicity corollary is included with its
geometric hypotheses required throughout the box. Rectangles from different
notches need not be disjoint. Its exact four-rectangle control is not a packing
of four owner squares. The strict two-row certificate and contact controls
were independently replayed. Finite samples do not supply the analytic proof.

This is a short extension of the already admitted NOTCH proof, in the same
shared-orientation family. It improves separate-notch angle elimination, but
not an exact model retaining the common angle and every obstacle. It adds no
demonstrated seventeen-square coverage. Fixed-square Q4/rotation-arc models
already decide the stronger fixed-obstacle problem. Decision: admit, reuse
when warranted, no further application campaign on the current si12 input.

## RR-20260925-063 — MULTI consumer: zero additional gain on the actual angle box

Validity: exact conditional arithmetic and model comparison checked; XR's
physical derivation remains separately pending. Contribution: no demonstrated
gain; a useful stopping decision for this named consumer.

The six radius-1/2000 centre pockets in si12 I7 x I8 pass the two separate
free-angle notch tests and fail their shared free-angle test. But their actual
narrow tilt arcs already fail a single notch uniformly, in both sign
conventions. The exact arc bound uses positive combinations of its endpoint
frames and a norm lower bound; the source implementation and rational
certificates were read and replayed. Therefore the free-angle comparison
overstates the gain on this input. No new packing-domain exclusion is admitted
through the unaudited XR foundation. Stop this consumer; reopening needs an
unresolved input surviving the actual existing angle-aware tests.

## RR-20260925-064 — FULL-COLUMN-FENCE admitted

Validity: master accepted after the complete non-author analytic audit and
fresh unchanged exact replay, including the rational E1-at-V control.
Contribution: proof ingredient and verification; no whole-class closure.

The admitted scope is the statement in FULL_COLUMN_FENCE_V2.tex: positive-size
rectangles with common edge and total unused height B<1 allow at most two
other centres in an adjacent open half-unit strip, at most one when
B<=2sqrt(2)-2. Occupied internal gaps cost more than sqrt(2)-1; at most one
external gap is occupied and costs more than 1/2. The proof includes every
height in the container and excludes the owning squares from its count.

For A disjoint side-s cores and qs<=V<(q+1)s, every generic phase has at least
A-q(q-1) full q-core columns. Positive-width truncations supply the required
rectangles. At the project constants A>=13 forces a full four-core column,
with no tilt restriction on the remaining squares. The same argument covers
rows. The A=15/16 clauses are vacuous for seventeen squares at L<=V by the
already admitted F15 result. The eleven-square statement is only conditional
at V=3.9 with A>=7, not an optimality claim.

Repairs O1--O3 are applied in V2. The original one-centre control attains the
count at s=1, not at the project s. The independent audit supplies and checks
a correct project-s control, now stated explicitly. The optional central-line
exclusion R5 is proved: a centre on the line would require a gap of at least
one. The outer half-unit boundaries remain excluded. NOTCH is mathematical
overlap, and its gap-cost argument is repeated for a standalone proof.

The geometric availability statement is an elementary consequence of existing
phase counting; its useful added content is the full-height strip conclusion.
This is not an independent family or proof that thirteen-core regimes are
impossible. A=10/k=7 still has no forced full line. Decision: admit and reuse;
do not expand the old consumer.

## RR-20260925-065 — Fence consumer: verified pair-row redundancy, quantified scope retained

Validity: the displayed two-centre rows and their exact redundancy certificates
are checked, conditional on the stated typing boxes. Contribution: no
demonstrated gain. Full XR integration is not performed here.

In the delivered si12 I7 x I8 model the only reachable full-line strips give
NOT(x0>22071/10000 AND x1>22071/10000) and
NOT(y0>63827/20000 AND y1>63827/20000). On each violating region the exact
typing intervals force squared centre distance <1. Thus the exact existing
T0/T1 separation already excludes both regions for every orientation. All
twenty listed XR windows are contained in their anchor windows. The original
strip count alone cannot reject a single centre on this input.

Do not overread the consumer's NX-F converse. Choosing token offsets to
realise one window on one line proves a pointwise existence statement. It
does not by itself provide one simultaneous choice of all token offsets on
all lines and columns. Master accepts the explicit pair-row redundancy and
window inclusions, not a global existential projection equivalence or a
runtime ceiling. A-019's next receipt should make that quantifier boundary
explicit; no additional computation is needed for this clarification.

The missing variables named M1 (owner/token offsets) and M2 (third exceptional
centre) are genuine omissions from this model. Reintroducing them is not
authorized by a null test. Decision: keep this application stopped. An
alternative direct projection is proposed below and needs its own audit.

## RR-20260925-066 — UNIT-CHORD-FENCE: a simpler centre-only candidate

Validity: author proof and exact controls; independent analytic audit pending.
Potential contribution: proof ingredient for O4/O5. No admission or new
complete-class closure. This is explicitly a specialization of existing
long-chord/core-probe reasoning, not a new family by relabelling.

Every line meeting one project near-axis core cuts its unit-square owner in
length at least one. Every other unit square with centre within half a unit
of the line contributes a chord longer than sqrt(2)-1. Consequently a full
line allows at most one other centre in the whole width-one band, combining
both sides. More strongly, a universal chord lower bound
min(1,sqrt(2)-2u) at offset u proves that its central closed band of radius
d/2=3693/10000 contains **no** other centre. The rational strict margin is
2-(7071/5000)^2=959/25000000.

With thirteen near-axis squares, at every generic phase at least one of the
four probe lines must satisfy both restrictions for the four exceptional
centres. This eliminates all thirteen owner positions from this necessary
condition. For rational centre boxes a sufficient rejection is an open
intersection of four unions of intervals (at most forty intervals in all).
The two rules must be satisfied by the same line. All other angles and all
transverse coordinates remain free. This is an explicit algorithmic input,
not an equivalent theorem-strength missing lemma.

The wide-band-only rule has exactly six 2+2 incidence patterns. Its rational
excluded cylinder around two x centres at 27071/20000 and two at 66441/20000
has radius 1/10000. A four-square exact control avoids all 16 probe-band boxes
(64 positive SAT margins) but violates this cylinder condition. Hence probe
occupancy alone misses the added chord information. It does not separate
this rule from full line-packing constraints, which imply it. Nor does this
four-square control give an extendible seventeen-square configuration.

An exact analytic gate proves the wide-band-only test is inactive everywhere
in the existing 13.5-degree pinning root boxes. **Do not rerun those roots to
benchmark that test.** The central-band/combined test is different: a rational
projected x-box demonstrates that it can reject where the wide-band test
does not. That control is not a feasible root of the complete C13 model.
Its actual overlap with FOLD/HM, and any cheaper evaluation, remain unknown.

Decision: A-019 revision 2 receives one bounded non-author extension audit,
plus a comparison on an existing immutable C13 input if informative. No full
search, automatic fourteen-degree reopening, or new owner-position model.
Preserve B's independent stage 1 and compare only in stage 2. Any claimed
gain must survive the actual existing necessary model, not just our weaker
projected control.

## Running master admission

The complete C13-T135 fresh replay is still running under its original
two-process/4500-second cap. Roots 0, 2, 3 and 5 have closed; the remaining
roots must finish. No C13 admission is asserted in this checkpoint and no
second run is requested. Master has read the full analytic/code chain and
continues final closure reconciliation separately. Every CLOSED root is a
complete box exclusion via exact arithmetic; an unfinished root is not.

## Reproduction

`python3 research/master/interface-integration-20260925/chord_check.py`
reproduces the author's exact control output; assertions must be enabled.
The three LaTeX files compile offline with cached Tectonic resources.
INPUTS.json pins the unchanged independent scripts, reports, archived outputs
and both geometric inputs. The four *_REPLAY.txt files record fresh runs.
Run independent scripts in fresh temporary output directories. The fence
application reads its immutable input through Git and validates its digest;
the fence audit additionally receives the pinned E1 JSON as its argument.
Do not execute checkers in a frozen evidence directory.
