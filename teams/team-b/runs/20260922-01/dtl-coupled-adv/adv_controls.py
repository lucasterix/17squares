"""Negative controls, sampling cross-check and tilt comparison for adv_check.py.

Discovery/sanity only except the tilt bound (exact rational bound, see below).
python adv_controls.py
"""
import json, random, math
from fractions import Fraction as F
import adv_check as A

W1 = "../dtl-coupled/witness_E1class_L465.json"
W2 = "../dtl-coupled/witness_E1class_anchored.json"
E1 = "../../../../../archive/legacy_workspace/candidate_data.json"


def interior_chord(P, n, t):
    lo, hi = A.support(P, n)
    if not (lo < t < hi):
        return F(0)
    a, b = A.closed_chord(P, n, t)
    return b - a


def sample_R2(L, sq, trials=4000, seed=1):
    B, SQ, OCT = A.geometry(L, sq)
    rnd = random.Random(seed)
    worst = None
    for _ in range(trials):
        n = rnd.choice(A.NORMALS)
        lo, hi = A.support(B, n)
        # random rational line offsets, plus exact breakpoints sometimes
        if rnd.random() < 0.3:
            P = rnd.choice(SQ)
            V = rnd.choice(P)
            t = V[0] * n[0] + V[1] * n[1]
        else:
            t = lo + (hi - lo) * F(rnd.randrange(10**6), 10**6)
        g = sum(interior_chord(P, n, t) for P in SQ) - interior_chord(B, n, t)
        worst = g if worst is None or g > worst else worst
    return worst


def main():
    for w in (W1, W2):
        L, sq = A.load(w)
        print(w, "sampled max(sum chi - S) =", float(sample_R2(L, sq)))
    # negative controls: perturbations must be rejected
    L, sq = A.load(W1)
    B, SQ, OCT = A.geometry(L, sq)
    # (a) shrink container by 1/1000 -> R1 fails
    ok1, _ = A.check_R1(L - F(1, 1000), SQ)
    print("control (a) L-1/1000 containment rejected:", not ok1)
    # (b) move tilted square 0 by 1/100 toward square 8 -> R3 should fail
    v = list(sq)
    x, y, c, s = v[0]
    x8, y8 = v[8][0], v[8][1]
    v[0] = (x + (x8 - x) / 20, y + (y8 - y) / 20, c, s)
    B2, SQ2, OCT2 = A.geometry(L, v)
    ok3, bad = A.check_R3(OCT2)
    print("control (b) square 0 pushed toward 8: R3 rejected:", not ok3, bad[:2])
    # (c) replace axis square 1 by a copy of axis square 10 shifted to overlap row -> R2 fails
    v = list(sq)
    v[1] = (v[10][0] - F(1, 2), v[10][1], F(1), F(0))
    B3, SQ3, OCT3 = A.geometry(L, v)
    ok2, w2, wh = A.check_R2(L, B3, SQ3)
    print("control (c) duplicated row square: R2 rejected:", not ok2, float(w2))
    # E1 at U (60-digit decimals; float-level consistency only)
    E = json.load(open(E1))
    LE = F(E["L"])
    sqE = [(F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])) for q in E["squares"]]
    BE, SQE, OCTE = A.geometry(LE, sqE)
    okE, wE, _ = A.check_R2(LE, BE, SQE)
    ok3E, badE = A.check_R3(OCTE)
    maxbad = max((float(b[2]) for b in badE), default=0.0)
    print("E1 (decimal data) R2 max violation:", float(wE), " R3 max octagon overlap area:", maxbad)
    # tilt comparison, exact rational bound on |sin(theta_W - theta_E1)|
    Lw, sqw = A.load(W1)
    worst = F(0)
    for i, (qw, qe) in enumerate(zip(sqw, E["squares"])):
        cw, sw = qw[2], qw[3]
        ce, se = F(qe["cos"]), F(qe["sin"])
        sin_d = sw * ce - cw * se   # sin(theta_w - theta_e) up to O(1e-59) data error
        cos_d = cw * ce + sw * se
        assert cos_d > F(99, 100)
        worst = max(worst, abs(sin_d))
    # |d| <= |sin d| / (1 - d^2/6) and |d| < 0.15 when cos d > 0.99
    bound_rad = (worst + F(1, 10**55)) / (1 - F(15, 100) ** 2 / 6)
    deg_bound = bound_rad * 180 / F(314159, 100000)  # pi > 3.14159
    print("max |theta_W - theta_E1| over the 17 indices < %.6f deg (rational bound)" % float(deg_bound), deg_bound < F(2, 100))
    for i in (0, 7):
        qe = E["squares"][i]
        print(" index", i, "E1 theta(deg) ~", float(qe["theta"]) * 180 / math.pi,
              " witness theta(deg) ~", math.degrees(math.atan2(float(sqw[i][3]), float(sqw[i][2]))))


if __name__ == "__main__":
    main()
