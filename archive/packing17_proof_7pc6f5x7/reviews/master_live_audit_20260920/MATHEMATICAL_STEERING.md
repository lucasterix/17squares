# Two concrete mechanisms for the next round

These are proved auxiliary lemmas, not a proof of the packing optimum. They
separate the finite local task from the global complement.

## A. A branchwise translation-affinity lemma

Write z=(a,t,L), and let z*=(a*,t*,U) be an admissible base configuration.
For every pair, a branch consists of its four vertex inequalities. Retain all
branches valid at z*; a branch invalid at z* has a strictly negative atom and
stays invalid in a sufficiently small neighborhood of its centres and angles.
There are finitely many branches, so the same neighborhood can be used for all.

Let B range over every assignment of retained branches to pairs. For each B,
choose a finite subset A_B of its pair and wall atoms that vanish at z*, and
let J_B be every square whose angle occurs in those atoms. Suppose there exist
nonnegative multipliers satisfying the following exact identities at z*:

    sum_{k in A_B} lambda_Bk grad g_k = e_L;
    sum_{k in A_B} mu_Bjsk grad g_k - rho_Bjs e_L = -s e_{t_j}

for every j in J_B and s in {-1,1}. Each branch may use a different subset
and different multipliers. Then z* is a local minimum of L. In fact, for any
nearby admissible configuration with L<=U, the angles in J_B equal their base
values for whichever retained branch assignment B witnesses admissibility.

Proof. Pair atoms are C^2 functions of the angles and affine in centres;
wall atoms are C^2 in their one angle and affine in centres and L. No second
derivative involves L, and every nonzero second derivative involves an angle.
On a fixed sufficiently small closed neighborhood their second derivatives
are bounded. Hence there is C<infinity, uniform over the finite atom set, with

    |g_k(z)-grad g_k(z*).Delta| <= C eta r_B

for k in A_B, where eta bounds every centre and angle increment and
r_B=max_{j in J_B}|Delta t_j|. This follows directly from the second-order
Taylor integral: angle-angle products are at most eta r_B and mixed
angle-centre products are at most eta r_B. The vanishing base value is used.
The estimate is independent of Delta L. If J_B is empty the remainder is zero.

There are finitely many B,j,s; set M=max sum_k mu_Bjsk. Choose eta>0 small
enough to retain no previously invalid branch and to have M C eta<=1/2.
For an admissible nearby z, choose its witnessing B. All atoms in A_B are
nonnegative there. If Delta L<=0, their second identity gives

    0 <= sum mu g <= -s Delta t_j + M C eta r_B.

Both signs imply r_B<=r_B/2, hence r_B=0. All relevant remainders vanish.
The first identity now gives 0<=sum lambda g=Delta L, proving L>=U.
This proves the lemma, including multiple branch contacts. QED.

Application task: find and replay these certificates with every atom involving
square 9 deleted. It is enough to consider the remaining pairs' retained
branches; ignoring a square only weakens the constraints. A numerical report
about 1024 reduced branch assignments is not yet the required exact proof.
A quantitative tube requires a certified common radius and coefficient bounds.
No assertion here covers the global complement or an entire slider family.

## B. Robust LP multipliers on a continuous angle box

Fix a branch assignment, or only some pair branches and otherwise omit pair
constraints. Include any chosen wall atoms. At fixed angles write every
selected atom as

    g_k(a,t,L)=A_k(t).a + b_k L + c_k(t) >=0,

where a has 2n centre coordinates and b_k is either zero or one. Select ANY
constant rational weights lambda_k>=0 and put

    r(t)=sum lambda_k A_k(t), b=sum lambda_k b_k,
    c(t)=sum lambda_k c_k(t),
    R(t)=sum_l max(r_l(t),0), H(t)=(1/2)sum_l |r_l(t)|.

For every admissible packing satisfying these selected branches, all centre
coordinates lie in [1/2,L-1/2]. It follows term by term that

    r(t).a <= L R(t)-H(t).

Combining this with 0<=sum lambda_k g_k gives

    0 <= (b+R(t)) L + c(t)-H(t).

If b+R(t)>0, this proves the rigorous lower bound

    L >= [H(t)-c(t)]/[b+R(t)].

In particular, if a whole angle box T has b+R(t)>0 and

    c(t)-H(t)+U(b+R(t)) <=0    for all t in T,

then it admits no packing with L<U in the selected branches. Both conditions
can be proved with outward rational interval bounds. If b+R=0 at a parameter,
one must handle it separately; c-H<0 then already proves infeasibility.
Keeping b>0 is an easy way to avoid that exceptional case.

This is a complete proof of a box-valid inequality without assuming exact
translation equilibrium throughout the box. At r=0 and b=1 it recovers the
usual LP dual lower bound -c. Numerical multipliers are only a proposal: round
them to nonnegative rationals and replay the displayed inequalities exactly.
The inequalities automatically account for the resulting equilibrium residual.
Angle-dependent centre half-widths can replace 1/2 for a sharper variant.

To share work across many discrete assignments, use certificates supported
only on wall atoms and branches already fixed at a search node. Such a
certificate excludes every completion of that node, because the omitted pair
constraints only restrict feasibility further. This observation does not
remove the obligation to cover all branches and all angle boxes.

The next deliverable should be an actual nonzero-width box and branch-cover
certificate, independently checked, preferably outside the tilt region already
excluded. Reporting LP optima on a mesh or merely rewriting s17 as an angle
minimum does not meet that deliverable. A finite cover of the whole global
complement, or a separate structural theorem, is still needed for optimality.
