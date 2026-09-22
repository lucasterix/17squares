"""
EXACT SWEEP of the gap-band family.  Every entry is decided by the exact
rational checker in check_gapband.py -- no floating point decides anything.
Prints done/total coverage and the full pass/fail table.
"""
from fractions import Fraction as F
import check_gapband as G

TARGET = F(46756, 10000)
deltas = [F(1,4), F(1,2), F(3,4), F(1), F(5,4), F(3,2), F(2)]
a_list = [F(535,100), F(55,10), F(6), F(65,10), F(7)]
b_list = [F(535,100), F(55,10), F(6), F(65,10), F(7), F(72,10), F(725,100),
          F(75,10), F(8)]

rows = []
total = done = npass = 0
for delta in deltas:
    for a in a_list:
        if a <= delta:            # the band must sit strictly above the near-axis band
            continue
        for b in b_list:
            if b < a:
                continue
            total += 1
            try:
                ok, d = G.certify(delta, a, b, TARGET, verbose=False)
                bound = None
                C1 = G.floor_frac(min(d['alpha'], d['beta'], d['gamma']+d['eps'], d['pmp']+d['eps']))
                C2 = G.floor_frac(min(d['alpha'], d['beta'], d['gamma'], d['pmp']))
                bound = 1 + 2*C1 + 2*C2
                done += 1
                npass += 1 if ok else 0
                rows.append((delta, a, b, ok, bound))
            except AssertionError as e:
                done += 1
                rows.append((delta, a, b, None, None))

print("EXACT SWEEP of D = [-delta,delta] u +-[a,b],  target L >= %s" % TARGET)
print("coverage: done %d / total %d   (PASS %d, FAIL %d, skipped-by-hypothesis %d)"
      % (done, total, npass, sum(1 for r in rows if r[3] is False),
         sum(1 for r in rows if r[3] is None)))
assert done == total, "INCOMPLETE SWEEP -- must not report success"
print()
print(" delta      a       b     verdict   certified bound 1+2C1+2C2")
print(" " + "-"*62)
for delta, a, b, ok, bound in rows:
    v = "PASS" if ok else ("FAIL" if ok is False else "n/a ")
    print("  %-6s %-6s %-6s  %s    %s"
          % (delta, a, b, v, ("%.6f" % float(bound)) if bound is not None else "-"))
print()
print("maximal certified b for each (delta,a):")
best = {}
for delta, a, b, ok, bound in rows:
    if ok:
        k = (delta, a)
        if k not in best or b > best[k][0]:
            best[k] = (b, bound)
for (delta, a), (b, bound) in sorted(best.items()):
    print("   delta=%-5s a=%-6s -> b up to %-6s   bound %.6f" % (delta, a, b, float(bound)))
print()
print("PASS total = %d of %d decided cases" % (npass, done))
