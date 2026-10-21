"""xa_zone.py -- adversary's own exact check of Theorem ZC's hypotheses and of the certificate
coverage for RD-EMPTY (T = 8.28, W_T8.28, theta = 9005/10000) and RD-EXT (T = 9, W10_T9.0,
theta = 8895/10000), using ONLY the adversary's own branch-and-bound outputs (out/*.json).

Checks (exact rationals):
 (A) w(T) <= wU := xa_kernel.w_upper(T); lT := l_s(wU) = wU - s(wU^2-1) is a lower bound of l_s(w(t))
     for every t in [0,T] (l_s decreasing on [1, sqrt 2], w increasing on [0,45]);
     lT > 2h (Lemma Z hypothesis); sigma := s + h - lT; 2 sigma^2 < 1 (one centre per zone cell);
 (B) g(w) = w - s(w^2-1)/2 >= s at w = 1 and w = wU (g concave => on [1, wU]); also wU <= w* checked
     via g(wU) >= s and wU >= 1/s (the vertex of g is at 1/s, so g >= s on [1, wU] suffices);
 (C) own jobs: all PASS, same weight file sha256, same theta, tangent intervals consecutive from 0 to
     at least tan_upper(T) (itself >= tan T);
 (D) theta > 8/9.
Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 xa_zone.py   (after xa_bb.py xa_jobs.txt)
"""
import json, os, glob, hashlib
from fractions import Fraction as Fr
from xa_kernel import S, H, V, D, w_upper, tan_upper

HERE = os.path.dirname(os.path.abspath(__file__))

def check(T, prefix, wfile, theta_expected):
    T = Fr(T)
    wU = w_upper(T)
    lT = wU - S * (wU * wU - 1)
    sigma = S + H - lT
    A = (wU >= 1) and (lT > 2 * H) and (2 * sigma * sigma < 1)
    g = lambda w: w - S * (w * w - 1) / 2
    B = g(Fr(1)) >= S and g(wU) >= S
    jobs = []
    for fn in sorted(glob.glob(os.path.join(HERE, "out", prefix + "*.json"))):
        jobs.append(json.load(open(fn)))
    wsha = hashlib.sha256(open(os.path.join(HERE, wfile), "rb").read()).hexdigest()
    ivals = sorted((Fr(J["M1"]), Fr(J["M2"])) for J in jobs)
    C = (len(jobs) > 0 and all(J["status"] == "PASS" and J["weight_sha256"] == wsha and not J["fails"]
                               and J["worst_exact_ge_theta"] for J in jobs)
         and len(set(J["theta"] for J in jobs)) == 1 and Fr(jobs[0]["theta"]) == theta_expected
         and ivals[0][0] == 0 and all(ivals[i][1] == ivals[i + 1][0] for i in range(len(ivals) - 1))
         and ivals[-1][1] >= tan_upper(T))
    theta = Fr(jobs[0]["theta"])
    Dd = theta > Fr(8, 9)
    leaves = sum(J["leaves"] for J in jobs)
    worst = min(J["worst_exact_leaf_float"] for J in jobs)
    res = {"T_deg": str(T), "w_upper": float(wU), "l_lower": float(lT), "sigma_upper": float(sigma),
           "two_sigma_sq": float(2 * sigma * sigma), "g_at_wU": float(g(wU)),
           "zone_mod_s_within": [float(lT / 2 - H), float(S - lT / 2)],
           "tan_upper_T": str(tan_upper(T)), "jobs": len(jobs), "leaves": leaves,
           "worst_exact_leaf_float": worst, "theta": str(theta),
           "A_zone_constants": A, "B_walls": B, "C_certificates_cover": C, "D_theta_gt_8_9": Dd}
    ok = A and B and C and Dd
    print(f"T = {T} deg: wU = {float(wU):.12f}, l >= {float(lT):.9f} (> 2h = {float(2*H):.5f}), sigma <= {float(sigma):.9f}, "
          f"2 sigma^2 = {float(2*sigma*sigma):.6f}; g(wU) = {float(g(wU)):.9f} >= s")
    print(f"   own certificates: {len(jobs)} jobs, {leaves} exact leaves, worst leaf {worst:.9f} >= theta = {theta} "
          f"({float(theta):.6f} > 8/9); cover [0, tan_upper(T)]: {C};  A {A} B {B} D {Dd}")
    print(f"   => {'OWN REPLAY PASS' if ok else 'OWN REPLAY FAIL'}: no packing with L <= V has all unsigned tilts <= {T} deg")
    return ok, res

def wstar_check():
    """(W*) w* = (1+sqrt(1-s^2))/s < 11957/10000 and l_s(11957/10000) > 2h, hence l_s(w) > 2h for all
    w <= w* (l_s decreasing): the hypothesis of Lemma Z holds on the whole stated range w <= w*.
    g(w) - s = -(s/2)(w - w_-)(w - w*), so g(wq) < s with wq > 1/s > w_- means wq > w*."""
    wq = Fr(11957, 10000)
    g = wq - S * (wq * wq - 1) / 2
    l = wq - S * (wq * wq - 1)
    ok = (g < S) and (wq > 1 / S) and (l > 2 * H)
    print(f"(W*) g(1.1957) = {float(g):.6f} < s, so w* < 1.1957; l_s(1.1957) = {float(l):.6f} > 2h = {float(2*H):.6f}: {ok}")
    return ok

if __name__ == "__main__":
    okw = wstar_check()
    ok1, r1 = check("8.28", "A828_", "../rd-area/weights/W_T8.28.json", Fr(9005, 10000))
    ok2, r2 = check("9", "A9_", "../rd-area/weights/W10_T9.0.json", Fr(8895, 10000))
    json.dump({"wstar_check": okw, "RD_EMPTY_T8.28": r1, "RD_EXT_T9": r2, "all_ok": okw and ok1 and ok2},
              open(os.path.join(HERE, "xa_zone.json"), "w"), indent=1)
    print("XA_ZONE:", "ALL PASS" if (okw and ok1 and ok2) else "FAILURE")
