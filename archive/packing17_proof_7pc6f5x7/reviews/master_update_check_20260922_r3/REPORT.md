# Master update check after rounds 2 and 3

22 September 2026. This checks new project results since the previous master
audit at 14:43 UTC. No web or external sources used; no agents spawned.

## Assessment

There are substantive new exclusion theorems. The exact upper construction
and the unrestricted certified lower bound 4.5625 are unchanged. These
results constrain possible packings below U; they do not establish G.

1. FC1: the elementary five-chain argument proves
   L >= 2 + 3/(cos b + sin b) when all seventeen unsigned tilts are at most b.
   At V=11689/2500 this forces some tilt above 7.45 degrees, improving the
   earlier 5.3116-degree requirement and subsuming the four typed-cell domains.
   I read the proof and cross-audit and independently checked the constant.
   The interval-graph argument correctly supplies a five-chain, whose two
   end contributions are at least 1 and three inner terms at least 1/w(b).

2. SC1: in the fifteen-core class, the branch f1+f2>D is excluded; thus
   f1+f2<=D necessarily. The new pinned-column and interior-corner lemmas
   support an exact certificate over all angles and all allowed translations.
   Its independent geometric replay reports 16120/16120 leaves, no failures.
   I read SAME_CELL.tex and the detailed cross-audit, independently verified
   all sixteen angle-domain tilings and their counts (13336 exclusion leaves,
   2784 leaves outside the branch), and recomputed the corollary margins.
   I did not repeat the third-party per-leaf geometry replay in this check.
   Consequence: both extra tilts exceed 2.40 degrees and at least one exceeds
   18.19 degrees. This replaces the former 13.8259-degree requirement in this
   class. It does not eliminate every pair with a common forced column:
   the proved exclusion is the F>D branch, not all same-column configurations.

3. FF1: if all tilts are at most 8.03 degrees, at least four squares must
   exceed 1/64 radian. Its new ingredient is a long actual-square chord
   crossing each of three pinned tilted squares, reducing the four-line
   capacity for the fourteen other squares to thirteen. I read the full
   proof and cross-audit. My rational replay independently confirms the
   required phase window at b=8.03 degrees has width greater than 0.000058.
   The general statement requires sigma>=bmin, as the cross-auditor found;
   the coordinator says this is included in the manuscript version.

## Previous master corrections were incorporated

The coordinator's surviving-angle note is now v2, explicitly retracting
the both-tilts cutoff and the free-relative-angle equivalence. My exact
asymmetric angle witnesses were replayed. The reflected phase-order pair
was also replayed, and the pure phase-order route is marked refuted. The
new round targets joint chord budgets and actual cores, as recommended.

The 13.83-degree cutoff error is not being reintroduced by SC1: SC1 gives
a NEW, separately proved lower bound of 2.40 degrees for each extra tilt,
while its 18.19-degree bound still applies to AT LEAST ONE.

## Three reporting qualifications to preserve

U1 — the claimed universal 0.0115 slack is unsupported. The independent
auditor explicitly labels the scan at leaf centres COMPUTED (eye). Its
smallest observed SAT margin about 0.01151 is not a proved uniform bound
over the full continuous domain. Nevertheless the certificate's positive
interval margins do rigorously prove SC1. The phrase "true SAT slack of
the class >=0.0115" in REGISTRY.md and "true slack >=0.0115" in the 20:20
round report overstate the evidence. SOLUTION.tex also calls this a slack
"in the supremum norm", although the scan measured directional SAT gaps.
Replace by: "At the sampled leaf centres the smallest observed directional
SAT margin was about 0.0115. The exact interval certificate establishes
strict positivity separately on every relevant leaf." Do not use the
sampled margin to enlarge a domain or prove stability.

U2 — round bounds down when using them as certified thresholds. REGISTRY's
FF1 entry says the delta=0 case is excluded up to 8.29 degrees, whereas
the independently enclosed mechanism threshold is about 8.289282 degrees.
The certificate supports 8.289, not the rounded-up 8.29, as a stated
guaranteed cutoff. The manuscript correctly uses 8.289/8.141/8.031.

U3 — the alternative-scale witness proves feasibility of the relaxation
at the specific s'=12303/12500. It does not prove feasibility at every
s below the critical scale, or necessity of one particular inequality
in every possible exclusion proof. The family-C cross-auditor already
states this qualification (F4); the 20:20 round report's "any exclusion
must use gamma+d<sqrt2" repeats the stronger meta-claim. The rigorous
conclusion is that a uniform argument covering both s and s' cannot
exclude the relaxation: the argument must distinguish those parameters.

These are reporting/scope qualifications. I found no new refutation of
FC1, SC1's proved branch exclusion, or FF1's certified instances.

## Live next round and research priority

The coordinator lists round 4 with H1 (joint-budget relaxation), H2
(actual core positions), F2 (four or more tilted squares), and E2
(directional counting). At the filesystem check, only F2's initial
checkpoint was present in r4; no new r4 theorem was available to audit.

This is a sensible division. H1 and H2 address the remaining F<=D branch
of the fifteen-core class through different information. F2 and E2 are
needed for the much broader complement. Even a complete fifteen-core
exclusion would establish an additional structural constraint, not the
global optimality theorem. Preserve both global routes alongside it.

The 4(sqrt2-7071/5000) excess bound remains a conjecture. If used as H1's
target, define the exact atom list and excess functional before proving
it; numerical minima or a parameter reduction are not its proof.

## Reproducibility

`check_updates.py` uses only Fraction arithmetic and imports no worker code.
`update_certificate.json` records the independently checked constants,
all sixteen exact tilings and source certificate hashes. All checks pass.
The script explicitly distinguishes these checks from the pre-existing
independent geometric replay of SC1. No full optimality proof is claimed.
