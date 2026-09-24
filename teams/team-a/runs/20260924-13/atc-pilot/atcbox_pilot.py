"""atcbox_pilot.py -- the single gated pilot (worker atc-pilot).  Predeclared configuration: PILOT_CONFIG.txt.

Covers the strip |m_i - M0| <= 1/32, m_i <= M = 41422/100000 (both squares, sign class (-,-), si12 cell 0102)
by the 15 x 15 grid of tilt boxes of side 1/256 (the last column/row clipped at M); by label exchange only the
120 boxes I_i x I_j with i <= j are processed, in rings of increasing Chebyshev distance from the witness node
(M0, M0).  STOP at the first box that cannot be refuted (max centre depth reached or per-box CPU cap).

Resumable: state in out/state.pkl (internal checkpoint, not evidence).  Each invocation stops itself after
INVOCATION_WALL seconds (between boxes) and is re-run to continue.
Usage: /opt/homebrew/bin/python3 atcbox_pilot.py      exit 0 = strip covered, 2 = STOP, 3 = checkpoint (re-run)
"""
import gzip
import json
import os
import pickle
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atcbox as ab  # noqa: E402

SIGN = -1
NINT = 15
START_DEPTH = 5
MAX_DEPTH = 18
BOX_CPU_CAP = 1200.0
TOTAL_CPU_CAP = 6300.0          # pilot lane; discovery (~150 s) and checks are accounted separately
INVOCATION_WALL = 840.0
OUT = os.path.join(HERE, "out")
CERT = os.path.join(HERE, "cert")
STATE = os.path.join(OUT, "state.pkl")
PROG = os.path.join(OUT, "progress.json")
LOG = os.path.join(OUT, "pilot.log")


def intervals():
    out = []
    for j in range(NINT):
        a = ab.STRIP_LO + Fr(j, 256)
        b = min(ab.STRIP_LO + Fr(j + 1, 256), ab.MCAP)
        assert a < b
        out.append((a, b))
    assert out[-1][1] == ab.MCAP and out[0][0] == ab.M0 - Fr(1, 32)
    return out


def dist(i):
    return 7 - i if i <= 7 else i - 8


def order():
    boxes = [(i, j) for i in range(NINT) for j in range(i, NINT)]
    boxes.sort(key=lambda b: (max(dist(b[0]), dist(b[1])), dist(b[0]) + dist(b[1]), b[0], b[1]))
    return boxes


def log(msg):
    with open(LOG, "a") as fh:
        fh.write(msg + "\n")
    print(msg, flush=True)


def encode_tree(tr):
    out = []
    stack = [(0, 0, 0)]
    while stack:
        nd = stack.pop()
        if nd in tr.ref:
            out.append(tr.ref[nd])
        elif nd in tr.kept:
            out.append(-2)
        else:
            out.append(-1)
            stack.extend(reversed(ab.Tree.children(nd)))
    return out


def write_cert(trees, results, ivs, status):
    os.makedirs(CERT, exist_ok=True)
    cert = {
        "schema": "atcbox-cert-1",
        "model": "si12 H={(0,1),(1,2)}, cell 0102 twice, signs (-,-), T-only ATC(a) on the 328 lines of "
                 "tp_point.py (R_LINES=40), typing box Z(I) with f_lb, Lemma OCT octagons, aggregate pair test",
        "status": status,
        "sign": SIGN,
        "intervals": [[str(a), str(b)] for (a, b) in ivs],
        "trees": {str(j): {"Z": [[str(v) for v in trees[j].ti.Z[0]], [str(v) for v in trees[j].ti.Z[1]]],
                           "preorder": encode_tree(trees[j])} for j in sorted(trees)},
        "refuted_boxes": [[r["i"], r["j"]] for r in results if r["verdict"] == "REFUTED"],
        "encoding": "preorder from the root box Z(I); -1 = split into children (2i+a,2j+b) for a in (0,1) for "
                    "b in (0,1), -2 = kept leaf, k >= 0 = leaf refuted by ATC(a) on line k of make_lines()",
    }
    tmp = os.path.join(CERT, "atcbox_cert.json.gz.tmp")
    with gzip.open(tmp, "wt") as fh:
        json.dump(cert, fh, separators=(",", ":"))
    os.replace(tmp, os.path.join(CERT, "atcbox_cert.json.gz"))


def main():
    os.makedirs(OUT, exist_ok=True)
    t_wall0 = time.time()
    cpu0 = time.process_time()
    ivs = intervals()
    if os.path.exists(STATE):
        with open(STATE, "rb") as fh:
            st = pickle.load(fh)
        trees, results, cpu_prev = st["trees"], st["results"], st["cpu"]
        log("resume: %d boxes done, cpu so far %.1f s" % (len(results), cpu_prev))
    else:
        trees, results, cpu_prev = {}, [], 0.0
        log("start pilot: %d intervals, %d boxes (i<=j), START_DEPTH %d MAX_DEPTH %d BOX_CPU_CAP %.0f "
            "TOTAL_CPU_CAP %.0f" % (NINT, len(order()), START_DEPTH, MAX_DEPTH, BOX_CPU_CAP, TOTAL_CPU_CAP))
    done = {(r["i"], r["j"]) for r in results}

    def cpu_total():
        return cpu_prev + time.process_time() - cpu0

    def checkpoint():
        for tr in trees.values():
            tr._bf = {}
        with open(STATE + ".tmp", "wb") as fh:
            pickle.dump({"trees": trees, "results": results, "cpu": cpu_total()}, fh)
        os.replace(STATE + ".tmp", STATE)
        with open(PROG, "w") as fh:
            json.dump({"cpu_total": cpu_total(), "results": results}, fh, indent=0)

    for (i, j) in order():
        if (i, j) in done:
            continue
        if any(r["verdict"] != "REFUTED" for r in results):
            break
        if cpu_total() >= TOTAL_CPU_CAP:
            results.append({"i": i, "j": j, "verdict": "NOT RUN", "reason": "total cpu cap"})
            break
        if time.time() - t_wall0 > INVOCATION_WALL:
            checkpoint()
            write_cert(trees, results, ivs, "partial")
            log("checkpoint after %d boxes, cpu %.1f s; re-run to continue" % (len(results), cpu_total()))
            return 3
        c_box0 = time.process_time()
        for k in (i, j):
            if k not in trees:
                trees[k] = ab.Tree(ab.TI(ivs[k][0], ivs[k][1], SIGN), START_DEPTH)
        cap = min(BOX_CPU_CAP, TOTAL_CPU_CAP - cpu_total())
        res = ab.refine_pair(trees[i], trees[j], MAX_DEPTH, deadline=time.process_time() + cap)
        rec = {"i": i, "j": j, "I": [str(ivs[i][0]), str(ivs[i][1])], "J": [str(ivs[j][0]), str(ivs[j][1])],
               "verdict": res[0], "rounds": res[1], "cpu": round(time.process_time() - c_box0, 2),
               "kept": [len(trees[i].kept), len(trees[j].kept)],
               "maxdepth": [max(n[0] for n in trees[i].kept) if trees[i].kept else None,
                            max(n[0] for n in trees[j].kept) if trees[j].kept else None]}
        if res[0] != "REFUTED":
            info = res[2]
            rec["info"] = {k: (v if k != 'deepA' and k != 'deepB' else [list(x) for x in v]) for k, v in info.items()} \
                if isinstance(info, dict) else str(info)
        results.append(rec)
        log("box (%2d,%2d) ring %d: %s rounds %d cpu %.1f kept %s maxdepth %s  [total cpu %.0f]" % (
            i, j, max(dist(i), dist(j)), res[0], res[1], rec["cpu"], rec["kept"], rec["maxdepth"], cpu_total()))
        if res[0] != "REFUTED":
            checkpoint()
            write_cert(trees, results, ivs, "stopped")
            log("STOP: box (%d,%d) = [%s,%s] x [%s,%s] not refuted: %s" % (
                i, j, ivs[i][0], ivs[i][1], ivs[j][0], ivs[j][1], rec.get("info")))
            return 2
    checkpoint()
    stopped = any(r["verdict"] != "REFUTED" for r in results)
    write_cert(trees, results, ivs, "stopped" if stopped else "complete")
    log("%s: %d boxes processed, cpu %.1f s" % ("STOP" if stopped else "STRIP COVERED", len(results), cpu_total()))
    return 2 if stopped else 0


if __name__ == "__main__":
    sys.exit(main())
