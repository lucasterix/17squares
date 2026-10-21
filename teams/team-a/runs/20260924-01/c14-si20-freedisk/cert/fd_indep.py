"""fd_indep.py -- INDEPENDENT re-derivation of every row used in the certificates (second implementation, written
separately from fd_core's option constructors).  For every Farkas leaf and every dead-option leaf of the given
certificate files, each row is re-derived from its NAME and the job header by the formulas of PROOF.md (lemmas
CL, SAT, ROT, chains) and compared exactly with fd_core.realise.  Imports from fd_core only: the constants, the
W+ box routine, the Tilt enclosures (w_lo, f_lo, W), phi_rel_low and the rational sector tables.
Prints 'FD INDEP PASS' if all rows agree."""
import json, sys, os, gzip, re
from fractions import Fraction as F

if not __debug__:
    raise SystemExit("refusing to run with python -O")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fd_core as C

H = F(1, 2)


def ucirc(t):
    t = F(t)
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def frame_A():
    return (F(1), F(0), F(1, 64), 1 - F(1, 8192))


def frame_T(m0, m1, sg):
    m0, m1 = F(m0), F(m1); mc = (m0 + m1) / 2
    def cs(m):
        return ((1 - m * m) / (1 + m * m), 2 * m / (1 + m * m))
    (c0, a0), (c1, a1), (cc, ac) = cs(m0), cs(m1), cs(mc)
    smax = max(a1 * cc - c1 * ac, ac * c0 - cc * a0)
    cmin = min(c1 * cc + a1 * ac, cc * c0 + ac * a0)
    return (cc, sg * ac, smax, cmin)


def realise_indep(n0, fr, c0, Q, Cc, box):
    """(R_theta n0).(Q - Cc) >= c0 -> exact row on the box (Lemma ROT), independent code path."""
    cc, sc, smax, cmin = fr
    n1 = (cc * n0[0] - sc * n0[1], sc * n0[0] + cc * n0[1])
    n1p = (-n1[1], n1[0])

    def affine(n):
        coef = {}; k = F(0)
        for comp in (0, 1):
            if isinstance(Q[comp], str):
                coef[Q[comp]] = coef.get(Q[comp], F(0)) + n[comp]
            else:
                k += n[comp] * F(Q[comp])
            coef[Cc[comp]] = coef.get(Cc[comp], F(0)) - n[comp]
        return coef, k

    def rng(coef, k):
        lo = hi = k
        for v, c in coef.items():
            a, b = box[v]
            lo += min(c * a, c * b); hi += max(c * a, c * b)
        return lo, hi

    cX, kX = affine(n1); cY, kY = affine(n1p)
    Xl, _ = rng(cX, kX); Yl, Yh = rng(cY, kY)
    if Yl >= 0:
        slope, icp = F(1), F(0)
    elif Yh <= 0:
        slope, icp = F(-1), F(0)
    else:
        slope = (Yh + Yl) / (Yh - Yl); icp = Yh * (1 - slope)
    # X + smax(slope Y + icp) >= c0 - (1-cmin) max(0,-Xl)  <=>  -(cX + smax slope cY).v <= rhs
    coef = {}
    for v, c in cX.items():
        coef[v] = coef.get(v, F(0)) - c
    for v, c in cY.items():
        coef[v] = coef.get(v, F(0)) - smax * slope * c
    rhs = -c0 + (1 - cmin) * max(F(0), -Xl) + smax * icp + kX + smax * slope * kY
    return {k: v for k, v in coef.items() if v != 0}, rhs


def option_rows(kind, opt, rho, fr):
    """(n0, c0) list for option code `opt` of a clearance disjunction with radius rho (Lemma CL)."""
    m = re.fullmatch(r"E([uv])(-?1)", opt)
    if m:
        g = int(m.group(2))
        if m.group(1) == "u":
            return [((g, 0), H + rho), ((0, -1), -H), ((0, 1), -H)]
        return [((0, g), H + rho), ((-1, 0), -H), ((1, 0), -H)]
    m = re.fullmatch(r"V(-?1)(-?1)_(\d)", opt)
    sa, sb, j = int(m.group(1)), int(m.group(2)), int(m.group(3))
    e0, e1, b = ucirc(C.SECT_T[j]), ucirc(C.SECT_T[j + 1]), ucirc(C.SECT_B[j])
    kap = min(e0[0] * b[0] + e0[1] * b[1], e1[0] * b[0] + e1[1] * b[1])
    return [((sa, 0), H), ((0, sb), H), ((-e0[1] * sa, e0[0] * sb), (e0[0] - e0[1]) / 2),
            ((e1[1] * sa, -e1[0] * sb), (e1[1] - e1[0]) / 2), ((b[0] * sa, b[1] * sb), (b[0] + b[1]) / 2 + rho * kap)]


def circle_rows(opt, radius):
    m = re.fullmatch(r"C(\d)_(\d)", opt)
    q, j = int(m.group(1)), int(m.group(2))
    def r90(v, k):
        x, y = v
        for _ in range(k):
            x, y = -y, x
        return (x, y)
    e0, e1, b = r90(ucirc(C.SECT_T[j]), q), r90(ucirc(C.SECT_T[j + 1]), q), r90(ucirc(C.SECT_B[j]), q)
    kap = min(ucirc(C.SECT_T[j])[0] * ucirc(C.SECT_B[j])[0] + ucirc(C.SECT_T[j])[1] * ucirc(C.SECT_B[j])[1],
              ucirc(C.SECT_T[j + 1])[0] * ucirc(C.SECT_B[j])[0] + ucirc(C.SECT_T[j + 1])[1] * ucirc(C.SECT_B[j])[1])
    return [((-e0[1], e0[0]), F(0)), ((e1[1], -e1[0]), F(0)), (b, radius * kap)]


def derive(name, hdr, box):
    """independently derive the realised row called `name`."""
    P = (F(hdr["P"][0]), F(hdr["P"][1])); rho = F(hdr["rho"])
    tilts = hdr["tilts"]
    FA = frame_A(); F0 = (F(1), F(0), F(0), F(1))
    frT = {} if not tilts else {int(i): frame_T(*v) for i, v in tilts.items()}
    parts = name.split(":")
    if parts[0] == "ch":
        axis, a, b = parts[1], parts[2], parts[3]
        ka, la, kb, lb = int(a[0]), int(a[1]), int(b[0]), int(b[1])
        if axis == "x":
            between = [(k, la) for k in range(ka + 1, kb)]
        else:
            between = [(ka, l) for l in range(la + 1, lb)]
        n = sum(1 for c in between if c not in C.HOLES)
        g = max(C.SIG0, C.S + n)
        va = ("X" if axis == "x" else "Y") + a; vb = ("X" if axis == "x" else "Y") + b
        return {va: F(1), vb: F(-1)}, -g
    if parts[0] == "dk" and parts[1] == "A":
        cell = parts[2]; opt, r = parts[3], int(parts[4])
        n0, c0 = option_rows("A", opt, rho, FA)[r]
        return realise_indep(n0, FA, c0, P, ("X" + cell, "Y" + cell), box)
    if parts[0] == "dk" and parts[1] == "T":
        i = int(parts[2]); opt, r = parts[3], int(parts[4])
        n0, c0 = option_rows("T", opt, rho, frT[i])[r]
        return realise_indep(n0, frT[i], c0, P, ("x%d" % i, "y%d" % i), box)
    if parts[0] == "tz":
        i = int(parts[1]); cell = parts[2]; opt, r = parts[3], int(parts[4])
        n0, c0 = option_rows("A", opt, H, FA)[r]
        return realise_indep(n0, FA, c0, ("x%d" % i, "y%d" % i), ("X" + cell, "Y" + cell), box)
    if parts[0] == "dk" and parts[1] == "Z":
        i = int(parts[2]); opt, r = parts[3], int(parts[4])
        n0, c0 = circle_rows(opt, H + rho)[r]
        return realise_indep(n0, F0, c0, P, ("x%d" % i, "y%d" % i), box)
    if parts[0] == "zz":
        opt, r = parts[1], int(parts[2])
        n0, c0 = circle_rows(opt, F(1))[r]
        return realise_indep(n0, F0, c0, ("x2", "y2"), ("x1", "y1"), box)
    if parts[0] in ("tc", "tt", "aa"):
        code = parts[-1]
        m = re.fullmatch(r"([ab])([12])(-?1)", code)
        ax, which, g = m.group(1), int(m.group(2)), int(m.group(3))
        n0 = (g, 0) if ax == "a" else (0, g)
        if parts[0] == "tc":
            i = int(parts[1]); cell = parts[2]
            T = C.Tilt(*[F(v) for v in tilts[str(i)][:2]], tilts[str(i)][2])
            K = (1 + T.W) / 2
            z1, fr1 = ("x%d" % i, "y%d" % i), frT[i]
            z2, fr2 = ("X" + cell, "Y" + cell), FA
        elif parts[0] == "tt":
            T1 = C.Tilt(*[F(v) for v in tilts["1"][:2]], tilts["1"][2])
            T2 = C.Tilt(*[F(v) for v in tilts["2"][:2]], tilts["2"][2])
            K = H + C.phi_rel_low(T1, T2) / 2
            z1, fr1, z2, fr2 = ("x1", "y1"), frT[1], ("x2", "y2"), frT[2]
        else:
            a, b = parts[1], parts[2]
            K = F(1)
            z1, fr1, z2, fr2 = ("X" + a, "Y" + a), FA, ("X" + b, "Y" + b), FA
        fr = fr1 if which == 1 else fr2
        return realise_indep(n0, fr, K, z2, z1, box)
    raise ValueError("unknown row " + name)


def walk(node, hdr, J, box, chosen, stats, last_opt=None):
    if any(box[v][0] > box[v][1] for v in box):
        return
    if "y" in node or "d" in node:
        specs = list(J.base) + list(chosen) if "y" in node else list(last_opt)
        for sp in specs:
            coef, rhs, name = C.realise(sp, box)
            if "y" in node and name not in node["y"]:
                continue
            c2, r2 = derive(name, hdr, box)
            if c2 != coef or r2 != rhs:
                raise SystemExit("FD INDEP FAIL: row %s differs" % name)
            stats["rows"] += 1
        return
    if "b" in node:
        for opt, ch in zip(J.disj[node["b"]], node["ch"]):
            walk(ch, hdr, J, box, chosen + list(opt), stats, opt)
        return
    if "s" in node:
        var = node["s"]; c = F(node["c"])
        lo = dict(box); lo[var] = (box[var][0], c)
        hi = dict(box); hi[var] = (c, box[var][1])
        walk(node["ch"][0], hdr, J, lo, chosen, stats)
        walk(node["ch"][1], hdr, J, hi, chosen, stats)


if __name__ == "__main__":
    import fd_verify as FV
    stats = {"rows": 0, "jobs": 0}
    args = sys.argv[1:]
    jsel = None
    if args and args[0].startswith("--jobs="):
        a, b = args[0][len("--jobs="):].split(":"); jsel = (int(a), int(b)); args = args[1:]
    for path in args:
        for line in (gzip.open(path, 'rt') if path.endswith('.gz') else open(path)):
            if not line.strip():
                continue
            rec = json.loads(line)
            for ci, cert in enumerate(rec["certs"]):
                if jsel is not None and not (jsel[0] <= ci < jsel[1]):
                    continue
                J = FV.Job(cert["job"])
                walk(cert["tree"], cert["job"], J, dict(J.box0), [], stats)
                stats["jobs"] += 1
    print("jobs %d, rows re-derived and matched %d" % (stats["jobs"], stats["rows"]))
    print("FD INDEP PASS")
