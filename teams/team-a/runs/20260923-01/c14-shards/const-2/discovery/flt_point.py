"""DISCOVERY ONLY (floats inside the simplex): LP-relaxation status of R14^X14 at
point tilts, for a structure si, regions and signs.  Not evidence.
Usage: python3 flt_point.py si 'regions-json' 'signs-json' m1,m2[,m3] [coupled]"""
import json, os, sys, time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import c14x_tile as TT

def status(si, regions, signs, ms, coupled=False, nodes=20000, zdepth=0):
    TT.COUPLED = coupled
    st = TT.load_structures()[si]
    return TT.solve_box(st, [tuple(r) for r in regions], [(F(m), F(m), signs[i]) for i, m in enumerate(ms)],
                        nodes, zdepth, stop_at_feasible=True)[0]

if __name__ == "__main__":
    si = int(sys.argv[1]); regs = json.loads(sys.argv[2]); sg = json.loads(sys.argv[3])
    ms = [F(x) for x in sys.argv[4].split(",")]
    t0 = time.time()
    print(status(si, regs, sg, ms, len(sys.argv) > 5), round(time.time() - t0, 1), "s")
