# RR-20260927-118: moving-pattern completeness and the SI4 typing interface

27 September 2026. Baseline 3fb357743d1327b85037c83e9dd72eabcb45dcfd.
No new released A/B commit. A remains 844153d3710d2ef0a13649e450917d1ebfd76c18,
B remains b11d08c9459bd23dac81f1cb670b40ecacc98058; WIP is not evidence.
This is the next previously earmarked SI4 master integration step, not a
restarted research pilot. **Category: Absicherung**, with a precisely admitted
structural interface. No new packing exclusion or unrestricted bound.

## The gap addressed

C14-FOUND already proves the token geometry and at-most-two-chain lemma.
Its admission explicitly did not certify a program's 190-entry pattern list.
RR104 completed one certificate's full initial/root tiling, but deferred the
actual-packing-to-moving-pattern and typed-cell mapping. This checkpoint
reconciles that interface without rerunning any certificate tree.

The producer table is pinned at 1be0956d81204ec5c2e43305dadb2a8391a5b620,
teams/team-a/runs/20260923-03/c14r2-merge/kernelB/w14_patterns.json.
The already admitted token proof and original non-author moving/typing audit
are reused. Master read the full moving-pattern, token reconstruction,
range/cover/typing and label-bound implementations in both retained kernels,
and the order-free closure rule in r2_closure.py. Only the displayed interface,
not every later closure dependency, is admitted here.

## Complete finite pattern model

By C14-FOUND, a nonconstant pattern consists of one or two disjoint straight
chains of consecutive cells in the 4-by-4 grid, with respectively one or zero
fixed holes outside the chains. Each chain has length 2, 3 or 4 cells.
There are 2*4*(3+2+1)=48 such chains. Therefore every actual moving pattern
occurs among:

- one chain and one cell outside it: 24*14+16*13+8*12=640 possibilities;
- two disjoint chains: 760 unordered possibilities.

This is a necessary model only. It does not claim that every choice has a
packing realization, or retains every relation between slider breakpoints.
Disjoint chains on the same line may be adjacent without merging: their
slider bands then have a gap. Shared cells would instead merge or violate
the token classification and are not treated as two chains.

The new checker enumerates these 1400 objects directly by their chain
endpoints. It neither imports the producer nor runs the older slider-subset
enumeration. Four rotations and a reflection generate all eight grid
symmetries. Every orbit stays inside the enumerated universe, and every
computed orbit fibre is checked equal to the full orbit of its representative.
Lexicographic minima give exactly 190 representatives: 80 with one chain and
110 with two. Orbit sizes are 2 (4 orbits), 4 (24), and 8 (162), summing to
1400. All 190 keys agree with the pinned producer table IN ORDER, not merely
in number. Thus the program's index si=4 is exactly

    ((((0,0),(0,1)),), ((1,2),)).

Grid reflection is also legitimate for actual configurations in [0,V]^2:
p maps to V-s-p, taking fixed gaps to reflected fixed gaps and slider bands
to reflected slider bands. Transposition exchanges the coordinate roles.
Frames transform with the squares; both tilt signs are retained later.
An actual packing with L<=V may first be regarded as contained in [0,V]^2.

## SI4 core and type correspondence

The checker reconstructs the one slider and thirteen fixed tokens from this
key, in the exact named order used by the kernels. It derives the W1 wall and
W2 fixed-row/column difference bounds using bounded all-pair relaxation.
All fourteen rational centre boxes agree exactly with the pinned table.
These are necessary ranges for actual cores, not actual positions assigned
to them. The original analytic validity is inherited from C14-FOUND.

For each coordinate it then constructs the union of open intervals with
at least four guaranteed core chords. Every interval between events and
every joining endpoint is handled separately; a missing isolated endpoint
is never silently merged into the open cover. Exact complementary-component
length tests use (length+gamma)^2>=2, without a rounded square root. The
surviving components agree with the source:

    x: [0,172481/64000], bands {0,1};
    y: [0,3937/4000], bands {0};
       [7937/8000,147339/40000], bands {1,2}.

For a tilted square its open fat interval A has length
f=w-gamma(w^2-1), with sqrt(2)-gamma<=f<=1 and f>d. It misses the open
four-covered set, and so lies in one closed complementary component of
length at least f. Every such component retained by the exact test is live.
The bands met by A are nonempty (otherwise A fits in a gap of length d)
and consist of one band or two consecutive bands (nonconsecutive bands
are separated by s+d>1). This proves the exhaustive e-j-j' labelling.

If A=(x-f/2,x+f/2) meets precisely bands j through j', then the necessary
closed inequalities are:

    x-f/2 >= j s                         if j>=1,
    x+f/2 <= (j'+1)s+d                  if j'<=2,
    x-f/2 <= (j+1)s,
    x+f/2 >= j' s+d.

Meeting open bands gives strict inequalities in the last two lines; relaxing
them to closed ones safely includes all contacts. The first two follow from
missing the adjacent open bands while meeting the selected bands. At walls,
the ordinary square-containment constraints supply the missing side.
With f_lo<=f<=f_hi these imply exactly the four label bounds in each kernel:
use f_lo for the first two lines and f_hi for the last two. The directions
were compared explicitly in both implementations.

Thus x has labels e00,e11,e01; the two y-components have respectively e00
and e11,e22,e12. Their product has 12 types, listed in INTERFACE_CHECK.json.
Three actual tilted squares, with repetitions allowed, therefore map into
one of C(14,3)=364 type multisets and one of their sign assignments. No
assumption that their types are distinct is made. Their half-angle parameters
lie inside [1/128,20711/50000]: tan(t/2)>t/2 for t>1/64, and the upper endpoint
is greater than sqrt(2)-1. The extra closed endpoints are a safe enlargement.

This establishes the actual-packing-to-typed-domain implication for SI4.
Order-free slot covariance was already checked at RR100 and is reused.
Neither sorted multisets nor eight symmetries are counted as an exclusion.

## Checks, scope and next step

check_interface.py imports no team modules and reads only the pinned table.
Its exact run passed in under one second. It checks all 190 representative
keys, but computes core boxes and typed components only for SI4. It does not
evaluate a Farkas leaf, revisit 24 single partitions, rehash the 293 MB asset,
or replay the selected 1.7-million-leaf tree. Those previous checks remain
available at their original evidence levels.

C14-MOVING-INTERFACE is admitted in this exact necessary-structure scope,
using the existing non-author analytic audit plus master source review and
new independent reconciliation. The whole SI4 exclusion is NOT admitted.
The remaining chain is all required round-2/typed job coverage and arithmetic,
the other needed round-3 records, and any fresh input-bound kernel-B execution
that admission actually requires. The old conditional 189/190 claim remains
conditional. No inferred percentage of OPT, no k7 gain and no scalar change.
Relevant obligations: O4; examinations P0 (scope), P2 (typing), P8 (coverage).

A007 stays closed. Its revision 19 only records this master-owned checkpoint;
A030 revision 1 and B016 revision 1 are unchanged, with starts still unconfirmed.
The next master step is a dependency ledger identifying exactly which released
round-2 jobs are needed for SI4's 364 multisets and their immutable complete
execution/coverage records. Reuse the newly settled pattern and type mapping.
No original worker, old audit or certificate sweep is restarted.
