"""Take the feasible LP point of the modelled system at fixed rational tilts and evaluate ALL atoms of R
with myR.py, to see which unmodelled atoms fail."""
import sys; sys.path.insert(0, '..')
from fractions import Fraction as Fr
import joint_lp as J, myR

def frame(m, sigma):
    return (J.c_of(m), sigma * J.a_of(m))

def check(kind, k, r, m1, s1, m2, s2, extra=J.poke_sums, verbose=True):
    tp = J.make_type(kind, k=k, r=r)
    out, st = J.decide(tp, J.Tilt(s1, m1, m1), J.Tilt(s2, m2, m2), extra_pair=extra)
    if out[0] != 'feasible':
        if verbose: print(kind, k, r, m1, s1, m2, s2, "-> infeasible", st)
        return None
    z = out[1]
    sq1 = ((z[0], z[1]), frame(m1, s1)); sq2 = ((z[2], z[3]), frame(m2, s2))
    if kind == 'const':
        breaks = {0: (J.S, J.S, J.S), 1: (J.D, J.S, J.S), 2: (J.D, J.D, J.S), 3: (J.D, J.D, J.D)}[k]
    else:
        breaks = (J.D, z[4], J.S)
    atoms = myR.evaluate(sq1, sq2, r, breaks)
    bad = myR.violated(atoms)
    if verbose:
        print(kind, k, r, "m1=%s s%+d m2=%s s%+d" % (m1, s1, m2, s2), "LP feasible; labels:", out[2])
        print("   point:", [str(t) for t in z])
        print("   myR violated atoms:", len(bad), "total excess %.6g" % float(myR.total_excess(atoms)))
        for b in bad[:12]:
            print("      ", b["name"], "%.6g" % float(b["excess"]))
    return z, bad, atoms

if __name__ == "__main__":
    check("switch", None, 3, Fr(2,5), 1, Fr(2,5), -1)
    check("switch", None, 3, Fr(2,5), 1, Fr(2,5), 1)
    check("switch", None, 1, Fr(2,5), 1, Fr(2,5), -1)
    check("switch", None, 0, Fr(2,5), 1, Fr(2,5), -1)
    check("switch", None, 3, Fr(348,841), 1, Fr(2,7), 1)
