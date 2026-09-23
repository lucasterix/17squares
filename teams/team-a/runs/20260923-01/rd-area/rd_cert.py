"""rd_cert.py -- branch-and-bound certificate for lower bounds of the weighted band integral.

Statement certified for one line "a b theta" of a bins file and one weight file:
   for every unsigned tilt t in [a, b] degrees and every centre z in R^2,
        I_W(Q_t(z)) >= theta,
where Q_t(z) is the closed unit square of orientation t (either sign) centred at z and W is the
D4-symmetric s-periodic band weight of the weight file (RD_AREA.txt Lemma IR, Theorem WB).

Reduction (proved in RD_AREA.txt, Section 5.3): W is invariant under s-translations, under the
reflection y -> 2o - y (which maps orientation -t to +t) and under the 90-degree rotation about
(o,o).  Hence it suffices to treat orientation +t and centres in o + [0, s/2]^2.

Every leaf of the subdivision is a pair (tangent interval [m1,m2], centre box z0 + [-r,r]^2); it is
accepted only if the EXACT (Fraction) weighted integral of the eroded rectangle is >= theta.  Floats
only choose where to split.  A bin FAILS if a leaf below the size limits is not accepted.

Usage:  python3 rd_cert.py WEIGHT.json BINS.txt OUT.json [--pin xlo xhi] [--quiet]
With --pin the centre domain is x in [xlo, xhi] (absolute container coordinate), y in
[o - s/2, o + s/2] (one period), orientation +t (the reflection y -> 2o - y covers -t); this is the
pinned-chain variant (RD_AREA.txt Section 7).
"""
import sys, json, time, hashlib, math
from fractions import Fraction as Fr
from rd_kernel import (S, D, H, O, tan_lo, tan_hi, tilt_data, inner_lb, check_weight,
                       weight_from_orbits, to_float_weight, rect, weighted_integral)

def parse_fr(v):
    if isinstance(v, str):
        return Fr(v)
    return Fr(v)

def load_weight(fn):
    J = json.load(open(fn))
    m = J["m"]
    ov = {tuple(k): parse_fr(v) for k, v in zip(J["keys"], J["orbit_values"])}
    X = weight_from_orbits(m, ov)
    check_weight(X)
    return X, J

def flt_lb(z0, r, cf, snf, lamf, Xf):
    a = lamf / 2 - r * (cf + snf)
    if a <= 0:
        return 0.0
    return weighted_integral(rect((z0[0], z0[1]), cf, snf, a), Xf, float(S), float(D), float(H))

def certify_bin(X, Xf, a_deg, b_deg, theta, pin=None, n0=8, rmin=Fr(1, 10 ** 6), tmin=Fr(1, 10 ** 8),
                max_leaves=4 * 10 ** 6, exact_fn=None):
    """exact_fn(z0, r, c, sn, lam, X) -> exact lower bound; default rd_kernel.inner_lb (clipping).
    rd_second_kernel.py passes an independent chord-integration routine."""
    exact_fn = exact_fn or inner_lb
    m1 = tan_lo(a_deg); m2 = tan_hi(b_deg)
    thetaf = float(theta)
    cache = {}
    def tdata(i1, i2):
        key = (i1, i2)
        if key not in cache:
            c, sn, lam = tilt_data(i1, i2)
            cache[key] = (c, sn, lam, float(c), float(sn), float(lam))
        return cache[key]
    stack = []
    if pin is None:
        L = S / 2; r0 = L / (2 * n0)
        for i in range(n0):
            for j in range(n0):
                stack.append((m1, m2, (O + r0 * (2 * i + 1), O + r0 * (2 * j + 1)), r0))
    else:
        xlo, xhi = pin
        assert xhi > xlo
        rmax = S / (4 * n0)
        nx = max(1, math.ceil((xhi - xlo) / (2 * rmax)))
        r0 = (xhi - xlo) / (2 * nx)
        ny = math.ceil(S / (2 * r0))
        # squares of half-width r0: x-centres tile [xlo, xhi] exactly, y-centres cover one period
        for i in range(nx):
            cx = xlo + r0 * (2 * i + 1)
            for j in range(ny):
                stack.append((m1, m2, (cx, O - S / 2 + r0 * (2 * j + 1)), r0))
    leaves = 0; exact_calls = 0; worst = None; fails = []
    hsh = hashlib.sha256()
    while stack:
        i1, i2, z0, r = stack.pop()
        c, sn, lam, cf, snf, lamf = tdata(i1, i2)
        fl = flt_lb((float(z0[0]), float(z0[1])), float(r), cf, snf, lamf, Xf)
        ok = False
        if fl >= thetaf:
            exact_calls += 1
            ex = exact_fn(z0, r, c, sn, lam, X)
            if ex >= theta:
                ok = True
                leaves += 1
                hsh.update(f"{i1}|{i2}|{z0[0]}|{z0[1]}|{r};".encode())
                if worst is None or ex < worst:
                    worst = ex
        if ok:
            continue
        et = (1 - lamf) / 2
        eb = float(r) * (cf + snf)
        if et > eb and (i2 - i1) > tmin:
            mid = (i1 + i2) / 2
            stack.append((i1, mid, z0, r)); stack.append((mid, i2, z0, r))
        elif r > rmin:
            r2 = r / 2
            for dx in (-1, 1):
                for dy in (-1, 1):
                    stack.append((i1, i2, (z0[0] + dx * r2, z0[1] + dy * r2), r2))
        elif (i2 - i1) > tmin:
            mid = (i1 + i2) / 2
            stack.append((i1, mid, z0, r)); stack.append((mid, i2, z0, r))
        else:
            fails.append((str(i1), str(i2), str(z0[0]), str(z0[1]), str(r), fl))
            if len(fails) > 20:
                break
        if leaves + len(stack) > max_leaves:
            fails.append(("too many leaves",))
            break
    return {"a": str(a_deg), "b": str(b_deg), "theta": str(theta), "m1": str(m1), "m2": str(m2),
            "leaves": leaves, "exact_calls": exact_calls,
            "worst_exact_leaf": (str(worst) if worst is not None else None),
            "worst_exact_leaf_float": (float(worst) if worst is not None else None),
            "leaf_hash": hsh.hexdigest(),
            "status": "PASS" if not fails else "FAIL", "fails": fails[:5]}

def main():
    args = sys.argv[1:]
    quiet = "--quiet" in args
    args = [a for a in args if a != "--quiet"]
    pin = None
    if "--pin" in args:
        k = args.index("--pin")
        pin = (Fr(args[k + 1]), Fr(args[k + 2]))
        args = args[:k] + args[k + 3:]
    wfn, bfn, ofn = args[:3]
    X, J = load_weight(wfn)
    Xf = to_float_weight(X)
    bins = []
    for line in open(bfn):
        line = line.split("#")[0].strip()
        if not line:
            continue
        a, b, th = line.split()
        bins.append((Fr(a), Fr(b), Fr(th)))
    res = {"weight_file": wfn, "weight_sha256": hashlib.sha256(open(wfn, "rb").read()).hexdigest(),
           "bins_file": bfn, "bins_sha256": hashlib.sha256(open(bfn, "rb").read()).hexdigest(),
           "pin": ([str(pin[0]), str(pin[1])] if pin else None), "bins": []}
    allpass = True
    for (a, b, th) in bins:
        t0 = time.time()
        r = certify_bin(X, Xf, a, b, th, pin=pin)
        r["seconds"] = round(time.time() - t0, 1)
        res["bins"].append(r)
        allpass &= (r["status"] == "PASS")
        if not quiet:
            print(f"bin [{a},{b}] theta {th} ({float(th):.6f}): {r['status']} leaves {r['leaves']} "
                  f"exact {r['exact_calls']} worst {r['worst_exact_leaf_float']} {r['seconds']}s", flush=True)
    res["all_pass"] = allpass
    json.dump(res, open(ofn, "w"), indent=1)
    print("ALL PASS" if allpass else "SOME BIN FAILED")

if __name__ == "__main__":
    main()
