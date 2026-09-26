"""p2-s12b-types: FLOAT exploration of SLOT stages 3-5 at rho (a4b pipeline, float formulas of check_exact stage 5).
Input: data/explore_K_r<rho>_L<lev>.npy (kept cells of a float stage 1).  Capacity of the 4-region is ASSUMED here
(it is treated separately).  Optional arc consistency (a4b search_slot logic).  Nothing here is a certificate.
Usage: explore_s5.py rho lev [arc 0/1]"""
import sys, time
import numpy as np
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/inputs")
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/code")
from e1arb import SQ, fl
import combin2 as combin
from combin2 import S, TH0

rho = float(sys.argv[1]); lev = int(sys.argv[2]); ARC = int(sys.argv[3]) if len(sys.argv) > 3 else 0
t00 = time.time()
K = np.load("/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/data/explore_K_r%g_L%d.npy" % (rho, lev))
K4, KP = combin.split_regions(K)
occ = combin.grid_cover(KP)
okc, comps, info = combin.clusters(occ)
print("clusters", okc, info, flush=True)
cand = {"2": combin.candidates(KP, occ, comps[0]), "9": combin.candidates(KP, occ, comps[1]),
        "13": combin.candidates(KP, occ, comps[2]), "4": K4}
RES = {"2": (512, 512), "13": (512, 512), "4": (512, 512), "9": (1024, 1024)}
BINS = {s: combin.to_bins(cand[s], *RES[s]) for s in cand}
print("bins:", {s: len(b) for s, b in BINS.items()}, "(%.1fs)" % (time.time() - t00), flush=True)
E = {i: (fl(SQ[i]["x"]), fl(SQ[i]["y"]), fl(SQ[i]["th"])) for i in range(17)}
TB = E[0][2]
S2 = np.sqrt(2.0)


def fbox(IB):
    B = IB.astype(np.float64) / S
    return ((B[:, 0] + B[:, 1]) / 2, (B[:, 1] - B[:, 0]) / 2, (B[:, 2] + B[:, 3]) / 2, (B[:, 3] - B[:, 2]) / 2,
            (B[:, 4] + B[:, 5]) / 2, (B[:, 5] - B[:, 4]) / 2)


if ARC:
    import fslot
    fslot.BINS = BINS; fslot.RES = RES
    chain = [("4", "13"), ("13", "4"), ("13", "9"), ("9", "13"), ("9", "2"), ("2", "9")]
    for it in range(1, 9):
        ch = False
        for a, b in chain:
            removed, wa, wl, wk = fslot.step(a, b)
            if removed.any():
                ch = True
                BINS[a] = BINS[a][~removed]
            print(" arc it %d %s<-%s removed %d wit %d sizes %s (%.1fs)" % (it, a, b, removed.sum(), len(wa), {s: len(v) for s, v in BINS.items()}, time.time() - t00), flush=True)
        if not ch:
            break
    np.savez_compressed("../data/explore_bins_r%g_L%d.npz" % (rho, lev), **{"b" + s: BINS[s] for s in BINS})


def line_G_ub(owner, m, Q, i):
    xc, hx, yc, hy, tc, ht = Q
    xC, yC, thC = E[i]
    rx = hx + rho; ry = hy + rho
    dx = xc - xC; dy = yc - yC
    Dn = np.sqrt((np.abs(dx) + rx) ** 2 + (np.abs(dy) + ry) ** 2)
    ph = tc - thC
    wl = (np.abs(np.cos(ph)) + np.abs(np.sin(ph))) / 2 - S2 / 2 * (ht + rho)
    if owner == "C":
        ang = thC + m * np.pi / 2 + 0 * tc
        nx, ny = np.cos(ang), np.sin(ang)
        lin = nx * dx + ny * dy + np.abs(nx) * rx + np.abs(ny) * ry + rho * Dn
    else:
        ang = tc + m * np.pi / 2
        nx, ny = np.cos(ang), np.sin(ang)
        lin = -(nx * dx + ny * dy) + np.abs(nx) * rx + np.abs(ny) * ry + ht * Dn
    return lin - 0.5 - wl, ang


TIGHT = {("2", 6): [("Q", np.pi / 2), ("C", -np.pi / 2)], ("13", 3): [("C", TB - np.pi / 2), ("Q", TB + np.pi / 2)],
         ("13", 12): [("Q", TB - np.pi / 2)], ("4", 8): [("C", TB - np.pi / 2), ("Q", TB + np.pi / 2)],
         ("4", 16): [("Q", TB - np.pi / 2)]}


def angd(a, b):
    d = np.mod(a - b, 2 * np.pi)
    return np.minimum(d, 2 * np.pi - d)


for (s, i), tight in TIGHT.items():
    Q = fbox(combin.bin_boxes(BINS[s], 0, *RES[s]))
    bad = np.zeros(len(Q[0]), bool); worst = -9
    for owner in ("C", "Q"):
        for m in range(4):
            G, ang = line_G_ub(owner, m, Q, i)
            des = np.zeros(len(G), bool)
            for (o, a) in tight:
                if o == owner:
                    des |= angd(ang, a) < np.pi / 4
            nd = ~des
            bad |= nd & (G >= 0)
            if nd.any():
                worst = max(worst, G[nd].max())
    print("SATvalid %s-%d: bins %d undecided %d worst G_ub %.4f" % (s, i, len(bad), bad.sum(), worst), flush=True)
for s, H, Kk in (("4", 8, 16), ("13", 3, 12)):
    Q = fbox(combin.bin_boxes(BINS[s], 0, *RES[s]))
    xc, hx, yc, hy, tc, ht = Q
    xK, yK, tK = E[Kk]; cK, sK = np.cos(tK), np.sin(tK)
    P = (xK + (-cK - sK) / 2, yK + (-sK + cK) / 2)
    rP = rho * (1 + S2 / 2)
    k = np.round((TB - tc) / (np.pi / 2))
    thS = tc + k * np.pi / 2
    phiub = np.abs(thS - E[H][2]) + ht + rho
    dx = P[0] - xc; dy = P[1] - yc; rx = hx + rP; ry = hy + rP
    Dn = np.sqrt((np.abs(dx) + rx) ** 2 + (np.abs(dy) + ry) ** 2)
    uc, us = np.cos(thS), np.sin(thS)
    bc = uc * dx + us * dy; eb = np.abs(uc) * rx + np.abs(us) * ry + ht * Dn
    mu = 0.5 - (np.abs(bc) + eb)
    slack = mu - np.tan(phiub / 2)
    j = np.argmin(slack)
    print("STRUT-A %s: bins %d failing %d min slack %.4f at bin centre (%.4f,%.4f,%.2fdeg) phi_ub %.2fdeg |beta|ub %.4f" % (
        s, len(slack), (slack < 0).sum(), slack.min(), xc[j], yc[j], np.degrees(tc[j]), np.degrees(phiub[j]), np.abs(bc[j]) + eb[j]), flush=True)
Q = fbox(combin.bin_boxes(BINS["2"], 0, *RES["2"]))
xc, hx, yc, hy, tc, ht = Q
xm_lo = 0.5 - rho - np.sin(rho) / 2; xm_hi = 0.5 + rho + np.sin(rho) / 2
tm = np.maximum(np.abs(tc - ht), np.abs(tc + ht))
half = (np.cos(tm) - np.sin(tm)) / 2
dev = np.maximum(xm_hi - (xc - hx), (xc + hx) - xm_lo)
mg = half - dev
print("SHELF: bins %d failing %d min margin %.4f ; x2 range [%.4f,%.4f] |th2|max %.2fdeg" % (len(mg), (mg < 0).sum(), mg.min(), (xc - hx).min(), (xc + hx).max(), np.degrees(tm.max())), flush=True)
for s in ("2", "9", "13", "4"):
    Bx = combin.bin_boxes(BINS[s], 0, *RES[s]) / S
    print(s, len(Bx), "x [%.4f,%.4f] y [%.4f,%.4f] th [%.2f,%.2f] deg" % (Bx[:, 0].min(), Bx[:, 1].max(), Bx[:, 2].min(), Bx[:, 3].max(),
          np.degrees(Bx[:, 4].min()), np.degrees(Bx[:, 5].max())))
print("done %.1fs" % (time.time() - t00))
