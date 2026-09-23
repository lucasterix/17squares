"""area_cert_w.py -- band-area budget with an edge-heavy product weight (family A-13, thirteen-core;
THIRTEEN.txt Theorem 3.6).

Weight: phi is s-periodic, supported in the bands J_per, symmetric inside each band, and equal
to PHI = (13/10, 2/5, 13/10) on the three equal thirds of every band (mean 1, so that the integral
of phi over any interval of length s is exactly h).  W(x, y) = phi(x) phi(y).
  * every core (open axis-parallel square of side s inside [0,V]^2) has integral of W exactly h^2;
  * the integral of W over [0,V]^2 is (4h)^2 = 16 h^2;
  * so, exactly as in Theorem 3.2, every packing at L <= V satisfies sum_i m_W(t_i) <= 16 h^2 and,
    in R-C, sum over the four T squares of m_W(t_i) <= 3 h^2, where
        m_W(t) = inf_c  integral of W over Q_t(c),  mu_W = m_W / h^2.
This script certifies mu_W >= TARGET = 7501/10000 on consecutive closed tilt intervals starting at
1/64 rad and ending at 11.18 degrees (plan fixed in plan(); the next interval [11.18, 11.20] was
tried and fails at this resolution, lower bound 0.75009), stopping at the first failure.  If all intervals up to b are
certified, then 4 * mu_W(t) > 3 for every t in (1/64 rad, b], so no R-C packing has t1 <= b.

Certification method: identical to area_cert.py (rational rotation, eps, rho >= eps sqrt2/2,
inner square with translation erosion, exact clipping, branch and bound on the half period
domain), with the band area replaced by the exact weighted area
    sum over cells and thirds (i, j) of PHI_i PHI_j |P_in n (third_i x third_j)|,
which is a lower bound for the weighted area of every square of the family because W >= 0.
Symmetries used: phi is symmetric inside each band, so x -> 2d + h - x preserves W (m_W depends
only on the unsigned tilt) and the point reflection through (d + h/2, d + h/2) preserves W.

Replay: /opt/homebrew/bin/python3 area_cert_w.py   -> last line AREA_CERT_W PASS
Writes area_cert_w.json.
"""
import json
import os
import sys
import time
from fractions import Fraction as F

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from k13 import S_CORE as S, D_GAP as d, H_BAND as h, PI_LO, PI_HI, rup, DELTA_RAD  # noqa: E402
from area_cert import clip_area, floor_div, inner_square, rational_rotation, SQ2_HALF_HI  # noqa: E402

PHI = (F(13, 10), F(2, 5), F(13, 10))
assert sum(PHI) == 3 and PHI[0] == PHI[2] and min(PHI) >= 0
THIRD = h / 3
H2 = h * h
TARGET = F(7501, 10000)


def weighted_area(P):
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    kx0 = floor_div(min(xs) - d, S) - 1
    kx1 = floor_div(max(xs) - d, S) + 1
    ky0 = floor_div(min(ys) - d, S) - 1
    ky1 = floor_div(max(ys) - d, S) + 1
    tot = F(0)
    for k in range(kx0, kx1 + 1):
        X0 = k * S + d
        if X0 + h <= min(xs) or X0 >= max(xs):
            continue
        for l in range(ky0, ky1 + 1):
            Y0 = l * S + d
            if Y0 + h <= min(ys) or Y0 >= max(ys):
                continue
            if clip_area(P, X0, X0 + h, Y0, Y0 + h) == 0:
                continue
            for i in range(3):
                for j in range(3):
                    a = clip_area(P, X0 + i * THIRD, X0 + (i + 1) * THIRD, Y0 + j * THIRD, Y0 + (j + 1) * THIRD)
                    if a:
                        tot += PHI[i] * PHI[j] * a
    return tot


def certify_interval_w(lo_deg, hi_deg, target_mu, n0=16, min_side_div=2048):
    A_rad = DELTA_RAD if lo_deg == 'delta' else F(lo_deg) * PI_LO / 180
    B_rad = F(hi_deg) * PI_HI / 180
    assert 0 <= A_rad < B_rad and 4 * B_rad < PI_LO
    tau, cr, sr, (tr_lo, tr_hi) = rational_rotation((A_rad + B_rad) / 2)
    eps = rup(max(B_rad - tr_lo, tr_hi - A_rad))
    rho = rup(eps * SQ2_HALF_HI)
    target = target_mu * H2
    wsum = cr + sr
    side0 = S / n0
    xs0 = d + h / 2
    stack = [(xs0 + side0 * i, side0 * j, side0) for i in range(n0 // 2) for j in range(n0)]
    min_side = S / min_side_div
    evals = 0
    t0 = time.time()
    while stack:
        x, y, side = stack.pop()
        eta = side / 2
        c0 = (x + eta, y + eta)
        r = F(1, 2) - rho - eta * wsum
        lb = weighted_area(inner_square(c0, r, cr, sr)) if r > 0 else F(0)
        evals += 1
        if lb >= target:
            continue
        if side / 2 < min_side:
            return {"ok": False, "lo": str(lo_deg), "hi": str(hi_deg), "evals": evals,
                    "failed_box": [str(x), str(y), str(side)], "failed_lb_mu": float(lb / H2)}
        half = side / 2
        stack.extend([(x, y, half), (x + half, y, half), (x, y + half, half), (x + half, y + half, half)])
    return {"ok": True, "lo": str(lo_deg), "hi": str(hi_deg), "tau": str(tau), "eps": str(eps),
            "rho": str(rho), "evals": evals, "seconds": round(time.time() - t0, 1)}


def plan():
    p = [("delta", "1")]
    x = F(1)
    while x < F("5.2"):
        p.append((str(x), str(x + F(1, 5))))
        x += F(1, 5)
    while x < F(10):
        p.append((str(x), str(x + F(1, 10))))
        x += F(1, 10)
    while x < F(11):
        p.append((str(x), str(x + F(1, 20))))
        x += F(1, 20)
    while x < F("11.18"):
        p.append((str(x), str(x + F(1, 50))))
        x += F(1, 50)
    return p


def main():
    res = []
    reached = None
    for lo, hi in plan():
        fine = 4096 if F(hi) > 11 else 2048
        r = certify_interval_w(lo if lo == "delta" else F(lo), F(hi), TARGET, min_side_div=fine)
        r.pop("seconds", None)             # keep the output deterministic
        res.append(r)
        print(lo, hi, r["ok"], r.get("evals"), r.get("failed_lb_mu", ""), flush=True)
        if not r["ok"]:
            break
        reached = hi
        json.dump({"PHI": [str(v) for v in PHI], "target": str(TARGET), "results": res},
                  open(os.path.join(here, "area_cert_w_partial.json"), "w"), indent=0)
    out = {"PHI": [str(v) for v in PHI], "target": str(TARGET), "results": res,
           "certified_up_to_deg": reached,
           "conclusion": "every t in (1/64 rad, %s deg] has mu_W(t) >= 7501/10000, so 4 mu_W > 3: "
                         "no R-C packing has t1 <= %s deg" % (reached, reached)}
    json.dump(out, open(os.path.join(here, "area_cert_w.json"), "w"), indent=0)
    print("certified up to", reached)
    assert all(r["ok"] for r in res) and reached == plan()[-1][1], "plan not fully certified"
    print("AREA_CERT_W PASS")


if __name__ == "__main__":
    main()
