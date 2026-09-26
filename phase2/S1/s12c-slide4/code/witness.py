"""p2-s12c-slide4: EXACT witnesses (arb) showing that the neighbour-removed versions of the lemmas are FALSE, i.e. the
removed neighbour is genuinely needed (negative controls of the task).

W1 (stage SA without square 2 / R2): square 9 at centre (1.47, 0.5005), axis-parallel; square 13 at its E1 pose moved by
  -0.04 u_B (u13 = -0.1440 < -7/50); core squares 3, 12, 6 moved inside their 3/100-boxes (3 by (-1,1)/1000, 12 by
  (2,0)/1000, 6 by (0,1)/1000), 8 at E1.  Checked: 13 disjoint from 3, 12, 8; 9 disjoint from 13, 6, 12, 3; 9 above the
  floor; poses of 9 and 13 inside Y0 resp. a final bin of 13; u13 < -7/50.  So Lemma A fails without square 2.
  Also: every SA leaf containing this configuration has code 33 (the R2 test), and the configuration violates R2.
W3 (informational; stage SA without the floor): 9 = [1,2]x[-1/20,19/20] (misses R2, 6, 12, 3), 13 moved by -0.05 u_B
  (u13 = -0.154); NOT a witness for the reduced lemma because y9 = 0.45 is outside Y0 (bins of 9).
W2 (stage SB without square 13): square 4 at its E1 pose moved by -0.09 u_B (u4 = -0.17 < -4/25); core squares 8 by
  (-1,1)/1000, 16 by (1,-1)/1000, others at E1.  Checked: 4 disjoint from 8, 16, 5, 0, 3; pose in a final bin of 4.
  So Lemma B fails without square 13; every SB leaf containing the 4-pose has a code that involves 13.
All disjointness certificates: some support-form separation value G > 0 certified in arb (256 bits), exact rational
shifts, E1 in K evaluated by arb.  Exit 0 iff everything is as stated."""
import sys, os, json
import numpy as np
from flint import arb, fmpq
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import check1 as C1

UNIT = 1 << 20
Z0 = (arb(0), arb(0), arb(0))


def pose_shift(i, dx, dy, s_u=None):
    x, y, th, c, s = C1.E1[i]
    X = x + arb(dx); Y = y + arb(dy)
    if s_u is not None:
        X += arb(s_u) * C1.UBx; Y += arb(s_u) * C1.UBy
    return C1.pose(X, Y, th)


def disjoint(A, B):
    """certified: some line of A or B separates (G > 0) at exact poses."""
    for (O, Q) in ((A, B), (B, A)):
        for m in range(4):
            if bool(C1.G_up(O, Z0, Q, Z0, m) > 0):
                return True
    return False


def overlap_(A, B):
    return C1.overlap(A, Z0, B, Z0)


def main():
    res = {}
    F = fmpq
    # ---------------- W1
    p13 = pose_shift(13, 0, 0, F(-4, 100))
    p9 = C1.pose(arb(F(147, 100)), arb(F(5005, 10000)), arb(0))
    c3 = pose_shift(3, F(-1, 1000), F(1, 1000)); c12 = pose_shift(12, F(2, 1000), 0); c6 = pose_shift(6, 0, F(1, 1000))
    c8 = pose_shift(8, 0, 0)
    w1 = {}
    w1["13|3"] = disjoint(p13, c3); w1["13|12"] = disjoint(p13, c12); w1["13|8"] = disjoint(p13, c8)
    w1["9|13"] = disjoint(p9, p13); w1["9|6"] = disjoint(p9, c6); w1["9|12"] = disjoint(p9, c12); w1["9|3"] = disjoint(p9, c3)
    w1["9 floor"] = bool(p9[1] - arb(1) / 2 > 0)
    u13 = C1.UBx * (p13[0] - C1.E1[3][0]) + C1.UBy * (p13[1] - C1.E1[3][1])
    w1["u13 < -7/50"] = bool(u13 < arb(F(-14, 100))); w1["u13"] = float(u13.mid())
    # R2 test is violated by 9 (so the configuration is excluded only by square 2):
    ch = C1.Checker("SA_d03_c14")
    r = arb(F(1, 2 * UNIT))
    w1["9 meets R2 (certified overlap)"] = ch.r2_overlap(p9, (r, r, r))
    # membership: 13 in a final bin, 9 in Y0
    b13 = (int(float((p13[0] * 128).mid()) // 1), int(float((p13[1] * 128).mid()) // 1), int(float(((p13[2] - C1.HP + 1) * 128).mid()) // 1))
    w1["13 bin (theta rep = thB - pi/2)"] = list(b13); w1["13 in bins"] = tuple(b13) in ch.binset13
    X9 = [int(float((p9[0] * UNIT).mid())), int(float((p9[1] * UNIT).mid()))]
    w1["9 in Y0"] = ch.Y9[0] <= X9[0] <= ch.Y9[1] and ch.Y9[2] <= X9[1] <= ch.Y9[3]
    res["W1"] = w1
    # leaves of SA containing (p13, p9)
    z = np.load(os.path.join(HERE, "..", "cert", "SA_d03_c14.npz"))
    L, Cc = z["leaves"], z["codes"]
    P13 = np.array([float((p13[0] * UNIT).mid()), float((p13[1] * UNIT).mid()), float(((p13[2] - C1.HP) * UNIT).mid())])
    P9 = np.array([X9[0], X9[1], 0.0])
    m = np.ones(len(L), bool)
    for d in range(3):
        m &= (L[:, 1 + 2 * d] <= P13[d]) & (P13[d] <= L[:, 2 + 2 * d]) & (L[:, 7 + 2 * d] <= P9[d]) & (P9[d] <= L[:, 8 + 2 * d])
    w1["SA leaf codes at W1"] = sorted(set(int(c) for c in Cc[m]))
    # ---------------- W2
    p4 = pose_shift(4, 0, 0, F(-9, 100))
    c8b = pose_shift(8, F(-1, 1000), F(1, 1000)); c16 = pose_shift(16, F(1, 1000), F(-1, 1000))
    w2 = {}
    w2["4|8"] = disjoint(p4, c8b); w2["4|16"] = disjoint(p4, c16)
    for i in (5, 0, 3):
        w2["4|%d" % i] = disjoint(p4, pose_shift(i, 0, 0))
    u4 = C1.UBx * (p4[0] - C1.E1[8][0]) + C1.UBy * (p4[1] - C1.E1[8][1])
    w2["u4 < -4/25"] = bool(u4 < arb(F(-16, 100))); w2["u4"] = float(u4.mid())
    chB = C1.Checker("SB_d03_u16_c14_w")
    b4 = (int(float((p4[0] * 128).mid()) // 1), int(float((p4[1] * 128).mid()) // 1), int(float(((p4[2] - C1.HP + 1) * 128).mid()) // 1))
    w2["4 bin"] = list(b4)
    w2["4 in bins"] = tuple(b4) in set(map(tuple, chB.bins["4"].tolist()))
    z = np.load(os.path.join(HERE, "..", "cert", "SB_d03_u16_c14_w.npz"))
    L, Cc = z["leaves"], z["codes"]
    P4 = np.array([float((p4[0] * UNIT).mid()), float((p4[1] * UNIT).mid()), float(((p4[2] - C1.HP) * UNIT).mid())])
    m = np.ones(len(L), bool)
    for d in range(3):
        m &= (L[:, 1 + 2 * d] <= P4[d]) & (P4[d] <= L[:, 2 + 2 * d])
    cs = sorted(set(int(c) for c in Cc[m]))
    w2["SB leaf codes over the 4-pose (all 13-poses)"] = cs
    w2["all codes involve 13"] = all(c in (20, 21, 22, 30, 31, 40) for c in cs) and len(cs) > 0
    res["W2"] = w2
    # ---------------- W3 (stage SA without the floor): 9 = [1,2] x [-1/20, 19/20], 13 moved by -0.05 u_B
    p13c = pose_shift(13, 0, 0, F(-5, 100))
    p9c = C1.pose(arb(F(3, 2)), arb(F(45, 100)), arb(0))
    w3 = {}
    w3["13|3"] = disjoint(p13c, c3); w3["13|12"] = disjoint(p13c, c12); w3["13|8"] = disjoint(p13c, c8)
    w3["9|13"] = disjoint(p9c, p13c); w3["9|6"] = disjoint(p9c, pose_shift(6, 0, 0)); w3["9|12"] = disjoint(p9c, c12)
    w3["9|3"] = disjoint(p9c, c3)
    w3["9 misses R2 (left edge >= 499/500)"] = bool(p9c[0] - arb(1) / 2 >= arb(F(499, 500)))
    w3["9 below floor"] = bool(p9c[1] - arb(1) / 2 < 0)
    u13c = C1.UBx * (p13c[0] - C1.E1[3][0]) + C1.UBy * (p13c[1] - C1.E1[3][1])
    w3["u13 < -7/50"] = bool(u13c < arb(F(-14, 100))); w3["u13"] = float(u13c.mid())
    b13c = (int(float((p13c[0] * 128).mid()) // 1), int(float((p13c[1] * 128).mid()) // 1), int(float(((p13c[2] - C1.HP + 1) * 128).mid()) // 1))
    w3["13 in bins"] = tuple(b13c) in ch.binset13
    X9c = [int(float((p9c[0] * UNIT).mid())), int(float((p9c[1] * UNIT).mid()))]
    w3["9 in Y0"] = ch.Y9[0] <= X9c[0] <= ch.Y9[1] and ch.Y9[2] <= X9c[1] <= ch.Y9[3]
    res["W3"] = w3
    w3["note"] = "informational only: y9 = 0.45 < 1/2 lies outside Y0 (the bins of 9 already encode the floor for this pose)"
    ok = (all(w1[k] for k in ("13|3", "13|12", "13|8", "9|13", "9|6", "9|12", "9|3", "9 floor", "u13 < -7/50",
                              "9 meets R2 (certified overlap)", "13 in bins", "9 in Y0"))
          and w1["SA leaf codes at W1"] == [33]
          and all(w2[k] for k in ("4|8", "4|16", "4|5", "4|0", "4|3", "u4 < -4/25", "4 in bins", "all codes involve 13")))
    res["exit"] = 0 if ok else 1
    print(json.dumps(res))
    json.dump(res, open(os.path.join(HERE, "..", "logs", "witness.json"), "w"), indent=1)
    sys.exit(res["exit"])


if __name__ == "__main__":
    main()
