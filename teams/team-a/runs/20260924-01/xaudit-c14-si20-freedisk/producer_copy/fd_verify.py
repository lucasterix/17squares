"""fd_verify.py -- EXACT verifier (fractions.Fraction only; no floats are used in any decision).

Checks certificate files produced by fd_bnb/fd_run:
  * every job tree: branch nodes list ALL options of the named disjunction (fd_core definitions, re-derived here
    from the job header), spatial splits cover their parent, empty-box leaves are empty, dead-option leaves have a
    row that is infeasible on the box by itself, Farkas leaves satisfy
        sum_j min_{v_j in box} S_j v_j  >  sum_i y_i rhs_i,  S_j = sum_i y_i a_ij,  y_i >= 0,
    with rows realised by fd_core.realise on the leaf box (Lemma ROT: valid on that box);
  * every p-box: rho > 0, (1/2 - rho)^2 >= hx^2 + hy^2 (the disk of radius 1/2 about any point of the box
    contains the disk of radius rho about the box centre), and the union of the job tilt-coverages plus the
    rank-cut box [MMIN, R]^2 (H16-R3) covers [MMIN, MMAX]^2 for each of the four sign pairs;
  * the p-boxes cover F' = {Lam <= x <= y, x + y <= V} (exact elementary-cell test).
Refuses to run under python -O.  Prints per-file summaries and 'FD VERIFY PASS'."""
import json, sys, os, gzip
from fractions import Fraction as F

if not __debug__:
    raise SystemExit("refusing to run with python -O")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fd_core as C

LAM = C.EL + F(1843, 5000)       # slab lemma: x0 >= s + iota + e_r, e_r = 1843/5000 <= sqrt(1-gamma^2)/2
assert (2 * F(1843, 5000)) ** 2 <= 1 - C.GAM ** 2
# rank cut (Lemma RC): w increasing on [0, sqrt2-1] and w(R) < W0; every T tilt has m in [MMIN, MMAX]
assert C.R_RANK ** 2 + 2 * C.R_RANK - 1 < 0 and C.wm(C.R_RANK) < C.W0
assert C.MMAX ** 2 + 2 * C.MMAX - 1 > 0            # MMAX > sqrt2 - 1 = tan(pi/8)
assert C.MMIN == F(1, 128)                          # t > 1/64 => m = tan(t/2) > t/2 > 1/128
# A squares have width <= cos(1/64) + sin(1/64) <= 1 + 1/64 < W0 (H16-R3 hypothesis for the 14 A squares)
assert 1 + F(1, 64) < C.W0


class Fail(Exception):
    pass


def fr(x):
    return F(x)


def centre(box):
    return {k: (a + b) / 2 for k, (a, b) in box.items()}


def exact_min(coefs, box):
    """min over the box of sum_j coef_j v_j (exact rational coefficients)."""
    tot = F(0)
    for var, c in coefs.items():
        tot += c * box[var][0] if c >= 0 else c * box[var][1]
    return tot


class Job:
    def __init__(self, hdr):
        self.P = (fr(hdr["P"][0]), fr(hdr["P"][1]))
        self.rho = fr(hdr["rho"])
        self.cells = [tuple(c) for c in hdr["cells"]]
        self.ts = tuple(hdr["ts"])
        if hdr["tilts"] is None:
            self.tilts = None
        else:
            self.tilts = {int(i): C.Tilt(fr(v[0]), fr(v[1]), int(v[2])) for i, v in hdr["tilts"].items()}
            if set(self.tilts) != set(self.ts):
                raise Fail("tilt keys != ts")
        self.box0, self.base, self.disj = C.base_problem(self.P, self.rho, self.tilts, set(hdr["mode"]), self.cells, self.ts)
        self.nleaf = 0; self.ndead = 0; self.nempty = 0

    def dead(self, opt, box):
        for sp in opt:
            coef, rhs, _ = C.realise(sp, box)
            if exact_min(coef, box) > rhs:
                return True
        return False

    def check(self, node, box, chosen, used, last_opt=None):
        if "e" in node:
            if not any(box[v][0] > box[v][1] for v in box):
                raise Fail("empty-box leaf on a nonempty box")
            self.nempty += 1
            return
        if any(box[v][0] > box[v][1] for v in box):
            return  # an empty box refutes everything below it; still accept (sound)
        if "d" in node:
            if last_opt is None or not self.dead(last_opt, box):
                raise Fail("dead-option leaf not dead")
            self.ndead += 1
            return
        if "y" in node:
            rows = [C.realise(sp, box) for sp in self.base] + [C.realise(sp, box) for sp in chosen]
            names = {}
            for r in rows:
                if r[2] in names:
                    raise Fail("duplicate row name " + r[2])
                names[r[2]] = r
            S = {}; rhs = F(0)
            for nm, ys in node["y"].items():
                y = fr(ys)
                if y < 0:
                    raise Fail("negative multiplier")
                if nm not in names:
                    raise Fail("unknown row " + nm)
                coef, r, _ = names[nm]
                rhs += y * r
                for var, c in coef.items():
                    S[var] = S.get(var, F(0)) + y * c
            if not exact_min(S, box) > rhs:
                raise Fail("Farkas leaf fails")
            self.nleaf += 1
            return
        if "b" in node:
            dn = node["b"]
            if dn not in self.disj or dn in used:
                raise Fail("bad disjunction " + dn)
            opts = self.disj[dn]
            if len(node["ch"]) != len(opts):
                raise Fail("branch does not list all options of " + dn)
            for opt, ch in zip(opts, node["ch"]):
                self.check(ch, box, chosen + list(opt), used | {dn}, opt)
            return
        if "s" in node:
            var = node["s"]; c = fr(node["c"])
            if var not in box or not (box[var][0] <= c <= box[var][1]):
                raise Fail("bad split")
            lo = dict(box); lo[var] = (box[var][0], c)
            hi = dict(box); hi[var] = (c, box[var][1])
            self.check(node["ch"][0], lo, chosen, used)
            self.check(node["ch"][1], hi, chosen, used)
            return
        raise Fail("unknown node")


def rect_cover(boxes, target):
    """closed boxes (x0,x1,y0,y1) cover the closed box target?  elementary-cell test."""
    tx0, tx1, ty0, ty1 = target
    xs = sorted({tx0, tx1} | {b[0] for b in boxes if tx0 < b[0] < tx1} | {b[1] for b in boxes if tx0 < b[1] < tx1})
    ys = sorted({ty0, ty1} | {b[2] for b in boxes if ty0 < b[2] < ty1} | {b[3] for b in boxes if ty0 < b[3] < ty1})
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx0, cx1, cy0, cy1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            if not any(b[0] <= cx0 and cx1 <= b[1] and b[2] <= cy0 and cy1 <= b[3] for b in boxes):
                return False
    return True


def tilt_coverage_ok(jobs_cov):
    """jobs_cov: list of (kind, data).  kind 'all' | 'T1' (sg, m0, m1) | 'T2' (sg, m0, m1) | 'pair' (sg1, sg2, box)."""
    lo, hi = C.MMIN, C.MMAX
    for s1 in (1, -1):
        for s2 in (1, -1):
            boxes = [(lo, C.R_RANK, lo, C.R_RANK)]
            for kind, dat in jobs_cov:
                if kind == "all":
                    boxes.append((lo, hi, lo, hi))
                elif kind == "T1" and dat[0] == s1:
                    boxes.append((dat[1], dat[2], lo, hi))
                elif kind == "T2" and dat[0] == s2:
                    boxes.append((lo, hi, dat[1], dat[2]))
                elif kind == "pair" and dat[0] == s1 and dat[1] == s2:
                    boxes.append(dat[2])
            if not rect_cover(boxes, (lo, hi, lo, hi)):
                return False
    return True


TREES = [True]


def check_pbox(rec, stats):
    x0, x1, y0, y1 = (fr(v) for v in rec["pbox"])
    P = ((x0 + x1) / 2, (y0 + y1) / 2)
    rho = fr(rec["rho"])
    if not (0 < rho < F(1, 2) and (F(1, 2) - rho) ** 2 >= ((x1 - x0) / 2) ** 2 + ((y1 - y0) / 2) ** 2):
        raise Fail("p-box radius condition")
    cov = []
    for cert in rec["certs"]:
        hdr = cert["job"]
        if (fr(hdr["P"][0]), fr(hdr["P"][1])) != P or fr(hdr["rho"]) != rho:
            raise Fail("job header P/rho mismatch")
        if TREES[0]:
            J = Job(hdr)
            J.check(cert["tree"], dict(J.box0), [], frozenset())
            stats["leaves"] += J.nleaf; stats["dead"] += J.ndead
        stats["jobs"] += 1
        ts = tuple(hdr["ts"])
        if hdr["tilts"] is None or len(ts) == 0:
            cov.append(("all", None))
        elif len(ts) == 1:
            m0, m1, sg = hdr["tilts"][str(ts[0])]
            cov.append(("T%d" % ts[0], (int(sg), fr(m0), fr(m1))))
        else:
            a = hdr["tilts"]["1"]; b = hdr["tilts"]["2"]
            cov.append(("pair", (int(a[2]), int(b[2]), (fr(a[0]), fr(a[1]), fr(b[0]), fr(b[1])))))
    if not tilt_coverage_ok(cov):
        raise Fail("tilt coverage incomplete for p-box %s" % rec["pbox"])
    return (x0, x1, y0, y1)


def domain_cover_ok(pboxes):
    """closed p-boxes cover F' = {x >= LAM, y >= x, x + y <= V}."""
    xs = sorted({LAM, C.V / 2} | {b[0] for b in pboxes} | {b[1] for b in pboxes})
    ys = sorted({LAM, C.V - LAM} | {b[2] for b in pboxes} | {b[3] for b in pboxes})
    xs = [x for x in xs if LAM <= x <= C.V / 2]
    ys = [y for y in ys if LAM <= y <= C.V - LAM]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx0, cx1, cy0, cy1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            x = max(cx0, LAM)
            if not (max(cy0, x) <= min(cy1, C.V - x)):
                continue       # the closed cell misses F'
            if not any(b[0] <= cx0 and cx1 <= b[1] and b[2] <= cy0 and cy1 <= b[3] for b in pboxes):
                return False, (cx0, cx1, cy0, cy1)
    return True, None


def main(paths, need_cover=True):
    stats = {"leaves": 0, "dead": 0, "jobs": 0}
    pboxes = []
    for path in paths:
        for line in (gzip.open(path, 'rt') if path.endswith('.gz') else open(path)):
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            pboxes.append(check_pbox(rec, stats))
    print("p-boxes %d, jobs %d, Farkas leaves %d, dead-option leaves %d" % (len(pboxes), stats["jobs"], stats["leaves"], stats["dead"]))
    if need_cover:
        ok, cell = domain_cover_ok(pboxes)
        if not ok:
            print("DOMAIN NOT COVERED; first uncovered cell", [float(v) for v in cell])
            raise SystemExit("FD VERIFY INCOMPLETE")
        print("domain F' covered by the p-boxes")
    print("FD VERIFY PASS" if TREES[0] else "FD COVER PASS (job trees NOT checked in this run; check them with chunked runs)")


if __name__ == "__main__":
    args = sys.argv[1:]
    need = True
    if args and args[0] == "--partial":
        need = False; args = args[1:]
    if args and args[0] == "--cover-only":
        # checks p-box radius conditions, tilt coverage (from job headers) and the cover of F'; the trees
        # themselves are checked by separate (chunked) runs without this flag
        TREES[0] = False; args = args[1:]
    try:
        main(args, need)
    except Fail as e:
        raise SystemExit("FD VERIFY FAIL: %s" % e)
