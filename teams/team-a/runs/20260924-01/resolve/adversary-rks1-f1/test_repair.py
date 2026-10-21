"""test_repair.py -- resolver adversary-rks1-f1.  Runs the OBJECT module (c14-rev5-lemmas, 00eafc0; loaded
read-only, for information: it is the thing under review) and the REPAIRED copy in this directory on the
same mutations.  Required: the repaired module rejects every mutation of G4-1..G4-3 and accepts the
genuine demo headers; the object's behaviour is recorded to document the gap.
  H  header mutations (no kernel)          R  rk-only records / coverage on unbound headers (o20 kernel)
  L  loader attacks in fresh subprocesses  O  python -O refusal (subprocess)
  V  functional replay of DEMO_X_0101-0102_mm_rk with both kernels through the repaired module
     (skipped with --quick)
Prints a table and 'TEST REPAIR PASS' or raises SystemExit.  Writes nothing outside this directory."""
import copy
import gzip
import importlib.util
import json
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
OBJ = os.path.join(ROOT, "teams/team-a/runs/20260924-01/c14-rev5-lemmas/c14_rankcut_s1red.py")
REP = os.path.join(HERE, "c14_rankcut_s1red_repaired.py")
DEMO = os.path.join(ROOT, "teams/team-a/runs/20260924-01/c14-rev5-lemmas/demo_tiles")
PY = "/opt/homebrew/bin/python3"
ROWS, BAD = [], []


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def outcome(fn):
    try:
        r = fn()
        return "accept", str(r)[:60]
    except BaseException as e:          # noqa: BLE001  any rejection
        if isinstance(e, KeyboardInterrupt):
            raise
        return "reject", (type(e).__name__ + ": " + str(e))[:70]


def row(name, want_rep, o_obj, o_rep):
    ok = o_rep[0] == want_rep
    ROWS.append((name, o_obj[0], o_rep[0], want_rep, "OK" if ok else "FAIL", o_rep[1]))
    if not ok:
        BAD.append(name)


def read_tile(base):
    hdr = json.load(open(base + ".header.json"))
    with gzip.open(base + ".jsonl.gz", "rt") as fh:
        recs = [json.loads(x) for x in fh]
    return hdr, recs


M0 = load("rks1_f1_object", OBJ)
M1 = load("rks1_f1_repaired", REP)


def partH():
    for nm in ("DEMO_H1H1_pm_rk_ad", "DEMO_H1H1_pp_rk_ad", "DEMO_X_0101-0102_mm_rk"):
        h, _ = read_tile(os.path.join(DEMO, nm))
        row("H0 genuine header " + nm, "accept", outcome(lambda: M0.header_rank_cut(h)), outcome(lambda: M1.header_rank_cut(h)))
    h0, _ = read_tile(os.path.join(DEMO, "DEMO_X_0101-0102_mm_rk"))
    muts = []
    for lbl, holes in (("3 holes (13 cores, adversary D5)", [[1, 1], [2, 2], [0, 0]]),
                       ("1 hole (15 cores, adversary D6)", [[1, 1]]),
                       ("duplicate hole [[1,1],[1,1]] (15 cores)", [[1, 1], [1, 1]]),
                       ("off-grid hole [[1,1],[9,9]] (15 cores)", [[1, 1], [9, 9]]),
                       ("junk third hole [[1,1],[2,2],[9,9]]", [[1, 1], [2, 2], [9, 9]]),
                       ("float hole [[1.0,1],[2,2]]", [[1.0, 1], [2, 2]]),
                       ("bool hole [[true,true],[2,2]]", [[True, True], [2, 2]]),
                       ("4 holes (12 cores)", [[1, 1], [2, 2], [0, 0], [3, 3]]),
                       ("0 holes (16 cores)", [])):
        h = copy.deepcopy(h0)
        h["holes"] = holes
        muts.append(("H1 " + lbl, h))
    h = copy.deepcopy(h0)
    del h["holes"]
    muts.append(("H1 holes field missing", h))
    h = copy.deepcopy(h0)
    h["signs"] = [-1]
    muts.append(("H1 signs shorter than cells", h))
    h = copy.deepcopy(h0)
    h["rank_cut"]["depends"] = ["H16-R3 is NOT assumed here"]
    muts.append(("H2 depends = ['H16-R3 is NOT assumed here'] (adversary D2)", h))
    h = copy.deepcopy(h0)
    h["rank_cut"]["depends"] = [x for x in h["rank_cut"]["depends"] if "C14X" not in x]
    muts.append(("H2 depends omits the C14X candidate (adversary D3)", h))
    h = copy.deepcopy(h0)
    h["rank_cut"]["depends"] = [x for x in h["rank_cut"]["depends"] if "H16-R3" not in x]
    muts.append(("H2 depends without H16-R3 (adversary D1)", h))
    for cl in ("C14", "C13-exactly-four", "c14-exactly-three"):
        h = copy.deepcopy(h0)
        h["rank_cut"]["class"] = cl
        muts.append(("H3 class %r (adversary D4)" % cl, h))
    h = copy.deepcopy(h0)
    h["rank_cut"]["r"] = "54310920/1073741824"
    muts.append(("H3 r + 2^-30 (adversary D7)", h))
    h = copy.deepcopy(h0)
    h["rank_cut"]["tag"] = "H16R3-pair-rank-cut-v2"
    muts.append(("H3 wrong tag (adversary D8)", h))
    for lbl, h in muts:
        row(lbl, "reject", outcome(lambda: M0.header_rank_cut(h)), outcome(lambda: M1.header_rank_cut(h)))


def partR():
    h0, recs = read_tile(os.path.join(DEMO, "DEMO_X_0101-0102_mm_rk"))
    rk = [r for r in recs if "rk" in r][:1]
    row("R0 genuine header, rk leaf", "accept", outcome(lambda: M0.verify_tile_records("o20", h0, rk)[1]),
        outcome(lambda: M1.verify_tile_records("o20", h0, rk)[1]))
    R, MMIN, MMAX = M1.R, M1.MMIN, M1.MMAX
    wide = [((R, MMAX), (MMIN, MMAX)), ((MMIN, MMAX), (R, MMAX))]   # NOT kernel-verified: coverage logic only
    for lbl, holes in (("3 holes (13 cores)", [[1, 1], [2, 2], [0, 0]]), ("1 hole (15 cores)", [[1, 1]]),
                       ("duplicate hole", [[1, 1], [1, 1]])):
        h = copy.deepcopy(h0)
        h["holes"] = holes
        row("R1 rk leaf accepted on " + lbl, "reject", outcome(lambda: M0.verify_tile_records("o20", h, rk)[1]),
            outcome(lambda: M1.verify_tile_records("o20", h, rk)[1]))
        row("R2 cut region added to coverage on " + lbl, "reject",
            outcome(lambda: "COMPLETE" if M0.tile_coverage(h, wide) else "INCOMPLETE"),
            outcome(lambda: "COMPLETE" if M1.tile_coverage(h, wide) else "INCOMPLETE"))
    row("R3 genuine header: wide boxes + cut cover the domain", "accept",
        outcome(lambda: M0.tile_coverage(h0, wide) or (_ for _ in ()).throw(RuntimeError("incomplete"))),
        outcome(lambda: M1.tile_coverage(h0, wide) or (_ for _ in ()).throw(RuntimeError("incomplete"))))


LOADER_ATTACKS = {
    "L1 pre-imported fake module 'kc_strong' (adversary E1)": r"""
import types
fake = types.ModuleType('kc_strong')
class SInst: pass
fake.SInst = SInst
fake.check_record = lambda *a, **k: {'leaves': 1}
sys.modules['kc_strong'] = fake
""",
    "L2 pre-imported fake modules 'xa_lib' and 'kc_coupled'": r"""
import types
for n in ('xa_lib', 'kc_coupled'):
    sys.modules[n] = types.ModuleType(n)
""",
    "L3 shadow kc_strong.py earlier on sys.path, kernel dir already on sys.path": r"""
shadow = os.path.join(HERE, 'shadow')
sys.path.insert(0, shadow)
sys.path.append(os.path.join(ROOT, 'teams/team-a/runs/20260923-03/c14r2-kernelA-coupled'))
""",
}
SUB = r"""
import sys, os, importlib.util
sys.dont_write_bytecode = True
HERE = %r; ROOT = %r
%s
spec = importlib.util.spec_from_file_location('m', %r)
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
before = {n: id(sys.modules.get(n)) for n in ('kc_strong', 'kc_coupled', 'xa_lib')}
try:
    n = M.kernel_check('kc', [[1,1],[2,2]], ['0101','0202'], [1,1], [(M.MMIN, M.MMAX), (M.MMIN, M.MMAX)], ['aa','wl'], {'garbage': True})
    print('RESULT accept garbage tree, leaves =', n)
except Exception as e:
    after = {n: id(sys.modules.get(n)) for n in ('kc_strong', 'kc_coupled', 'xa_lib')}
    print('RESULT reject', type(e).__name__, 'sys.modules unchanged' if after == before else 'sys.modules CHANGED')
"""


def sub(code, flags=()):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([PY] + list(flags) + ["-c", code], capture_output=True, text=True, env=env, cwd=ROOT)
    lines = [x for x in (p.stdout + p.stderr).splitlines() if x.startswith("RESULT") or x.startswith("LOADERS")]
    return lines[-1] if lines else ("NO RESULT rc=%d %s" % (p.returncode, (p.stdout + p.stderr)[-120:]))


def partL():
    sh = os.path.join(HERE, "shadow")
    os.makedirs(sh, exist_ok=True)
    with open(os.path.join(sh, "kc_strong.py"), "w") as fh:
        fh.write("# shadow module used only by test_repair.py L3 (NOT a kernel)\n"
                 "class SInst:\n    pass\n\ndef check_record(*a, **k):\n    return {'leaves': 1}\n")
    for lbl, pre in LOADER_ATTACKS.items():
        o = sub(SUB % (HERE, ROOT, pre, OBJ))
        r = sub(SUB % (HERE, ROOT, pre, REP))
        oo = ("accept" if "accept" in o else "reject", o[7:80])
        rr = ("accept" if "accept" in r else "reject", r[7:80])
        if rr[0] == "reject" and "unchanged" not in r:
            rr = ("accept", "rejected but sys.modules was changed: " + r[7:60])
        row(lbl, "reject", oo, rr)


def partO():
    code = r"""
import sys, importlib.util
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('m', %r)
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
res = []
for fn in (M.load_o20, M.load_kc, M.load_c14x):
    try:
        fn(); res.append('loaded')
    except Exception:
        res.append('refused')
h = {'cells': ['0101', '0102'], 'signs': [-1, -1], 'holes': [[1, 1], [2, 2], [0, 0]],
     'rank_cut': {'tag': M.RANK_CUT_TAG, 'r': str(M.R), 'class': 'C14-exactly-three',
                  'depends': M.DEPENDS_RANK_CUT + M.DEPENDS_BASE}}
try:
    M.header_rank_cut(h); res.append('D5-accepted')
except Exception:
    res.append('D5-refused')
print('LOADERS', res)
"""
    r = sub(code % REP, ["-O"])
    ok = "LOADERS ['refused', 'refused', 'refused', 'D5-refused']" in r
    row("O1 python -O: repaired loaders refuse; 13-core header still refused", "reject",
        ("-", "-"), ("reject" if ok else "accept", r[:80]))


def partV():
    base = os.path.join(DEMO, "DEMO_X_0101-0102_mm_rk")
    hdr, recs = read_tile(base)
    want = {'records': 41, 'rk': 3, 'rkclip': 1, 'pieces': 1, 'ordinary': 37, 'leaves': 31211}
    for k in ("o20", "kc"):
        t = time.time()
        leaves, st = M1.verify_tile_records(k, hdr, recs)
        cov = M1.tile_coverage(hdr, leaves)
        good = (st == want) and (cov is False)
        ROWS.append(("V1 repaired module replays DEMO_X with " + k, "-", "accept" if good else "reject", "accept",
                     "OK" if good else "FAIL", "%s %s %.0fs" % (st, "COMPLETE" if cov else "INCOMPLETE", time.time() - t)))
        if not good:
            BAD.append("V1 " + k)


def main():
    partH()
    partR()
    partL()
    partO()
    if "--quick" not in sys.argv:
        partV()
    w = max(len(r[0]) for r in ROWS)
    print("%-*s  %-7s %-7s %-7s %s" % (w, "test", "object", "repair", "want", "ok"))
    for r in ROWS:
        print("%-*s  %-7s %-7s %-7s %-4s %s" % (w, r[0], r[1], r[2], r[3], r[4], r[5]))
    n_gap = sum(1 for r in ROWS if r[1] != r[3] and r[1] != "-")
    print("tests", len(ROWS), "failures of the repaired module", len(BAD), "; object differs from requirement on", n_gap)
    if BAD:
        raise SystemExit("TEST REPAIR FAIL: " + ", ".join(BAD))
    print("TEST REPAIR PASS")


if __name__ == "__main__":
    main()
