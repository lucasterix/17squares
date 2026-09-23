# Master acceptance of the fifteen-near-axis exclusion (F15)

Decision, 23 September 2026: **accepted relative to the recorded, inherited
TKPG and TA1 foundations**. For every L<=11689/2500, an admissible packing of
17 unit squares has at least three unsigned tilts strictly greater than
1/64 radian. Equivalently, the entire class with at least fifteen tilts at
most 1/64 is excluded. Boundary contact and unrestricted remaining rotations
are allowed. This does not change the unrestricted side-length lower bound.

## Route accepted

The master accepts Route I-X of the fifteen-core delivery. This is not a blanket
acceptance of all STRUCT claims or of every alternative closure route.
Frozen sources, exact source commits, hashes and all 36 compressed continuum
certificates are recorded in PROVENANCE.json. The argument and independently
written checker are `inputs/JX.md`, `inputs/CROSS_AUDIT.md` and
`inputs/xa_check.py`. The master read these in full and checked the derivation.

The producer labelled I-X conditional on STRUCT. Cross-audit finding F1 narrows
that dependency to elementary statements W1-W5. The master adopts that finding
for this route, for the following reasons.

Put V=11689/2500, s=3937/4000, d=V-4s=3693/5000,
iota=(1-s)/2, sigma0=1-d/64 and delta0=sigma0-s>0.
Each near-axis square contains its centred core of side s. The token/gap
foundations put full-row cores in their stated coordinate bands and give a
constant missing row after exchanging axes if necessary.

* W1 follows immediately from actual-square containment: a core's lower
  coordinate p satisfies p>=(w-s)/2>=iota, and its upper coordinate is at
  most V-iota.
* W2 is a direct separating-axis inequality. If two such squares satisfy
  |Delta y|<=d, an almost-horizontal normal gives
  1<=|Delta x|+d/64, hence |Delta x|>=sigma0. An almost-vertical normal
  would force |Delta x|>=64(1-d)>16>V, impossible. All sign choices and
  separation equality are included.
* W3 follows by applying W2 to consecutive members of a full row, starting
  from W1 at each wall. This gives exactly P^-_k and P^+_k in JX.md.
* W4 orders the three exceptional-row cores using their overlapping open
  vertical ranges. The token assignment on each generic phase piece then
  gives their probe indices. Taking one-sided limits pins the core at a jump;
  W1/W2 give the endpoint bounds. This does not require the disputed
  additional assertion STRUCT X(5).
* W5 is the transposed W2 chain from a wall through the unbroken full rows
  below or above the missing row.

Thus W1-W5 are proved here from the accepted foundations and actual-square
separation. The route does not assume STRUCT's Corollary K, its case list for G,
or its X(5). No theorem-strength missing structural premise remains in I-X.

## Remaining analytic links checked

Fat chord intervals have length f=w-gamma(w^2-1), gamma=V-4. On
1<=w<=sqrt(2), f>=sqrt(2)-gamma>d: gamma+d=7071/5000<sqrt(2).
The TA1 band argument and the elementary component proof in JX.md therefore
give nine column types and four possible missing rows, all 36 classes.
Boundary types, skipped token values and relabelling of the two exceptional
squares are covered by the actual class list, not omitted by a conjecture.

W1-W5 guarantee adjacent lines meeting four near-axis squares. On those lines
the two exceptional open chords lie in the five closed gap windows and have
total length at most gamma. At a strictly positive poke, the relevant chord
endpoints are affine and continuous near the component boundary, so taking
one-sided limits gives the window rows. No global continuity claim at a
supporting edge is needed. Zero-angle/zero-poke cases use the non-poke branch.
The signed poke-sum inequality is still necessary if either poke is nonpositive;
zero K forces nonpositive poke. All eight separating-axis alternatives for the
exceptional pair and all window alternatives are included.

The interval coefficient bounds are outward enclosures, including the width
maximum at 45 degrees. Nonnegative rational Farkas multipliers applied to the
selected necessary rows yield a strict contradiction uniformly on each leaf
box. Empty variable boxes are excluded directly. Complete closed angle-box
tilings, both orientation signs and the justified pair exchange cover the full
continuum. There is no SC1 shortcut in the accepted X-mode replay.

## Fresh master computation

`master_replay_X.json` reports:

* 36/36 classes, each with complete coverage and zero errors;
* 20844 angle-box pairs, including 128 empty variable boxes;
* 755924 exact Farkas leaves, zero SC1 leaves and zero failures.

`master_tamper.txt` records 15/15 controls passing, including rejection of
missing branches, altered multipliers and enlarged boxes. Exit status alone
is insufficient for this checker: the master also inspected `pass`, all class
coverage/ok/error fields and the tamper verdicts. The replay uses no saved
acceptance summaries. The two summary JSON files in inputs/certs are historical
producer data, not premises of the master's fresh verification.

Reproduce from the repository root, without -O:

```
python3 research/master/fifteen-review-20260923/inputs/xa_check.py research/master/fifteen-review-20260923/inputs/certs --mode X --scale 3937/4000 --procs 2 --out /tmp/fifteen-master-replay.json
```

Inspect the complete JSON result, including all 36 class coverage fields;
never pass --nocover. The final write-up v2 and its non-author documentary audit
are delivered by Team A at ef27daf; this acceptance rests on I-X as specified
above, not on compilation of that multi-route article.

## Exact remaining gap

Packings with at least four tilts above 1/64 are wholly outside this theorem.
The exactly-three class is the current C14 investigation and remains only
partly excluded. E1 has seven tilts above 1/64 and is untouched. Neither
OPT nor G is settled. Acceptance here also does not retrospectively promote
other uses of STRUCT or the alternative I-R, II and III certificate packages.
