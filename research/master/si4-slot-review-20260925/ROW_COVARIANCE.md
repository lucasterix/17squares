# Exact three-slot correspondence in the released decoupled kernels

Source pin: 1be0956d81204ec5c2e43305dadb2a8391a5b620.
This is a source/interface derivation, not a new geometric packing theorem.
It concerns the N=3 **decoupled** mtriples jobs. The coupled extensions and
their extra core variables are not required by this selected job.

## Variable and row map

Let pi be a permutation of {0,1,2}, mapping old square labels to new labels.
Move each square's region, angle interval and angle sign together. Send
coordinate 2i+a to 2pi(i)+a for a=0,1. The fixed structure and core keys
are unchanged.

- `pk:i:side:option[:part]` maps by replacing i with pi(i).
- `tc:i:core:option` maps by replacing i with pi(i); the core is unchanged.
- For `tt:i:j:okg`, i<j, let i'=min(pi(i),pi(j)), j'=max(pi(i),pi(j)).
  Send the owner o to pi(o), retain its axis k, and send g to g if
  pi(i)<pi(j), otherwise to -g. The target is `tt:i':j':pi(o)kg'`.
  The sign flip is ESSENTIAL when the canonical ordered pair is reversed.
  Owners are single-digit in the parser; this claim is only N=3.

The underlying separation is

    g n_o . (z_j-z_i) >= support_sum.

Both the difference and g change sign under pair reversal; the same physical
owner normal and support sum remain. Hence the actual inequality is identical.
Its centred coefficient dictionary is simply permuted, and its right-hand
interval (B) or upper endpoint (A) is unchanged. Interval multiplication by
an exact sign and exact negation commute with the pair reversal.

The constructor forms each centre box exclusively from that slot's region,
signed angle interval and the unchanged structure. Thus bounds, midpoints
and halfwidths permute. A coordinate split travels with the same coordinate,
same rational threshold and same <= / >= side. This remains true after any
number of splits by induction; empty-box status also permutes.

Poke and square/core rows use only one slot and unchanged core data. Their
interval expressions therefore commute with this relabelling term for term.
Square/square rows have just the two-slot form displayed above. There is no
two-square-only coefficient in any of these decoupled row definitions.

## Full branch sets and certificate trees

A valid poke end has the alternatives np,m0,...,m4. Each m branch has exactly
p,lo,hi in decoupled mode. Each square/core branch has the eight options
xr,xl,yu,yd,u+,u-,v+,v-. Each square/square branch has both owners, both axes
and both signs. The map above bijects these full option sets, including the
square/square branch labels after sign reversal.

Nonnegative Farkas multipliers stay attached to the renamed rows. Their
weighted upper right-hand sum is unchanged. The coefficient-error correction

    sum_j max(abs(Slo_j),abs(Shi_j))*halfwidth_j

is unchanged because its terms are permuted. Thus every positive margin
remains the same. By induction over empty leaves, Farkas leaves, coordinate
splits and full disjunction nodes, a valid decoupled certificate tree
transports under any slot permutation.

This proves covariance of the checker expressions. It does not prove that
every moving-pattern index represents every actual packing, or that the
released roots tile every required domain. Those are distinct obligations.

## Exact implementation controls and reuse limits

`kc/xa_lib.py` is byte-identical to the source used in the accepted SI20
admission and imports only Fraction and itertools. No xa_math.py import
exists here; the absence of xa_math.py from that accepted directory is not
a changed-source defect. Kernel B is a separate interval implementation.
We do not require A and B to produce identical row enclosures in general.

For the first released chh_ppp root, each kernel independently passes all six
slot permutations: 3024 row comparisons, 2484 option comparisons and 72
coordinate-split comparisons. Both independently enumerated pattern lists
give the same key at index 4:

    chains = (((0,0),(0,1)),), fixed holes = ((1,2),).

Agreement of that index is not a new complete enumeration/completeness proof.
The selected root is replayed through each unchanged tree checker; both close
all eight leaves with the same exact normalized minimum margin.
These finite controls exercise the written correspondence; they do not replace
its generic derivation or admit all 1322 roots of this job.
