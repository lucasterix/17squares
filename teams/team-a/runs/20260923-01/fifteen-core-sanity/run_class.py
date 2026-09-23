"""DISCOVERY search (floats, HEURISTIC): minimise L over ACTUAL 17-square
packings with squares 0..14 constrained to |theta| <= 1/64 rad (via
theta = sin(phi)/64) and squares 15, 16 free.

Usage:  /opt/homebrew/bin/python3 run_class.py <family> <outfile.jsonl> [nproc]
families: grid, relax, random, e1proj, hop
Each line of the output: one start, with L after penalty stage (L_pen), its
residual energy E_pen, max violation, a fixed-L feasibility check at
L_feas = L_pen*(1+1e-6) (E_feas), the free angles (deg) and the config.
"""
import json, math, os, random, sys, time
from fractions import Fraction as Fr
from multiprocessing import Pool
import sq

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../")
V = 11689 / 2500
NC = int(os.environ.get("NCORE", "15"))  # 0 = unconstrained control


def phi_of(th):
    """core tilt -> phi with TMAX*sin(phi) = th (clipped)."""
    r = max(-1.0, min(1.0, th / sq.TMAX))
    return math.asin(r)


def grid_start(miss, a1, a2, seed, L0=4.9):
    rnd = random.Random(seed)
    p = L0 / 4
    x = []
    cells = [(a, b) for b in range(4) for a in range(4) if (a, b) != miss]
    for (a, b) in cells:
        x += [(a + 0.5) * p + rnd.gauss(0, 0.02), (b + 0.5) * p + rnd.gauss(0, 0.02),
              phi_of(rnd.uniform(-1, 1) * sq.TMAX * 0.5)]
    mx, my = (miss[0] + 0.5) * p, (miss[1] + 0.5) * p
    ang = rnd.uniform(0, 2 * math.pi)
    off = 0.35
    x += [mx + off * math.cos(ang), my + off * math.sin(ang), math.radians(a1)]
    x += [mx - off * math.cos(ang), my - off * math.sin(ang), math.radians(a2)]
    return x, L0


def relax_start(path, seed, L0=None, noise=0.02):
    d = json.load(open(path))
    rnd = random.Random(seed)
    r = d["r"]
    L0 = L0 or V + 0.08
    sc = L0 / V
    p4 = V / 4
    x = []
    for b in range(4):
        if b == r:
            if "p" in d:
                xs = [float(Fr(v)) + 0.5 for v in d["p"]]
            else:
                xs = [0.5 + k * (V - 1) / 2 for k in range(3)]
            for cx in xs:
                x += [cx * sc + rnd.gauss(0, noise), ((b + 0.5) * p4) * sc + rnd.gauss(0, noise), 0.0]
        else:
            for a in range(4):
                x += [((a + 0.5) * p4) * sc + rnd.gauss(0, noise),
                      ((b + 0.5) * p4) * sc + rnd.gauss(0, noise), 0.0]
    for Q in ("Q1", "Q2"):
        z = [float(Fr(v)) for v in d[Q]["z"]]
        u = [float(Fr(v)) for v in d[Q]["u"]]
        x += [z[0] * sc + rnd.gauss(0, noise), z[1] * sc + rnd.gauss(0, noise), math.atan2(u[1], u[0])]
    assert len(x) == 51
    return x, L0


def random_start(seed, L0=5.3):
    rnd = random.Random(seed)
    x = []
    for k in range(17):
        th = rnd.uniform(-sq.TMAX, sq.TMAX) if k < NC else rnd.uniform(0, math.pi / 2)
        x += [rnd.uniform(0.5, L0 - 0.5), rnd.uniform(0.5, L0 - 0.5),
              phi_of(th) if k < NC else th]
    return x, L0


def e1proj_start(free_pair, seed, L0=4.9):
    d = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
    U = float(d["L"])
    rnd = random.Random(seed)
    sc = L0 / U
    sqs = d["squares"]
    order = [k for k in range(17) if k not in free_pair] + list(free_pair)
    x = []
    for n, k in enumerate(order):
        s = sqs[k]
        th = float(s["theta"])
        if n < NC:
            # nearest axis orientation, tilt dropped
            th = 0.0
            x += [float(s["x"]) * sc + rnd.gauss(0, 0.03), float(s["y"]) * sc + rnd.gauss(0, 0.03), 0.0]
        else:
            x += [float(s["x"]) * sc, float(s["y"]) * sc, th]
    return x, L0


def free_deg(x):
    out = []
    for k in (15, 16):
        t = math.degrees(x[3 * k + 2]) % 90.0
        out.append(round(min(t, 90 - t), 4))
    return out


def run_one(task):
    tag, x, L0 = task[:3]
    sq.FORCED = dict(task[3]) if len(task) > 3 else {}
    t = time.time()
    try:
        # forced squares: start angle given as theta -> phi
        for k, (a, b) in sq.FORCED.items():
            x[3 * k + 2] = math.asin(max(-1.0, min(1.0, (x[3 * k + 2] - a) / b)))
        mus = tuple(float(v) for v in os.environ["MUS"].split(",")) if os.environ.get("MUS") else \
            (1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8)
        x, L = sq.minimize_L(x, L0, NC, mus=mus)
        E, mv, _ = sq.max_viol(x, L, NC)
        Lf = L * (1 + 1e-6)
        xf, Ef = sq.feasibilize(x, Lf, NC, maxit=3000)
        # store actual theta for forced squares (identity map afterwards)
        for k, (a, b) in sq.FORCED.items():
            xf[3 * k + 2] = a + b * math.sin(xf[3 * k + 2])
        sq.FORCED = {}
        return {"tag": tag, "L_pen": L, "E_pen": E, "maxviol": mv, "L_feas": Lf, "E_feas": Ef,
                "free_tilt_deg": free_deg(xf), "sec": round(time.time() - t, 1),
                "x": [round(v, 15) for v in xf]}
    except Exception as e:  # never silently drop
        return {"tag": tag, "error": repr(e)}


def tasks(fam):
    T = []
    if fam == "grid":
        pairs = [(45, 2), (45, 10), (45, 20), (30, 5), (20, 20), (45, 45), (25, -15), (40, -8), (18.2, 3), (35, 35)]
        for b in range(4):
            for a in range(4):
                for n, (a1, a2) in enumerate(pairs):
                    seed = 1000 * (4 * b + a) + n
                    x, L0 = grid_start((a, b), a1, a2, seed)
                    T.append(("grid:%d,%d:%s,%s" % (a, b, a1, a2), x, L0))
    elif fam == "relax":
        C = [ROOT + "teams/team-a/runs/20260922-01/core-row-geometry/cands/" + f for f in
             ("NCORE_r1.json", "PAIRW_p.json", "PAIRW_nop.json", "N1_nop.json", "ALT_nop.json")]
        C += [ROOT + "teams/team-a/runs/20260923-01/core-plus-x/controls/" + f for f in
              ("ctl_r0_01.json", "ctl_r0_02.json")]
        for c in C:
            for s in range(6):
                for L0 in (V + 0.02, V + 0.15):
                    x, L0 = relax_start(c, 17 * s + int(L0 * 100), L0=L0, noise=0.01 + 0.02 * s)
                    T.append(("relax:%s:s%d:L0=%.3f" % (os.path.basename(c), s, L0), x, L0))
    elif fam == "random":
        for s in range(int(os.environ.get("NRAND", "240"))):
            x, L0 = random_start(int(os.environ.get("RSEED", "50000")) + s,
                                 L0=float(os.environ.get("RL0", "5.3")))
            T.append(("random:%d" % s, x, L0))
    elif fam == "e1proj":
        d = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
        tilted = [s["i"] for s in d["squares"] if abs(float(s["theta"])) > 0.1]
        pairs = [(a, b) for a in tilted for b in tilted if a < b]
        for n, fp in enumerate(pairs):
            x, L0 = e1proj_start(fp, 7000 + n)
            T.append(("e1proj:%d,%d" % fp, x, L0))
    elif fam == "forced":
        # F <= D regime probe: |tilt_15| in [18.19, 45] deg, |tilt_16| in [2.40, 45] deg
        lo1, lo2, hi = math.radians(18.19), math.radians(2.40), math.pi / 4
        for sgn in (1, -1):
            fd = {15: ((lo1 + hi) / 2, (hi - lo1) / 2),
                  16: (sgn * (lo2 + hi) / 2, sgn * (hi - lo2) / 2)}
            pairs = [(45, 3 * sgn), (45, 10 * sgn), (30, 20 * sgn), (20, 5 * sgn), (40, 40 * sgn)]
            for b in range(4):
                for a in range(4):
                    for n, (a1, a2) in enumerate(pairs):
                        x, L0 = grid_start((a, b), a1, a2, 3000 * (4 * b + a) + n + 97 * sgn, L0=5.0)
                        T.append(("forced%+d:grid:%d,%d:%s,%s" % (sgn, a, b, a1, a2), x, L0, fd))
            for s in range(40):
                x, L0 = random_start(90000 + s + 500 * sgn)
                x[3 * 15 + 2] = random.Random(s).uniform(lo1, hi)
                x[3 * 16 + 2] = sgn * random.Random(s + 1).uniform(lo2, hi)
                T.append(("forced%+d:random:%d" % (sgn, s), x, L0, fd))
    elif fam == "hop":
        import zlib
        src = os.environ["HOPSRC"]
        best = []
        for f in src.split(","):
            for line in open(f):
                r = json.loads(line)
                if "x" in r and r["E_feas"] < 1e-20:
                    best.append(r)
        best.sort(key=lambda r: r["L_feas"])
        seen, pick = set(), []
        for r in best:
            key = (round(r["L_feas"], 4), tuple(round(v) for v in sorted(r["free_tilt_deg"])))
            if key not in seen:
                seen.add(key)
                pick.append(r)
        pick = pick[:int(os.environ.get("HOPTOP", "8"))]
        lo1, lo2, hi = math.radians(18.19), math.radians(2.40), math.pi / 4
        for b in pick:
            fd = None
            if b["tag"].startswith("forced") or b["tag"].startswith("hop:forced"):
                sgn = 1 if "forced+1" in b["tag"] else -1
                fd = {15: ((lo1 + hi) / 2, (hi - lo1) / 2),
                      16: (sgn * (lo2 + hi) / 2, sgn * (hi - lo2) / 2)}
            for s in range(int(os.environ.get("HOPN", "12"))):
                rnd = random.Random(zlib.crc32(("%s|%d" % (b["tag"], s)).encode()))
                sig = [0.03, 0.06, 0.1, 0.15][s % 4]
                x = list(b["x"])
                for k in range(17):
                    x[3 * k] += rnd.gauss(0, sig)
                    x[3 * k + 1] += rnd.gauss(0, sig)
                    if k >= NC:
                        x[3 * k + 2] += rnd.gauss(0, 3 * sig) if fd is None else 0.0
                    else:
                        x[3 * k + 2] = rnd.uniform(-1.5, 1.5)
                t = ("hop:%s:s%d" % (b["tag"], s), x, b["L_feas"] + 0.1)
                T.append(t + (fd,) if fd else t)
    return T


if __name__ == "__main__":
    fam, out = sys.argv[1], sys.argv[2]
    npr = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    T = tasks(fam)
    done = set()
    if os.path.exists(out):
        for line in open(out):
            done.add(json.loads(line)["tag"])
    T = [t for t in T if t[0] not in done]
    print(fam, "tasks", len(T), flush=True)
    with Pool(npr) as P, open(out, "a") as fh:
        for r in P.imap_unordered(run_one, T):
            fh.write(json.dumps(r) + "\n")
            fh.flush()
