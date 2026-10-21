"""c14x_tile.py -- producer: branch-and-bound over disjunctions with exact Farkas
leaves, and adaptive tilt-box tiling, for the typed relaxation R14 ^ X14.

Floats are used ONLY inside the simplex (flt_lp.solve) that proposes Farkas
multipliers; every leaf is re-checked exactly here (c14x_geom.farkas_exact) and
again, independently, by c14x_verify.py.

Certificate tree node (JSON):
  {"e": 1}                                  variable box Z empty (bounds contradict)
  {"f": [[rowname, "p/q"], ...]}            exact Farkas leaf
  {"b": disjname, "c": {optname: node}}     branch over ALL options of a disjunction
"""
import json
import os
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c14x_common import V                              # noqa: E402
from c14x_geom import Problem, Tilt, farkas_exact, MMAX, MMIN   # noqa: E402
from flt_lp import solve                                # noqa: E402

TOL = 1e-9
ZDEPTH = 1
COUPLED = False
ABORT_FEASIBLE = False
DEADLINE = None
# [shard const-0 change] optional split weights, see tile(); None = producer behaviour
SPLIT_W = [F(x) for x in os.environ["C14X_SPLIT_WEIGHTS"].split(",")] if os.environ.get("C14X_SPLIT_WEIGHTS") else None


def load_structures():
    with open(os.path.join(HERE, "w14_struct.json")) as fh:
        data = json.load(fh)
    out = []
    for st in data["structures"]:
        cx = [(F(c["lo"]), F(c["hi"]), c["hole_bands_met"]) for c in st["x"]["components"] if not c["dead"]]
        cy = [(F(c["lo"]), F(c["hi"]), c["hole_bands_met"]) for c in st["y"]["components"] if not c["dead"]]
        S = F(3937, 4000)
        cores = {}
        for key in st["x"]["bounds"]:
            pm, pp = (F(v) for v in st["x"]["bounds"][key])
            qm, qp = (F(v) for v in st["y"]["bounds"][key])
            cores[key] = (pm + S / 2, pp + S / 2, qm + S / 2, qp + S / 2)
        out.append({"holes": st["holes"], "cx": cx, "cy": cy, "cores": cores})
    return out


def load_patterns():
    """moving-hole patterns (w14_patterns.json) in the same format as load_structures."""
    with open(os.path.join(HERE, "w14_patterns.json")) as fh:
        data = json.load(fh)
    out = []
    for p in data:
        cx = [(F(a), F(b), bands) for a, b, bands in p["cx"]]
        cy = [(F(a), F(b), bands) for a, b, bands in p["cy"]]
        cores = {k: tuple(F(v) for v in box) for k, box in p["cores"].items()}
        out.append({"holes": [p["chains"], p["fixed_holes"]], "cx": cx, "cy": cy, "cores": cores})
    return out


def lin(row, n):
    coef, rho = row
    a = [0.0] * n
    extra = F(0)
    for j, c in coef.items():
        mid = (c.lo + c.hi) / 2
        a[j] = float(mid)
        extra += (c.hi - c.lo) / 2 * HWF[j]
    return (a, float(rho.hi + extra))


HWF = None


def bnb(P, max_nodes=4000, zdepth_max=6, mk=None, stop_at_feasible=False):
    """Branch and bound with exact Farkas leaves.  Disjunctions are identified by
    NAME (the TC relevance filter depends on the variable box).  When the
    linearised relaxation is feasible at a node, the variable box Z is bisected
    (spatial branch 'z', always a valid case split) up to zdepth_max times on a
    path; mk(zsplits) rebuilds the Problem for a restricted box.
    Returns (status, tree, nodes); status 'cert' or 'open'."""
    global HWF
    nodes = [0]
    found = [False]
    cache = {}

    def prep(Pp):
        # cache ON the Problem object (an id()-keyed dict could return stale data
        # after garbage collection reuses an id -- this bug was caught by the
        # independent verifier and is fixed here)
        if getattr(Pp, "_prep", None) is not None:
            return Pp._prep
        n = Pp.n
        boxrows = []
        for j in range(n):
            e = [0.0] * n
            e[j] = 1.0
            boxrows.append((e, float(Pp.hw[j])))
            e = [0.0] * n
            e[j] = -1.0
            boxrows.append((e, float(Pp.hw[j])))
        global HWF
        HWF = Pp.hw
        L = {}
        names = []
        dead = {}
        for name, opts in Pp.disj:
            L[name] = [(on, [(rn, r, lin(r, n)) for rn, r in rows]) for on, rows in opts]
            names.append(name)
            # options that are infeasible over the whole variable box by a single row
            # (exact one-row Farkas certificate): they become leaves without an LP
            for on, rows in opts:
                for rn, r in rows:
                    ra, rb = lin(r, n)
                    if -sum(abs(a) * float(h) for a, h in zip(ra, Pp.hw)) - rb > 1e-12:
                        if farkas_exact([(r, F(1))], Pp.hw) > 0:
                            dead[(name, on)] = rn
                            break
        Lb = [(rn, r, lin(r, n)) for rn, r in getattr(Pp, "base", [])]
        Pp._prep = (boxrows, L, names, dead, Lb)
        return Pp._prep

    def rec(Pp, zs, chosen, zdepth):
        """chosen: list of (disjunction name, option name)."""
        nodes[0] += 1
        if nodes[0] > max_nodes:
            return None
        if Pp.empty:
            return {"e": 1}
        boxrows, L, names, dead, Lb = prep(Pp)
        n = Pp.n
        active = []
        for dn, on in chosen:
            if dn not in L:
                continue                      # disjunction filtered out in this box: its choice is simply unused
            for oname, rows in L[dn]:
                if oname == on:
                    active += rows
        val, z, y, active = solve_compressed(Pp, active, Lb, boxrows, full=False)
        if val is None:
            return None
        if val > TOL:
            ys = y[:len(active)]
            cand = []
            for (rn, r, _), yy in zip(active, ys):
                if yy > 1e-12:
                    cand.append((rn, r, F(yy).limit_denominator(10 ** 12)))
            marg = farkas_exact([(r, q) for rn, r, q in cand], Pp.hw)
            if marg > 0:
                return {"f": [[rn, str(q)] for rn, r, q in cand]}
            # numerical failure: fall through to a spatial split if allowed
            if zdepth >= zdepth_max or mk is None:
                return None
            wi = None
        else:
            fixed = set(dn for dn, on in chosen)
            best, wi = None, None
            for dn in names:
                if dn in fixed:
                    continue
                v = min(max(sum(ai * zi for ai, zi in zip(x[2][0], z)) - x[2][1] for x in rows_) for on, rows_ in L[dn])
                if v <= TOL:
                    continue
                viable = sum(1 for on, rows_ in L[dn] if (dn, on) not in dead)
                key_ = (viable, -v)
                if best is None or key_ < best:
                    best, wi = key_, dn
            if wi is None and Lb:
                # all options satisfied at z with untouched core variables at their centres:
                # confirm with the full LP (all variables, all base rows)
                val2, z2, y2, act2 = solve_compressed(Pp, active, Lb, boxrows, full=True)
                if val2 is not None and val2 > TOL:
                    ys = y2[:len(act2)]
                    cand = []
                    for (rn, r, _), yy in zip(act2, ys):
                        if yy > 1e-12:
                            cand.append((rn, r, F(yy).limit_denominator(10 ** 12)))
                    marg = farkas_exact([(r, q) for rn, r, q in cand], Pp.hw)
                    if marg > 0:
                        return {"f": [[rn, str(q)] for rn, r, q in cand]}
            if wi is not None:
                ch = {}
                for on, rows_ in L[wi]:
                    if (wi, on) in dead:
                        ch[on] = {"f": [[dead[(wi, on)], "1"]]}
                        continue
                    sub = rec(Pp, zs, chosen + [(wi, on)], zdepth)
                    if sub is None:
                        return None
                    ch[on] = sub
                return {"b": wi, "c": ch}
        # linearised relaxation feasible (or numerical trouble): spatial split of Z
        if val <= TOL:
            found[0] = True
            if stop_at_feasible:
                return None
        if zdepth >= zdepth_max or mk is None:
            return None
        j = max(range(n), key=lambda k: Pp.hw[k])
        mid = (Pp.Zlo[j] + Pp.Zhi[j]) / 2
        out = {"z": [j, str(mid)]}
        for side in ("lo", "hi"):
            zs2 = zs + [(j, mid, side)]
            P2 = mk(zs2)
            sub = rec(P2, zs2, chosen, zdepth + 1)
            if sub is None:
                return None
            out[side] = sub
        return out

    tree = rec(P, [], [], 0)
    if tree is not None:
        return "cert", tree, nodes[0]
    return ("feasible" if found[0] else "open"), None, nodes[0]


def solve_compressed(Pp, active, Lb, boxrows, full=False):
    """LP over the variables touched by the active rows (T variables always), with the
    base rows whose variables are all touched (all base rows and variables if full).
    Returns (val, z_full, y, active_rows_used) with y aligned to active_rows_used."""
    n = Pp.n
    if full:
        used = list(range(n))
        rows_all = list(active) + list(Lb)
    else:
        touched = set(range(2 * Pp.N))
        for rn, r, lr in active:
            touched |= set(r[0].keys())
        rows_all = list(active) + [b for b in Lb if set(b[1][0].keys()) <= touched]
        used = sorted(touched)
    pos = {v: q for q, v in enumerate(used)}
    rows = []
    for rn, r, (a, b) in rows_all:
        rows.append(([a[v] for v in used], b))
    for v in used:
        e = [0.0] * len(used)
        e[pos[v]] = 1.0
        rows.append((e, float(Pp.hw[v])))
        e = [0.0] * len(used)
        e[pos[v]] = -1.0
        rows.append((e, float(Pp.hw[v])))
    res = solve(rows, len(used))
    if res is None:
        return None, None, None, rows_all
    val, zc, y = res
    z = [0.0] * n
    for v in used:
        z[v] = zc[pos[v]]
    return val, z, y, rows_all


def make_problem(st, regions, boxes, zsplits=()):
    tilts = [Tilt(m0, m1, sg) for (m0, m1, sg) in boxes]
    cores = st["cores"]
    # [c14-orbit20 change] Lemma W+ tightened core boxes when C14X_STRONG contains 'wl'
    import o20_strong
    if COUPLED and "wl" in o20_strong.STRONG:
        key = tuple(tuple(h) for h in st["holes"])
        if key not in _WL:
            _WL[key] = o20_strong.core_centre_boxes([tuple(h) for h in st["holes"]])
        cores = _WL[key]
    return Problem(st["cx"], st["cy"], cores, regions, tilts, zsplits, coupled=COUPLED)


_WL = {}


def solve_box(st, regions, boxes, max_nodes, zdepth_max, stop_at_feasible=False):
    P = make_problem(st, regions, boxes)
    mk = lambda zs: make_problem(st, regions, boxes, zs)
    return bnb(P, max_nodes, zdepth_max, mk, stop_at_feasible)


def center_feasible(st, regions, signs, box, max_nodes):
    """LP-relaxation test at the centre tilt of the box (point box).  'feasible'
    means the linearised relaxation has a point satisfying one option of every
    disjunction there (discovery only)."""
    mids = [((b[0] + b[1]) / 2) for b in box]
    status, tree, nn = solve_box(st, regions, [(m, m, signs[i]) for i, m in enumerate(mids)], max_nodes, 0,
                                 stop_at_feasible=True)
    return status == "feasible"


def tile(st, regions, signs, init=4, depth=6, lo=MMIN, hi=MMAX, max_nodes=4000, log=None,
         stop_feasible=True, init_boxes=None):
    """adaptive tiling of the N-dimensional m-box [lo,hi]^N for fixed regions and signs.
    Returns (certs, open_boxes): certs = list of (boxes, tree); open boxes carry a
    flag 'F' when the centre tilt is LP-feasible (then the box is not refined)."""
    N = len(regions)
    certs, opens = [], []
    abort = [False]
    step = (hi - lo) / init
    grid = [[(lo + k * step, lo + (k + 1) * step) for k in range(init)]] * N

    def rec(box, d):
        # cheap discovery test first: an LP-feasible centre tilt means the box cannot close
        if DEADLINE is not None and time.time() > DEADLINE:
            opens.append([[str(b[0]), str(b[1])] for b in box] + ["T"])      # time limit: not examined
            return
        if abort[0]:
            opens.append([[str(b[0]), str(b[1])] for b in box] + ["A"])     # aborted, not examined
            return
        if stop_feasible and center_feasible(st, regions, signs, box, 3000):
            opens.append([[str(b[0]), str(b[1])] for b in box] + ["F"])
            if ABORT_FEASIBLE:
                abort[0] = True          # the job can no longer be complete: skip the rest
            return
        status, tree, nn = solve_box(st, regions, [(b[0], b[1], signs[i]) for i, b in enumerate(box)],
                                     max_nodes, ZDEPTH)
        if status == "cert":
            certs.append(([[str(b[0]), str(b[1])] for b in box], tree))
            return
        if d >= depth:
            opens.append([[str(b[0]), str(b[1])] for b in box])
            return
        # split the widest dimension
        # [shard const-0 change] optional per-dimension weights (env C14X_SPLIT_WEIGHTS,
        # e.g. "1,32"): split the dimension maximising weight*width (ties: lowest index).
        # Any bisection sequence is accepted by the verifier's covers(); default unchanged.
        if SPLIT_W is not None:
            wi = max(range(N), key=lambda i: (box[i][1] - box[i][0]) * SPLIT_W[i])
        else:
            wi = max(range(N), key=lambda i: box[i][1] - box[i][0])
        a, b = box[wi]
        mid = (a + b) / 2
        for part in ((a, mid), (mid, b)):
            nb = list(box)
            nb[wi] = part
            rec(nb, d + 1)

    import itertools
    if init_boxes is not None:
        for b in init_boxes:
            rec([(F(x[0]), F(x[1])) for x in b], 0)
        return certs, opens
    for cell in itertools.product(*[range(init)] * N):
        rec([grid[i][cell[i]] for i in range(N)], 0)
    return certs, opens


if __name__ == "__main__":
    import time
    sts = load_structures()
    si = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    st = sts[si]
    print(st["holes"], "x comps", [(float(a), float(b)) for a, b in st["cx"]], "y comps", [(float(a), float(b)) for a, b in st["cy"]])
    for ix in range(len(st["cx"])):
        for iy in range(len(st["cy"])):
            for sg in (1, -1):
                t0 = time.time()
                certs, opens = tile(st, [(ix, iy)], [sg], init=8, depth=5)
                print("single", (ix, iy), sg, "certs", len(certs), "open", len(opens),
                      [(round(float(F(b[0][0])), 4), round(float(F(b[0][1])), 4)) for b in opens][:6], round(time.time() - t0, 1), "s")
