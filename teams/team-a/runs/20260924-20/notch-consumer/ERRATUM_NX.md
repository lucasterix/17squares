# Erratum to Lemma NX (spawner acknowledgement, queue revision 28; master review RR-20260925-059 at ecd6413)

The frozen report in this directory is kept unchanged. Read Lemma NX with this corrected scope.

**Valid (forward implication).** Suppose a model keeps the SAME tested orientation and exact avoidance of each
obstacle O, and int R is contained in int O. Then every model-feasible pose satisfies every sound NOTCH consequence of
avoiding R. Adding that consequence therefore cannot change the model's exact feasible set, nor its exact projection.

**Withdrawn (claimed converse).** The report also says the NOTCH consequence is *equivalent* to the original two
avoidance rows on the notch domain. That is FALSE when R is a strict subset of O. The master gives an exact
counterexample in `research/master/notch-admission-20260925/check.py` / `CHECKS.json`:
- a tested square with centre (9/20, 0) and frame (3/5, 4/5);
- a = 7/30 and b = 23/80;
- R+ = [-99/100, 0] x [a, a+1] and R- = [-1, 0] x [-b-1, -b];
- O+ = [-99/100, 1/100] x [a, a+1], which contains R+.

The criterion holds at equality and the square avoids both R, yet it does not avoid O+.

**Unaffected.** The consumer's conclusion stands: it STOPPED and claimed no new exclusion. DEFER stays. Since
positive-size NOTCH is now admitted, the raw-XR minimum-size guard is no longer a universal prohibition. A future
consumer still needs genuine alignment, gap and common-angle information on an unresolved domain.
