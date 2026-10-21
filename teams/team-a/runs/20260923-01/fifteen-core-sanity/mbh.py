"""Monotonic basin hopping (floats, DISCOVERY / HEURISTIC) over ACTUAL packings.

Usage: /opt/homebrew/bin/python3 mbh.py <out.jsonl> <ncore> <nchains> <iters> [nproc] [init]
  ncore = 15: class search (squares 0..14 |theta| <= 1/64); ncore = 0: unconstrained control.
  init  = random | grid | e1 (E1 start, control only)
Each chain: start -> local min (sq.minimize_L) -> repeat {perturb, local min,
accept if feasible (E at L*(1+1e-6) < 1e-20) and L decreased}.  One JSON line per
chain with its best (L, x) and the L trajectory of accepted moves.
Deterministic given arguments (seeds derived from chain index).
"""
import json, math, os, random, sys, time
from multiprocessing import Pool
import sq
import run_class as RC

ROOT = RC.ROOT


def local(x, L0, nc):
    x, L = sq.minimize_L(x, L0, nc, mus=(1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8), maxit=2500)
    Lf = L * (1 + 1e-6)
    xf, Ef = sq.feasibilize(x, Lf, nc, maxit=3000)
    return xf, Lf, Ef


def perturb(x, L, nc, rnd):
    x = list(x)
    kind = rnd.choice(["relocate", "relocate", "jiggle", "swap", "relocate2", "rotfree"])
    def rand_angle(k):
        if k < nc:
            return rnd.uniform(-1.5, 1.5)
        return rnd.uniform(0, math.pi / 2)
    if kind in ("relocate", "relocate2"):
        for _ in range(1 if kind == "relocate" else 2):
            k = rnd.randrange(17)
            x[3 * k] = rnd.uniform(0.5, L - 0.5)
            x[3 * k + 1] = rnd.uniform(0.5, L - 0.5)
            x[3 * k + 2] = rand_angle(k)
    elif kind == "jiggle":
        s = rnd.choice([0.03, 0.08, 0.15])
        for k in range(17):
            x[3 * k] += rnd.gauss(0, s)
            x[3 * k + 1] += rnd.gauss(0, s)
    elif kind == "swap":
        i, j = rnd.sample(range(17), 2)
        x[3 * i], x[3 * j] = x[3 * j], x[3 * i]
        x[3 * i + 1], x[3 * j + 1] = x[3 * j + 1], x[3 * i + 1]
    else:  # rotfree: re-draw angles of the non-core squares (or 2 random ones if nc=0)
        ks = list(range(nc, 17)) if nc > 0 else rnd.sample(range(17), 2)
        for k in ks:
            x[3 * k + 2] = rand_angle(k)
    return x, kind


def chain(args):
    out, nc, ci, iters, init = args
    rnd = random.Random(424242 + 7919 * ci + 13 * nc)
    t0 = time.time()
    if init == "e1":
        d = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
        x = []
        for s in d["squares"]:
            x += [float(s["x"]) + rnd.gauss(0, 0.1), float(s["y"]) + rnd.gauss(0, 0.1), float(s["theta"])]
        L0 = float(d["L"]) + 0.2
    elif init == "grid":
        miss = (rnd.randrange(4), rnd.randrange(4))
        x, L0 = RC.grid_start(miss, rnd.uniform(0, 45), rnd.uniform(-45, 45), rnd.randrange(10 ** 9))
        if nc == 0:
            for k in range(15):
                x[3 * k + 2] = 0.0
    else:
        x, L0 = RC.random_start(rnd.randrange(10 ** 9))
        if nc == 0:
            for k in range(17):
                x[3 * k + 2] = rnd.uniform(0, math.pi / 2)
    x, L, E = local(x, L0, nc)
    tries = 0
    while E >= 1e-20 and tries < 3:
        L *= 1.01
        x, E = sq.feasibilize([v * 1.01 if k % 3 != 2 else v for k, v in enumerate(x)], L, nc)
        tries += 1
    best = (L, x, E)
    traj = [round(L, 7)]
    kinds = {}
    for it in range(iters):
        xp, kind = perturb(best[1], best[0], nc, rnd)
        xn, Ln, En = local(xp, best[0] + 0.05, nc)
        if En < 1e-20 and Ln < best[0] - 1e-7:
            best = (Ln, xn, En)
            traj.append(round(Ln, 7))
            kinds[kind] = kinds.get(kind, 0) + 1
    th = sq.angles(best[1], nc)
    tilts = sorted(round(math.degrees(min(abs(t) % (math.pi / 2), math.pi / 2 - abs(t) % (math.pi / 2))), 3) for t in th)
    return {"chain": ci, "ncore": nc, "init": init, "L_feas": best[0], "E_feas": best[2],
            "traj": traj, "accepted_kinds": kinds, "unsigned_tilts_deg": tilts,
            "free_tilt_deg": RC.free_deg(best[1]), "tag": "mbh:%s:nc%d:c%d" % (init, nc, ci),
            "sec": round(time.time() - t0, 1), "x": [round(v, 15) for v in best[1]]}


if __name__ == "__main__":
    out, nc, nch, iters = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    npr = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    init = sys.argv[6] if len(sys.argv) > 6 else "random"
    done = set()
    if os.path.exists(out):
        for l in open(out):
            done.add(json.loads(l)["chain"])
    tasks = [(out, nc, ci, iters, init) for ci in range(nch) if ci not in done]
    with Pool(npr) as P, open(out, "a") as fh:
        for r in P.imap_unordered(chain, tasks):
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            print(r["tag"], r["L_feas"], r["sec"], flush=True)
