"""xa_verify.py -- auditor's OWN exact replay of the SI20FD certificate (xaudit-c14-si20-freedisk).

Independent of the producer's code: geometry, rows, W+ boxes, tilt enclosures, tree semantics, p-box radius test,
tilt coverage (own sweep algorithm) and the cover of F' (own slab algorithm) are implemented in xa_geom.py / here.
Fractions only; floats are never used in a decision.

usage:
  python3 xa_verify.py trees  OUT.jsonl FILE.jsonl.gz [START END]   check the job trees of records START..END-1;
                                                                  one JSON line per JOB is appended to OUT, and
                                                                  jobs already recorded ok are skipped (resumable)
  python3 xa_verify.py cover  FILE1.jsonl.gz ...                  p-box radius, tilt coverage, cover of F'
  python3 xa_verify.py summary CERT.jsonl.gz=OUT.jsonl ...         every job of every record present and ok; totals
"""
import sys, os, json, gzip, time
from fractions import Fraction as Fr

if not __debug__:
    raise SystemExit("refusing to run with python -O")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_geom as G


class Bad(Exception):
    pass


def parse_header(h):
    if set(h) != {"P", "rho", "cells", "ts", "tilts", "mode"}:
        raise Bad("unexpected header keys %s" % sorted(h))
    cells = [tuple(c) for c in h["cells"]]
    if len(set(cells)) != len(cells) or any(c not in G.OCC for c in cells):
        raise Bad("bad cluster")
    ts = tuple(h["ts"])
    if len(set(ts)) != len(ts) or any(i not in (1, 2) for i in ts):
        raise Bad("bad ts")
    mode = set(h["mode"])
    if not mode <= {"aa"}:
        raise Bad("unknown mode")
    if h["tilts"] is None:
        tilts = None
    else:
        if set(int(k) for k in h["tilts"]) != set(ts):
            raise Bad("tilt keys")
        tilts = {}
        for k, v in h["tilts"].items():
            if int(v[2]) not in (1, -1):
                raise Bad("sign")
            tilts[int(k)] = G.TiltBox(Fr(v[0]), Fr(v[1]), int(v[2]))
    return cells, ts, tilts, mode


class JobCheck:
    def __init__(self, h):
        cells, ts, tilts, mode = parse_header(h)
        self.box0, base, dis = G.build_job(h["P"], h["rho"], cells, ts, tilts, mode)
        self.base_lin = {}
        for sp in base:
            if sp[3] in self.base_lin:
                raise Bad("duplicate base name")
            self.base_lin[sp[3]] = (sp[1], sp[2])
        self.dis = {}
        allnames = set(self.base_lin)
        for dn, opts in dis.items():
            popts = []
            for opt in opts:
                po = []
                for sp in opt:
                    if sp[6] in allnames:
                        raise Bad("duplicate row name " + sp[6])
                    allnames.add(sp[6])
                    po.append(G.prep(sp))
                popts.append(po)
            self.dis[dn] = popts
        self.nf = self.nd = self.ne = 0

    def run(self, tree):
        # iterative DFS: (node, box, chosen: dict name->pre, used: frozenset, last option or None)
        stack = [(tree, self.box0, {}, frozenset(), None)]
        while stack:
            node, box, chosen, used, last = stack.pop()
            empty = any(lo > hi for lo, hi in box.values())
            if "e" in node:
                if not empty:
                    raise Bad("empty leaf on nonempty box")
                self.ne += 1
                continue
            if empty:
                continue            # no configuration in an empty box: sound to accept
            if "d" in node:
                if last is None or not any(G.dead_row(pre, box) for pre in last):
                    raise Bad("dead leaf not dead")
                self.nd += 1
                continue
            if "y" in node:
                S = {}; rhs = Fr(0)
                for name, ys in node["y"].items():
                    y = Fr(ys)
                    if y < 0:
                        raise Bad("negative multiplier")
                    if name in self.base_lin:
                        co, r = self.base_lin[name]
                    elif name in chosen:
                        co, r = G.realise(chosen[name], box)
                    else:
                        raise Bad("row not available: " + name)
                    if y == 0:
                        continue
                    rhs += y * r
                    for v, c in co.items():
                        S[v] = S.get(v, 0) + y * c
                if not G.lin_min(S, box) > rhs:
                    raise Bad("Farkas leaf fails")
                self.nf += 1
                continue
            if "b" in node:
                dn = node["b"]
                if dn not in self.dis or dn in used:
                    raise Bad("bad branch " + str(dn))
                opts = self.dis[dn]
                ch = node["ch"]
                if len(ch) != len(opts):
                    raise Bad("branch does not list every option")
                nu = used | {dn}
                for opt, c in zip(opts, ch):
                    nc = dict(chosen)
                    for pre in opt:
                        nc[pre[6]] = pre
                    stack.append((c, box, nc, nu, opt))
                continue
            if "s" in node:
                v = node["s"]; c = Fr(node["c"])
                if v not in box or not (box[v][0] <= c <= box[v][1]) or len(node["ch"]) != 2:
                    raise Bad("bad split")
                b1 = dict(box); b1[v] = (box[v][0], c)
                b2 = dict(box); b2[v] = (c, box[v][1])
                stack.append((node["ch"][0], b1, chosen, used, None))
                stack.append((node["ch"][1], b2, chosen, used, None))
                continue
            raise Bad("unknown node")


def check_record_trees(rec):
    x0, x1, y0, y1 = (Fr(v) for v in rec["pbox"])
    P = ((x0 + x1) / 2, (y0 + y1) / 2); rho = Fr(rec["rho"])
    nf = nd = ne = 0
    for cert in rec["certs"]:
        h = cert["job"]
        if (Fr(h["P"][0]), Fr(h["P"][1])) != P or Fr(h["rho"]) != rho:
            raise Bad("header P/rho differ from the p-box")
        J = JobCheck(h)
        J.run(cert["tree"])
        nf += J.nf; nd += J.nd; ne += J.ne
    return nf, nd, ne


# ------------------------------------------------------------------ interval-union helpers (own)
def covers_interval(ivs, a, b):
    """closed intervals ivs cover [a, b]?"""
    ivs = sorted(iv for iv in ivs if iv[1] >= a and iv[0] <= b)
    cur = a
    for lo, hi in ivs:
        if lo > cur:
            return False
        if hi > cur:
            cur = hi
        if cur >= b:
            return True
    return cur >= b


def rects_cover(rects, X0, X1, Y0, Y1):
    """closed rectangles (x0,x1,y0,y1) cover [X0,X1]x[Y0,Y1]?  Sweep: for every slab between consecutive
    x-breakpoints the rectangles spanning the whole slab must cover [Y0,Y1] (a rectangle meeting the open slab
    spans it, because its x-edges are breakpoints); the breakpoints themselves are covered by closedness
    (limit of the neighbouring slabs, closed union of finitely many closed sets)."""
    xs = sorted({X0, X1} | {r[0] for r in rects if X0 < r[0] < X1} | {r[1] for r in rects if X0 < r[1] < X1})
    for a, b in zip(xs, xs[1:]):
        ivs = [(r[2], r[3]) for r in rects if r[0] <= a and b <= r[1]]
        if not covers_interval(ivs, Y0, Y1):
            return False
    return True


def tilt_cover(jobs):
    for s1 in (1, -1):
        for s2 in (1, -1):
            rects = [(G.MMIN, G.RR, G.MMIN, G.RR)]           # Lemma RC (H16-R3)
            for kind, dat in jobs:
                if kind == "all":
                    rects.append((G.MMIN, G.MMAX, G.MMIN, G.MMAX))
                elif kind == 1 and dat[0] == s1:
                    rects.append((dat[1], dat[2], G.MMIN, G.MMAX))
                elif kind == 2 and dat[0] == s2:
                    rects.append((G.MMIN, G.MMAX, dat[1], dat[2]))
            if not rects_cover(rects, G.MMIN, G.MMAX, G.MMIN, G.MMAX):
                return False
    return True


def fprime_cover(pboxes):
    """closed boxes cover F' = {LAM <= x <= y, x + y <= V}?  Slabs [a,b] of x between breakpoints in [LAM, V/2]:
    F' meets the slab in points with y in [x, V-x] subset [a, V-a]; boxes spanning the slab must cover [a, V-a]."""
    X0, X1 = G.LAM, G.V / 2
    xs = sorted({X0, X1} | {b[0] for b in pboxes if X0 < b[0] < X1} | {b[1] for b in pboxes if X0 < b[1] < X1})
    for a, b in zip(xs, xs[1:]):
        ivs = [(p[2], p[3]) for p in pboxes if p[0] <= a and b <= p[1]]
        if not covers_interval(ivs, a, G.V - a):
            return False, (a, b)
    return True, None


def cover_main(paths):
    assert (2 * Fr(1843, 5000)) ** 2 <= 1 - G.gam ** 2          # Lemma SL constant
    assert G.RR ** 2 + 2 * G.RR < 1 and G.width(G.RR) < G.W0     # Lemma RC: R < sqrt2-1, w(R) < W0
    assert G.MMAX ** 2 + 2 * G.MMAX > 1                          # MMAX > tan(pi/8)
    pboxes = []; njobs = 0; kinds = {}
    for path in paths:
        for line in gzip.open(path, "rt"):
            if not line.strip():
                continue
            rec = json.loads(line)
            x0, x1, y0, y1 = (Fr(v) for v in rec["pbox"])
            rho = Fr(rec["rho"])
            if not (x0 < x1 and y0 < y1 and 0 < rho < Fr(1, 2)):
                raise Bad("p-box/rho")
            if (Fr(1, 2) - rho) ** 2 < ((x1 - x0) / 2) ** 2 + ((y1 - y0) / 2) ** 2:
                raise Bad("radius condition")
            P = ((x0 + x1) / 2, (y0 + y1) / 2)
            jobs = []
            for cert in rec["certs"]:
                h = cert["job"]
                if (Fr(h["P"][0]), Fr(h["P"][1])) != P or Fr(h["rho"]) != rho:
                    raise Bad("header P/rho")
                cells, ts, tilts, mode = parse_header(h)
                njobs += 1
                if tilts is None or len(ts) == 0:
                    jobs.append(("all", None)); kinds["all"] = kinds.get("all", 0) + 1
                elif len(ts) == 1:
                    tb = tilts[ts[0]]
                    jobs.append((ts[0], (tb.sg, tb.m0, tb.m1))); kinds[ts[0]] = kinds.get(ts[0], 0) + 1
                else:
                    raise Bad("pair-tilt job (not expected)")
            if not tilt_cover(jobs):
                raise Bad("tilt coverage fails at p-box %s" % rec["pbox"])
            pboxes.append((x0, x1, y0, y1))
    ok, where = fprime_cover(pboxes)
    print("p-boxes %d, jobs %d, kinds %s" % (len(pboxes), njobs, sorted((str(k), v) for k, v in kinds.items())))
    if not ok:
        print("F' NOT COVERED near x in", [float(v) for v in where])
        raise SystemExit("XA COVER FAIL")
    print("F' covered; every p-box radius condition and tilt coverage (4 sign pairs) holds")
    print("XA COVER PASS")


def trees_main(out, path, start=0, end=None):
    """one JSON line per checked JOB (file, idx, job); resumable: jobs already recorded ok are skipped."""
    done = set()
    if os.path.exists(out):
        for line in open(out):
            r = json.loads(line)
            if r.get("ok"):
                done.add((r["idx"], r["job"]))
    with gzip.open(path, "rt") as fh:
        for idx, line in enumerate(fh):
            if idx < start or (end is not None and idx >= end):
                continue
            rec = None
            nj = None
            if nj is None:
                rec = json.loads(line)
                nj = len(rec["certs"])
            if all((idx, j) in done for j in range(nj)):
                continue
            x0, x1, y0, y1 = (Fr(v) for v in rec["pbox"])
            P = ((x0 + x1) / 2, (y0 + y1) / 2); rho = Fr(rec["rho"])
            for j, cert in enumerate(rec["certs"]):
                if (idx, j) in done:
                    continue
                t = time.time()
                try:
                    h = cert["job"]
                    if (Fr(h["P"][0]), Fr(h["P"][1])) != P or Fr(h["rho"]) != rho:
                        raise Bad("header P/rho differ from the p-box")
                    J = JobCheck(h)
                    J.run(cert["tree"])
                    res = {"idx": idx, "job": j, "nj": nj, "farkas": J.nf, "dead": J.nd, "empty": J.ne, "ok": True,
                           "sec": round(time.time() - t, 2)}
                except Bad as e:
                    res = {"idx": idx, "job": j, "nj": nj, "ok": False, "err": str(e)}
                    print("FAIL", path, json.dumps(res), flush=True)
                with open(out, "a") as fo:
                    fo.write(json.dumps(res) + "\n")


def summary_main(pairs):
    """pairs: CERTFILE=OUTFILE ...  checks that every job of every record of CERTFILE has an ok line in OUTFILE."""
    tot = {"rec": 0, "jobs": 0, "farkas": 0, "dead": 0, "empty": 0}; missing = 0; bad = 0
    for pr in pairs:
        cf, of = pr.split("=")
        got = {}
        if os.path.exists(of):
            for line in open(of):
                r = json.loads(line)
                if not r["ok"]:
                    bad += 1; print("FAIL", cf, r); continue
                got[(r["idx"], r["job"])] = r
        with gzip.open(cf, "rt") as fh:
            for idx, line in enumerate(fh):
                nj = len(json.loads(line)["certs"])
                tot["rec"] += 1
                for j in range(nj):
                    r = got.get((idx, j))
                    if r is None:
                        missing += 1; continue
                    tot["jobs"] += 1
                    for k in ("farkas", "dead", "empty"):
                        tot[k] += r[k]
    print(tot, "missing jobs", missing, "failures", bad)
    if missing == 0 and bad == 0:
        print("XA TREES PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "trees":
        st = int(a[3]) if len(a) > 3 else 0
        en = int(a[4]) if len(a) > 4 else None
        trees_main(a[1], a[2], st, en)
    elif a[0] == "cover":
        try:
            cover_main(a[1:])
        except Bad as e:
            raise SystemExit("XA COVER FAIL: %s" % e)
    elif a[0] == "summary":
        summary_main(a[1:])
