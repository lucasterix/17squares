"""xa_area_run.py -- auditor's replay of the producer's certified mu tables with the auditor's own
certificate code (xa_area.py).  The producer's JSON files are read as DATA (the claimed interval
list and claimed lower bounds); no producer code is imported.

  uniform: every interval [lo, hi] of thirteen-core/area_cert.json with its claimed mu_cert;
  edge   : every interval of thirteen-core/area_cert_w.json with the claimed 7501/10000.
Also checks: contiguity (consecutive closed intervals share endpoints), first interval starts at
1/64 rad ('delta'), last ends at 20 (uniform) / 11.18 (edge).

Replay:  /opt/homebrew/bin/python3 xa_area_run.py uniform   (writes xa_area_uniform.json)
         /opt/homebrew/bin/python3 xa_area_run.py edge      (writes xa_area_edge.json)
Parallel (multiprocessing, 6 workers); checkpoint file xa_area_<kind>_partial.json.
Expected last line: XA_AREA_RUN <kind> PASS
"""
import json
import os
import sys
import time
from fractions import Fraction as F
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, "..", "thirteen-core")
sys.path.insert(0, HERE)
from xa_area import certify  # noqa: E402


def plan(kind):
    if kind == "uniform":
        rows = json.load(open(os.path.join(PROD, "area_cert.json")))
        out = [(r["lo"], r["hi"], r["mu_cert"]) for r in rows]
        end = F(20)
    else:
        w = json.load(open(os.path.join(PROD, "area_cert_w.json")))
        assert w["PHI"] == ["13/10", "2/5", "13/10"]
        out = [(r["lo"], r["hi"], w["target"]) for r in w["results"]]
        end = F("11.18")
    assert out[0][0] == "delta"
    for (a0, b0, _), (a1, b1, _) in zip(out, out[1:]):
        assert F(b0) == F(a1), (b0, a1)
        assert F(a1) < F(b1)
    assert F(out[-1][1]) == end
    assert F(out[0][1]) > F("0.8953")      # 1/64 rad < 0.8953 deg < first right end
    return out


def job(args):
    lo, hi, tgt, kind = args
    t0 = time.time()
    r = certify(lo, hi, F(tgt), kind)
    r["sec"] = round(time.time() - t0, 1)
    return r


def main(kind):
    pl = plan(kind)
    part = os.path.join(HERE, "xa_area_%s_partial.json" % kind)
    done = {}
    if os.path.exists(part):
        for r in json.load(open(part)):
            if r.get("ok"):
                done[(r["lo"], r["hi"], r["target"])] = r
    todo = [(lo, hi, tgt, kind) for lo, hi, tgt in pl if (lo, hi, str(F(tgt))) not in done]
    results = list(done.values())
    print("intervals:", len(pl), "to do:", len(todo), flush=True)
    with Pool(6) as pool:
        for r in pool.imap_unordered(job, todo):
            results.append(r)
            json.dump(results, open(part, "w"), indent=0)
            print(r["lo"], r["hi"], r["target"], r["ok"], r["evals"], r.get("depth"), r["sec"], flush=True)
    key = {(lo, hi): i for i, (lo, hi, _) in enumerate(pl)}
    results.sort(key=lambda r: key[(r["lo"], r["hi"])])
    ok = all(r["ok"] for r in results) and len(results) == len(pl)
    for r in results:
        r.pop("sec", None)
    json.dump({"kind": kind, "intervals": len(pl), "all_ok": ok,
               "total_evals": sum(r["evals"] for r in results), "results": results},
              open(os.path.join(HERE, "xa_area_%s.json" % kind), "w"), indent=0)
    print("all_ok", ok, "total evals", sum(r["evals"] for r in results))
    assert ok
    print("XA_AREA_RUN %s PASS" % kind)


if __name__ == "__main__":
    main(sys.argv[1])
