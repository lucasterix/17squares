"""a4-lemmas negative controls for chart B (FLOAT LP): removing the shelf row, strut S4 or strut S13
must make some first-order cone nonzero (min dL < 0 in the unit box)."""
import numpy as np
from scipy.optimize import linprog
import chartB as C
def min_dL(A):
    nv = A.shape[1]; iL = C.VARS.index(C.IL); cL = np.zeros(nv); cL[iL] = 1
    r = linprog(cL, A_ub=-A, b_ub=np.zeros(len(A)), bounds=[(-1, 1)]*nv, method='highs'); return r.fun
for lab, alphas, struts in [("full (shelf mid + S4 + S13)", [0.5], C.STRUTS),
                            ("no shelf", [], C.STRUTS),
                            ("no S4", [0.5], [C.STRUTS[1]]),
                            ("no S13", [0.5], [C.STRUTS[0]]),
                            ("no struts", [0.5], [])]:
    nraw, br = C.branches(alphas, struts)
    md = min(min_dL(A) for sel, A in br)
    mf = max(C.analyse(A, full=False)['maxflex'] for sel, A in br)
    print("%-30s distinct=%d  min dL(box)=%.6f  max flex=%.3e  -> %s" % (lab, len(br), md, mf, "ZERO CONES" if mf < 1e-9 and md > -1e-9 else "NONZERO CONE"))
