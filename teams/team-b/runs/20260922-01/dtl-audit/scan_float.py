"""FLOAT DISCOVERY ONLY -- nothing printed here is a certificate.

Independent re-implementation (dtl-audit) of the DTL count
    N(L; phi, h, rho, c0) = sum_k floor( S(c0 + k rho) / h )
and of the tilt-set admissibility test, used to locate parameters that are then
checked exactly in cert_dtl_audit.py.  Angles are SIGNED, in degrees, mod 90.

Usage:  python -B scan_float.py univ|e1|samesign|common|diag
"""
import math, sys

L_V = 11689 / 2500
DEG = math.pi / 180


def fold(t):
    t = t % 90.0
    return min(t, 90.0 - t)


def profile(L, beta):
    """(E, Smax, inv_sc) for the container [0,L]^2 seen along lines with folded angle beta."""
    if beta < 1e-13:
        return (L, L, None)
    b = beta * DEG
    return (L * (math.cos(b) + math.sin(b)), L / math.cos(b), 1.0 / (math.sin(b) * math.cos(b)))


def S_at(pr, t):
    E, Sm, isc = pr
    if t <= 0.0 or t >= E:
        return 0.0
    if isc is None:
        return Sm
    return min(t * isc, Sm, (E - t) * isc)


def N_at(pr, h, rho, c0):
    E = pr[0]
    k0 = math.ceil((0.0 - c0) / rho) - 1
    tot = 0
    k = k0
    while c0 + k * rho < E + rho:
        tot += math.floor(S_at(pr, c0 + k * rho) / h + 1e-12)
        k += 1
    return tot


def min_over_c0(L, beta, h, rho):
    """min_{c0} N; N is piecewise constant in c0 with breakpoints at
    thresholds S = m h and at t in {0, E}; evaluate midpoints (float)."""
    pr = profile(L, beta)
    E, Sm, isc = pr
    pts = [0.0, E]
    m = 1
    while m * h <= Sm + 1e-12:
        if isc is not None:
            pts += [m * h / isc, E - m * h / isc]
        m += 1
    bps = sorted({(p % rho) for p in pts} | {0.0, rho})
    best = 10 ** 9
    for a, b in zip(bps, bps[1:]):
        if b - a > 1e-12:
            best = min(best, N_at(pr, h, rho, 0.5 * (a + b)))
    return best


def lam(a_deg, h):
    a = a_deg * DEG
    return math.cos(a) + math.sin(a) - h * math.sin(2 * a)


def adm(tilts, phi, h):
    """largest admissible spacing bound min_i lambda_i(h), or None if h > min M."""
    al = [fold(t - phi) for t in tilts]
    if h > min(1.0 / math.cos(a * DEG) for a in al) + 1e-15:
        return None
    return min(lam(a, h) for a in al)


def phi_threshold(beta, h, rho, lo=2.0, hi=6.0, it=40):
    if min_over_c0(lo, beta, h, rho) > 16:
        return 0.0
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        if min_over_c0(mid, beta, h, rho) <= 16:
            lo = mid
        else:
            hi = mid
    return lo


def scan_set(tilts, phis, hs, fracs=(1 - 1e-9, 0.99, 0.97, 0.94, 0.9, 0.85, 0.8, 0.7)):
    best = (0.0, None)
    for phi in phis:
        beta = fold(phi)
        for h in hs:
            r = adm(tilts, phi, h)
            if r is None or r <= 0:
                continue
            for f in fracs:
                th = phi_threshold(beta, h, f * r)
                if th > best[0]:
                    best = (th, (phi, h, f * r))
    return best


def univ():
    # universally admissible: h <= 1, rho < min(1, sqrt2 - h)
    best = (0.0, None)
    for ib in range(0, 46):
        beta = float(ib)
        for ih in range(1, 101):
            h = ih / 100
            r = min(1.0, math.sqrt(2) - h)
            for f in (1 - 1e-9, 0.97, 0.9, 0.8):
                th = phi_threshold(beta, h, f * r)
                if th > best[0]:
                    best = (th, (beta, h, f * r))
    print("UNIV best threshold (float):", best)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "univ"
    hs = [0.30 + 0.01 * i for i in range(0, 112)]
    if mode == "univ":
        univ()
    elif mode == "e1":
        # E1 signed angles mod 90 (float): 0 x10, 36.6238 x1, 50.1950 x6
        T = [0.0, 36.623786, 50.195041]
        print("E1 signed:", scan_set(T, [0.25 * i for i in range(360)], hs))
    elif mode == "samesign":
        T = [0.0, 36.62, 39.80]
        print("draft same-sign T:", scan_set(T, [0.25 * i for i in range(360)], hs))
    elif mode == "common":
        for b in [0, 2, 5, 7.45, 10, 12, 15, 18, 20, 21, 22, 25, 30, 35, 40, 43, 45]:
            T = [float(b)]
            print("common tilt", b, scan_set(T, [0.5 * i for i in range(180)], hs))
    elif mode == "diag":
        pr = profile(L_V, 45.0)
        best = 10 ** 9
        for i in range(1, 20001):
            rho = i / 20000
            if rho >= 1.0:
                break
            v = min_over_c0(L_V, 45.0, 1.0, rho)
            if v < best:
                best = v
                print("diag aligned h=1: rho", rho, "min N", v)
        print("diag aligned best", best)
