"""kc_replay.py -- exact replay of COUPLED C14 certificates with kernel A (xa_lib.py, byte-identical)
plus my coupled extension (kc_coupled.py).  Own driver; imports nothing from any producer.

Usage (from this directory, /opt/homebrew/bin/python3):
  python3 kc_replay.py CERTS_DIR OUT_TAG [PROCS] [--jobs job1,job2,...]
    CERTS_DIR : a certs/ directory holding *_summary.json and *.jsonl.gz
    OUT_TAG   : results go to kc_out/OUT_TAG/{singles,msingles,coupled}.jsonl (resumable)
Steps:
  1. For every structure used by a coupled job, re-check the needed SINGLE jobs with kernel A
     (decoupled, unchanged) and rebuild the F-domains (open boxes) myself: the certified leaves
     and the listed open boxes must partition [MMIN, MMAX] exactly.
  2. For every coupled job (cpairs, ctriples, mcpairs, mctriples): if the summary lists open
     boxes the job is INCOMPLETE (never usable, not checked).  Otherwise every record's tree is
     checked by kc_coupled.check_tree_c; the initial boxes must equal the product of MY F-domains;
     the leaves must be pairwise interior-disjoint in all N dimensions, each inside exactly one
     initial box, with volumes adding up exactly.  Verdict PASS / FAIL (with record index, box,
     branch path and message) / UNSUPPORTED (a feature outside DERIVATION.md).
"""
import gzip
import hashlib
import io
import json
import os
import sys
import time
from fractions import Fraction as Fr
import multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402
import kc_coupled as KC     # noqa: E402

_ST = {}
COUPLED_LEVELS = ("cpairs", "ctriples", "mcpairs", "mctriples")
DECOUPLED_LEVELS = ("pairs", "triples", "mpairs", "mtriples")   # only with --dc / --dm


def structs(moving):
    key = "m" if moving else "c"
    if key not in _ST:
        if moving:
            _ST[key] = [X.pattern_struct(k) for k in X.moving_patterns()]
        else:
            _ST[key] = [X.const_struct(list(r)) for r, _ in X.hole_orbits()]
    return _ST[key]


def boxkey(b):
    return tuple((Fr(x[0]), Fr(x[1])) for x in b)


def partition_1d(ivs):
    ivs = sorted(ivs)
    if not ivs or ivs[0][0] != X.MMIN or ivs[-1][1] != X.MMAX:
        return False
    for (a, b), (c, d) in zip(ivs, ivs[1:]):
        if b != c:
            return False
    return all(a < b for a, b in ivs)


def disjoint_nd(boxes):
    """True iff the closed boxes have pairwise disjoint interiors (all dimensions)."""
    ev = sorted(boxes, key=lambda b: b[0][0])
    active = []
    for b in ev:
        x0 = b[0][0]
        active = [a for a in active if a[0][1] > x0]
        for a in active:
            if all(a[k][0] < b[k][1] and b[k][0] < a[k][1] for k in range(len(b))):
                return False
        active.append(b)
    return True


def vol(b):
    r = Fr(1)
    for lo, hi in b:
        r *= hi - lo
    return r


def inside(a, B):
    return all(B[i][0] <= a[i][0] and a[i][1] <= B[i][1] for i in range(len(B)))


def norm_region(r):
    return tuple(r) if len(r) == 4 else (r[0], "*", r[1], "*")


# ------------------------------------------------------------------ singles (kernel A, decoupled)
def run_single(args):
    certs, level, js = args
    moving = level.startswith("m")
    st = structs(moving)[js["si"]]
    regions = [tuple(r) for r in js["regions"]]
    stats = {"leaves": 0, "splits": 0, "minmarg": None}
    name = js["job"]
    try:
        opens = [(Fr(o[0][0]), Fr(o[0][1])) for o in js["open"]]
        leaves = []
        path = os.path.join(certs, name + ".jsonl.gz")
        if os.path.exists(path):
            with gzip.open(path, "rt") as fh:
                for line in fh:
                    rec = json.loads(line)
                    inst = X.Inst(st, regions, rec["box"], js["signs"])
                    X.check_tree(inst, rec["tree"], frozenset(), stats)
                    leaves.append(boxkey(rec["box"])[0])
        else:
            assert js.get("boxes", 0) == 0, "certificate file missing"
        assert len(set(leaves)) == len(leaves), "duplicate leaf boxes"
        assert partition_1d(leaves + opens), "single: leaves + open boxes do not partition"
        return {"job": name, "ok": True, "si": js["si"], "region": list(norm_region(js["regions"][0])),
                "sign": js["signs"][0], "open": [[str(a), str(b)] for a, b in sorted(opens)],
                "leaves": stats["leaves"]}
    except AssertionError as e:
        return {"job": name, "ok": False, "FAIL": str(e)[:300]}


# ------------------------------------------------------------------ coupled jobs
def run_coupled(args):
    certs, level, js, fdom = args
    t0 = time.time()
    name = js["job"]
    moving = level.startswith("m")
    st = structs(moving)[js["si"]]
    regions = [tuple(r) for r in js["regions"]]
    signs = js["signs"]
    base = {"job": name, "level": level, "si": js["si"], "regions": [list(r) for r in regions],
            "signs": signs}
    if js.get("open"):
        base.update({"verdict": "INCOMPLETE", "note": "summary lists open boxes; never usable; not checked"})
        return base
    stats = KC.new_stats()
    leaves = []
    rec_i = -1
    box = None
    try:
        path = os.path.join(certs, name + ".jsonl.gz")
        if not os.path.exists(path):
            raise AssertionError("certificate file missing")
        raw = open(path, "rb").read()          # read ONCE: the hash and the check use the same bytes
        base["cert_sha256"] = hashlib.sha256(raw).hexdigest()
        base["summary_entry_sha256"] = hashlib.sha256(json.dumps(js, sort_keys=True).encode()).hexdigest()
        with io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw))) as fh:
            for rec_i, line in enumerate(fh):
                rec = json.loads(line)
                box = rec["box"]
                if len(box) != len(regions):
                    raise KC.LeafFail("box dimension != number of T squares", [])
                if level in COUPLED_LEVELS:
                    inst = KC.CInst(st, regions, box, signs)
                    KC.check_tree_c(inst, rec["tree"], frozenset(), stats)
                else:
                    # decoupled multi-square job: kernel A unchanged (its own check_tree)
                    xs = {"leaves": 0, "splits": 0, "minmarg": None}
                    try:
                        X.check_tree(X.Inst(st, regions, box, signs), rec["tree"], frozenset(), xs)
                    except AssertionError as e:
                        raise KC.LeafFail(str(e)[:200], ["(kernel A decoupled check; path not tracked)"])
                    stats["leaves"] += xs["leaves"]
                    stats["splits"] += xs["splits"]
                    if xs["minmarg"] is not None and (stats["minmarg"] is None or xs["minmarg"] < stats["minmarg"]):
                        stats["minmarg"] = xs["minmarg"]
                leaves.append(boxkey(box))
        rec_i, box = None, None
        if len(set(leaves)) != len(leaves):
            raise AssertionError("duplicate leaf boxes")
        if "init_boxes" in js:
            got = set(boxkey(b) for b in js["init_boxes"])
            if fdom is None:
                raise AssertionError("F-domain unavailable (a needed single failed or is missing)")
            prod = {()}
            for F in fdom:
                prod = {p + (b,) for p in prod for b in F}
            if got != prod:
                raise AssertionError("initial boxes differ from the product of my F-domains")
            targets = sorted(got)
        else:
            targets = [tuple((X.MMIN, X.MMAX) for _ in regions)]
        if not disjoint_nd(leaves):
            raise AssertionError("leaf boxes overlap")
        acc = {t: Fr(0) for t in targets}
        for b in leaves:
            hit = [t for t in targets if inside(b, t)]
            if len(hit) != 1:
                raise AssertionError("leaf not inside exactly one initial box")
            acc[hit[0]] += vol(b)
        for t in targets:
            if acc[t] != vol(t):
                raise AssertionError("leaves do not fill an initial box")
        base.update({"verdict": "PASS", "records": len(leaves), "leaves": stats["leaves"],
                     "empty_leaves": stats["empty"], "splits": stats["splits"],
                     "core_splits": stats["core_splits"],
                     "leaves_using_ch_lc_hc": stats["coupled_only_rows_leaves"],
                     "rowuse": stats["rowuse"], "targets": len(targets),
                     "minmarg": None if stats["minmarg"] is None else float(stats["minmarg"]),
                     "secs": round(time.time() - t0, 1)})
        return base
    except KC.Unsupported as e:
        base.update({"verdict": "UNSUPPORTED", "why": str(e)[:300], "record": rec_i})
        return base
    except KC.LeafFail as e:
        msg, pth = e.args[0], e.args[1] if len(e.args) > 1 else []
        base.update({"verdict": "FAIL", "record": rec_i, "box": box, "path": pth, "why": str(msg)[:300]})
        return base
    except AssertionError as e:
        base.update({"verdict": "FAIL", "record": rec_i, "box": box, "why": str(e)[:300]})
        return base


def load_jsonl(p):
    out = {}
    if os.path.exists(p):
        with open(p) as fh:
            for line in fh:
                r = json.loads(line)
                out[r["job"]] = r
    return out


def main():
    certs = os.path.abspath(sys.argv[1])
    tag = sys.argv[2]
    procs = int(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else 2
    procs = min(procs, 2)
    only = None
    if "--jobs" in sys.argv:
        only = set(sys.argv[sys.argv.index("--jobs") + 1].split(","))
    out = os.path.join(HERE, "kc_out", tag)
    os.makedirs(out, exist_ok=True)
    dc = set()
    dm = set()
    if "--dc" in sys.argv:
        dc = set(int(q) for q in sys.argv[sys.argv.index("--dc") + 1].split(","))
    if "--dm" in sys.argv:
        dm = set(int(q) for q in sys.argv[sys.argv.index("--dm") + 1].split(","))
    cjobs = []
    for level in COUPLED_LEVELS + DECOUPLED_LEVELS:
        sp = os.path.join(certs, level + "_summary.json")
        if not os.path.exists(sp):
            continue
        for js in json.load(open(sp)):
            if level in DECOUPLED_LEVELS:
                if js["si"] not in (dm if level.startswith("m") else dc):
                    continue
            elif only is not None and js["job"] not in only:
                continue
            cjobs.append((level, js))
    print(f"coupled jobs found: {len(cjobs)}", flush=True)
    ctx = mp.get_context("fork")
    # ---- step 1: the singles needed for F-domains (only of structures that occur)
    fd = {}
    for slevel, moving in (("singles", False), ("msingles", True)):
        need = set()
        for level, js in cjobs:
            if level.startswith("m") == moving and "init_boxes" in js and not js.get("open"):
                for r, g in zip(js["regions"], js["signs"]):
                    need.add((js["si"], norm_region(r), g))
        allsi = dm if moving else dc
        if not need and not allsi:
            continue
        sp = os.path.join(certs, slevel + "_summary.json")
        summ = json.load(open(sp))
        outp = os.path.join(out, slevel + ".jsonl")
        done = load_jsonl(outp)
        todo = []
        for js in summ:
            k = (js["si"], norm_region(js["regions"][0]), js["signs"][0])
            if (k in need or js["si"] in allsi) and js["job"] not in done:
                todo.append((certs, slevel, js))
        print(f"{slevel}: {len(need)} needed F-domains, {len(todo)} single jobs to check", flush=True)
        with ctx.Pool(procs) as pool, open(outp, "a") as fh:
            for r in pool.imap_unordered(run_single, todo):
                fh.write(json.dumps(r) + "\n")
                fh.flush()
                if not r["ok"]:
                    print("SINGLE FAIL", r["job"], r["FAIL"], flush=True)
        for r in load_jsonl(outp).values():
            if r.get("ok"):
                fd[(r["si"], tuple(r["region"]), r["sign"], moving)] = [(Fr(a), Fr(b)) for a, b in r["open"]]
    # ---- step 2: coupled jobs
    outp = os.path.join(out, "coupled.jsonl")
    done = load_jsonl(outp)
    todo = []
    for level, js in cjobs:
        if js["job"] in done:
            prev = done[js["job"]]
            # re-check a job whose certificate bytes or summary entry changed since it was verified
            fp = os.path.join(certs, js["job"] + ".jsonl.gz")
            same = True
            if "cert_sha256" in prev and os.path.exists(fp):
                same = hashlib.sha256(open(fp, "rb").read()).hexdigest() == prev["cert_sha256"]
            if "summary_entry_sha256" in prev:
                same = same and hashlib.sha256(json.dumps(js, sort_keys=True).encode()).hexdigest() == \
                    prev["summary_entry_sha256"]
            if prev.get("verdict") == "INCOMPLETE" and not js.get("open"):
                same = False
            if same:
                continue
            print("re-checking changed job", js["job"], flush=True)
        fdom = None
        if "init_boxes" in js:
            ks = [(js["si"], norm_region(r), g, level.startswith("m")) for r, g in zip(js["regions"], js["signs"])]
            if all(k in fd for k in ks):
                fdom = [fd[k] for k in ks]
        todo.append((certs, level, js, fdom))
    todo.sort(key=lambda a: -a[2].get("farkas_leaves", 0))
    print(f"coupled: {len(todo)} to check", flush=True)
    t0 = time.time()
    with ctx.Pool(procs) as pool, open(outp, "a") as fh:
        for k, r in enumerate(pool.imap_unordered(run_coupled, todo, chunksize=1)):
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            print(f"  [{k + 1}/{len(todo)}] {r['job']} {r['verdict']} "
                  f"{r.get('leaves', '')} {r.get('why', '')[:120]} {time.time() - t0:.0f}s", flush=True)
    res = load_jsonl(outp)
    cnt = {}
    for r in res.values():
        cnt[r["verdict"]] = cnt.get(r["verdict"], 0) + 1
    print("coupled verdicts:", cnt, flush=True)


if __name__ == "__main__":
    main()
