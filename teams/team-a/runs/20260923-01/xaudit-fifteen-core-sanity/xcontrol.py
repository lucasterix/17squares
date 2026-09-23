"""Engine controls for xsearch.py (floats, discovery only).
 (a) E1 (archive/legacy_workspace/candidate_data.json) WITHOUT the class constraint: from E1 scaled to 4.72
     (plus noise sigma), L-continuation must come back down to about U = 4.67553 (the engine can find sub-V packings).
 (b) P_h WITH the class constraint (square 16 = the diamond is free; 15 of the 16 axis squares constrained,
     one axis square free): continuation from P_h scaled to 4.80 must return to about 4 + 1/sqrt2.
Usage: /opt/homebrew/bin/python3 xcontrol.py
"""
import json, math, os, random
import xsearch as S

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
U = 4.67553009360455


def e1_X():
    d = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    X = []
    for q in d["squares"]:
        X += [float(q["x"]), float(q["y"]), math.atan2(float(q["sin"]), float(q["cos"]))]
    return X, float(d["L"])


def ph_X():
    h = 2 ** -0.5
    X = []
    for j in (0, 1):
        for i in range(4):
            X += [i + 0.5, j + 0.5, 0.0]
    for x in (0, 1 + h, 2 + h, 3 + h):
        for y in (2, 3 + h):
            X += [x + 0.5, y + 0.5, 0.0]
    X += [1 + h / 2, 3 + h / 2, math.pi / 4]
    # reorder: 15 constrained first, then one free axis square (index 15) and the diamond (16)
    return X, 4 + h


def scaled(X, f, rng, sig):
    Y = list(X)
    for k in range(17):
        Y[3 * k] = Y[3 * k] * f + rng.gauss(0, sig)
        Y[3 * k + 1] = Y[3 * k + 1] * f + rng.gauss(0, sig)
    return Y


if __name__ == "__main__":
    rng = random.Random(7)
    S.NC = 0
    X, LU = e1_X()
    X0 = list(X)
    E, _ = S.energy(X0, LU)
    print("E1 float energy at its own L: %.3e" % E)
    for sig in (0.0, 0.01, 0.03):
        Lb, _, _, _ = S.continuation(scaled(X0, 4.72 / LU, rng, sig), 4.72, Lmin=4.5)
        print("(a) E1 control sigma=%.2f: continuation end L = %s  (L - U = %s)" % (sig, Lb, None if Lb is None else "%.2e" % (Lb - U)))
    S.NC = 15
    X, Lh = ph_X()
    for sig in (0.0, 0.01, 0.03):
        Lb, _, _, Xb = S.continuation(scaled(X, 4.80 / Lh, rng, sig), 4.80, Lmin=4.5)
        print("(b) P_h class control sigma=%.2f: continuation end L = %s (L - (4+1/sqrt2) = %s)" % (sig, Lb, None if Lb is None else "%.2e" % (Lb - Lh)))
