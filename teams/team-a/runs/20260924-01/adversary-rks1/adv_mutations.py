"""adv_mutations.py -- adversary-rks1: mutation attack on the PRODUCER's integration module
c14-rev5-lemmas/c14_rankcut_s1red.py (the object under audit; loaded read-only by path with bytecode
writing disabled; its files are never modified).  Running the object is the audit itself; nothing here
is used as evidence for any mathematical statement of mine.

Each test states the mutation, the expected verdict and the observed one.
  A  rank-cut leaf records ('rk'):   inside the wide-wide box / boundary / triple E'_3 / single job
  B  'ad' branches:                   wrong sign names, dominated names, impossible names, other pair,
                                      node-level sign check after z-splits (o20 host kernel)
  C  clipped roots ('rkclip'):        piece dropped / swapped / shifted; clip-mode F-domain cover minus a piece
  D  header fields:                   H16-R3 absent / only as a substring of a negation / class not C14 /
                                      class C14 declared on a 3-hole (13-core) structure
  E  kernel pinning:                  a pre-imported module named kc_strong (subprocess)
  F  python -O:                       loaders refuse; rk-only tiles (subprocess)
Prints a table and 'ADV MUTATIONS DONE' (the verdicts, not a pass/fail of the object, are the result).
"""
import copy
import gzip
import importlib.util
import itertools
import json
import os
import subprocess
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
OBJ = os.path.join(ROOT, "teams/team-a/runs/20260924-01/c14-rev5-lemmas")
PY = "/opt/homebrew/bin/python3"


def load_obj():
    spec = importlib.util.spec_from_file_location("rks1_object_module", os.path.join(OBJ, "c14_rankcut_s1red.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = load_obj()
R, MMIN, MMAX, TAG = M.R, M.MMIN, M.MMAX, M.RANK_CUT_TAG
ROWS = []


def run(name, expect, fn):
    """expect: 'reject' or 'accept'."""
    try:
        out = fn()
        got = "accept"
        info = str(out)[:70]
    except Exception as e:      # noqa: BLE001 -- any rejection
        got = "reject"
        info = (type(e).__name__ + ": " + str(e))[:90]
    ok = (got == expect)
    ROWS.append((name, expect, got, "OK" if ok else "UNEXPECTED", info))
    return got


def cover_or_raise(ok):
    if ok:
        return "covered"
    raise RuntimeError("not covered")


def read_tile(base):
    hdr = json.load(open(base + ".header.json"))
    with gzip.open(base + ".jsonl.gz", "rt") as fh:
        recs = [json.loads(line) for line in fh]
    return hdr, recs


def fs(x):
    return str(F(x))


# ------------------------------------------------------------------ A: rank-cut leaves
def testsA(hdr):
    tiny = F(1, 2 ** 60)
    rec = lambda box: {"box": [[fs(a), fs(b)] for a, b in box], "rk": TAG}   # noqa: E731
    run("A1 rk leaf inside wide-wide box [r,M]^2", "reject",
        lambda: M.verify_tile_records("o20", hdr, [rec([(R, F(1, 8)), (R, F(1, 8))])]))
    run("A2 rk leaf [1/8,1/4]^2 (both wide)", "reject",
        lambda: M.verify_tile_records("o20", hdr, [rec([(F(1, 8), F(1, 4)), (F(1, 8), F(1, 4))])]))
    run("A3 rk leaf closed corner [MMIN,r]^2", "accept",
        lambda: M.verify_tile_records("o20", hdr, [rec([(MMIN, R), (MMIN, R)])])[1])
    run("A4 rk leaf [MMIN,r]x[MMIN,r+2^-60]", "reject",
        lambda: M.verify_tile_records("o20", hdr, [rec([(MMIN, R), (MMIN, R + tiny)])]))
    run("A5 rk leaf straddling [MMIN,1/8]^2", "reject",
        lambda: M.verify_tile_records("o20", hdr, [rec([(MMIN, F(1, 8)), (MMIN, F(1, 8))])]))
    h3 = copy.deepcopy(hdr)
    h3["cells"] = ["0101", "0102", "0202"]
    h3["signs"] = [-1, -1, -1]
    run("A6 triple rk [MMIN,r]^2 x [MMIN,M] (E'_3)", "accept",
        lambda: M.verify_tile_records("o20", h3, [rec([(MMIN, R), (MMIN, R), (MMIN, MMAX)])])[1])
    run("A7 triple rk [MMIN,r]x[MMIN,M]x[MMIN,r] (E'_3, coords 0,2)", "accept",
        lambda: M.verify_tile_records("o20", h3, [rec([(MMIN, R), (MMIN, MMAX), (MMIN, R)])])[1])
    run("A8 triple rk with only one small coordinate", "reject",
        lambda: M.verify_tile_records("o20", h3, [rec([(MMIN, R), (R, MMAX), (R, MMAX)])]))
    h1 = copy.deepcopy(hdr)
    h1["cells"] = ["0101"]
    h1["signs"] = [-1]
    run("A9 rk leaf in a single job (N=1)", "reject",
        lambda: M.verify_tile_records("o20", h1, [rec([(MMIN, R)])]))
    run("A10 rk leaf of dimension 3 in a pair job", "reject",
        lambda: M.verify_tile_records("o20", hdr, [rec([(MMIN, R), (MMIN, R), (MMIN, R)])]))
    run("A11 rk leaf below the tilt domain [0,r]^2", "reject",
        lambda: M.verify_tile_records("o20", hdr, [rec([(F(0), R), (F(0), R)])]))
    # coverage: a job with only the cut region declared is not complete
    run("A12 coverage: cut region alone does not cover [MMIN,M]^2", "reject",
        lambda: cover_or_raise(M.tile_coverage(hdr, [])))


# ------------------------------------------------------------------ B: 'ad' branches
def first_ad(t):
    if "b" in t:
        if t["b"].startswith("ad:"):
            return t
        for v in t["c"].values():
            f = first_ad(v)
            if f is not None:
                return f
    elif "z" in t:
        return first_ad(t["lo"]) or first_ad(t["hi"])
    return None


def pcheck(kern, c):
    M.check_strong_for_tree(c, c["tree"])
    return M.kernel_check(kern, c.get("holes", [[1, 1], [2, 2]]), c["cells"], c["signs"], M.as_box(c["box"]),
                          c.get("strong", []), c["tree"])


def testsB():
    base = json.load(open(os.path.join(OBJ, "reduced_point", "pt_0101_pm_aa_ad.json")))
    run("B0 unmodified reduced point cert pt_0101_pm (o20)", "accept", lambda: pcheck("o20", base))
    for newnames, label in (((("x+-", "x++"), ("y-+", "y--")), "dominated x++/y--"),
                            ((("x+-", "x-+"), ("y-+", "y+-")), "impossible x-+/y+-"),
                            ((("x+-", "y-+"), ("y-+", "x+-")), "names swapped (subtrees exchanged)")):
        for kern in ("o20", "kc"):
            c = copy.deepcopy(base)
            n = first_ad(c["tree"])
            old = dict(n["c"])
            n["c"] = {dst: old[src] for src, dst in newnames}
            run("B1 ad children renamed to %s (%s)" % (label, kern), "reject", lambda: pcheck(kern, c))
    for kern in ("o20", "kc"):
        c = copy.deepcopy(base)
        n = first_ad(c["tree"])
        n["b"] = "ad:12:23"
        run("B2 ad pair changed to 12:23 (signs ++, kept x++/y++) (%s)" % kern, "reject", lambda: pcheck(kern, c))
    # node-level sign check through z-splits (o20 adapter): same-column pair 01:02
    o20 = M.load_o20()
    st = o20.structure_for([[1, 1], [2, 2]], True)
    box = [(F(1, 8), F(1, 8)), (F(1, 8), F(1, 8))]
    inst = o20.Inst(st, ["0101", "0202"], box, [1, 1], ["aa", "wl", "ta"])
    run("B3 ad:01:02 at the root (X not determined)", "reject", lambda: inst.options("ad:01:02"))
    j1, j2 = inst.cv["01"], inst.cv["02"]
    cut = (inst.lo[j1] + inst.hi[j1]) / 2
    ch1 = o20.Inst(st, ["0101", "0202"], box, [1, 1], ["aa", "wl", "ta"], zs=[(j1, cut, "lo")])
    run("B4 ad:01:02 after one split (X_01 <= c only)", "reject", lambda: ch1.options("ad:01:02"))
    ch2 = o20.Inst(st, ["0101", "0202"], box, [1, 1], ["aa", "wl", "ta"], zs=[(j1, cut, "lo"), (j2, cut, "hi")])
    run("B5 ad:01:02 after X_01 <= c <= X_02 (determined: x++ / y++)", "accept",
        lambda: sorted(ch2.options("ad:01:02").keys()))
    ch3 = o20.Inst(st, ["0101", "0202"], box, [1, 1], ["aa", "wl", "ta"], zs=[(j1, cut, "hi"), (j2, cut, "lo")])
    run("B6 ad:01:02 after X_02 <= c <= X_01 (determined: x-+ / y+-)", "accept",
        lambda: sorted(ch3.options("ad:01:02").keys()))
    return sorted(ch2.options("ad:01:02").keys()), sorted(ch3.options("ad:01:02").keys())


# ------------------------------------------------------------------ C: clipped roots
def testsC(hdr, recs):
    clip = [r for r in recs if "rkclip" in r][0]
    run("C0 unmodified rkclip record (o20 tree of the piece)", "accept",
        lambda: M.verify_tile_records("o20", hdr, [clip])[1])
    c1 = copy.deepcopy(clip)
    c1["rkclip"] = []
    run("C1 rkclip with its only piece dropped", "reject", lambda: M.verify_tile_records("o20", hdr, [c1]))
    c2 = copy.deepcopy(clip)
    c2["rkclip"][0]["box"][1][0] = str(R + F(1, 2 ** 40))
    run("C2 rkclip piece lower end moved above r (gap left uncovered)", "reject", lambda: M.verify_tile_records("o20", hdr, [c2]))
    c3 = copy.deepcopy(clip)
    c3["rkclip"].append(copy.deepcopy(c3["rkclip"][0]))
    run("C3 rkclip with a duplicated extra piece", "reject", lambda: M.verify_tile_records("o20", hdr, [c3]))
    # a straddling box with TWO pieces: [MMIN,1/8]^2; pieces must be in module order
    b2 = ((MMIN, F(1, 8)), (MMIN, F(1, 8)))
    pcs = M.rank_cut_kept_pieces(b2)
    run("C4 straddling [MMIN,1/8]^2 has 2 pieces covering box minus cut", "accept",
        lambda: (len(pcs), M.exact_cover([b2], pcs + M.cut_pieces(2))))
    fake = {"box": [[fs(a), fs(b)] for a, b in b2],
            "rkclip": [{"box": [[fs(a), fs(b)] for a, b in pcs[1]], "tree": {"e": 1}},
                       {"box": [[fs(a), fs(b)] for a, b in pcs[0]], "tree": {"e": 1}}]}
    run("C5 rkclip pieces swapped", "reject", lambda: M.verify_tile_records("o20", hdr, [fake]))
    # clip-mode F-domain cover: remove one piece -> not covered
    prod = [((MMIN, F(1, 8)), (MMIN, F(1, 8))), ((F(1, 8), MMAX), (MMIN, F(1, 8)))]
    kept = sorted(M.fdomain_expected([[[MMIN, F(1, 8)], [F(1, 8), MMAX]], [[MMIN, F(1, 8)]]], mode="clip"))
    run("C6 clip-mode F-domain: full kept set + cut covers product", "accept",
        lambda: cover_or_raise(M.exact_cover(prod, kept + M.cut_pieces(2))))
    for k in range(len(kept)):
        sub = kept[:k] + kept[k + 1:]
        run("C7.%d clip-mode F-domain minus kept box %d" % (k, k), "reject",
            lambda: cover_or_raise(M.exact_cover(prod, sub + M.cut_pieces(2))))


# ------------------------------------------------------------------ D: header fields
def testsD(hdr, recs):
    rk = [r for r in recs if "rk" in r][:1]
    h = copy.deepcopy(hdr)
    h["rank_cut"]["depends"] = [x for x in h["rank_cut"]["depends"] if "H16-R3" not in x]
    run("D1 depends without H16-R3", "reject", lambda: M.verify_tile_records("o20", h, rk))
    h = copy.deepcopy(hdr)
    h["rank_cut"]["depends"] = ["H16-R3 is NOT assumed here"]
    run("D2 depends = ['H16-R3 is NOT assumed here'] (substring check only)", "reject",
        lambda: M.verify_tile_records("o20", h, rk))
    h = copy.deepcopy(hdr)
    h["rank_cut"]["depends"] = [x for x in h["rank_cut"]["depends"] if "C14X" not in x]
    run("D3 depends omits the C14X candidate dependency", "reject", lambda: M.verify_tile_records("o20", h, rk))
    for cl in ("C14", "C13-exactly-four", "c14-exactly-three"):
        h = copy.deepcopy(hdr)
        h["rank_cut"]["class"] = cl
        run("D4 class = %r" % cl, "reject", lambda: M.verify_tile_records("o20", h, rk))
    h = copy.deepcopy(hdr)
    h["holes"] = [[1, 1], [2, 2], [0, 0]]
    run("D5 class C14 declared on a 3-hole (13-core) structure, rk leaf", "reject",
        lambda: M.verify_tile_records("o20", h, rk))
    h = copy.deepcopy(hdr)
    h["holes"] = [[1, 1]]
    run("D6 class C14 declared on a 1-hole (15-core) structure, rk leaf", "reject",
        lambda: M.verify_tile_records("o20", h, rk))
    h = copy.deepcopy(hdr)
    h["rank_cut"]["r"] = "54310920/1073741824"
    run("D7 r increased by 2^-30", "reject", lambda: M.verify_tile_records("o20", h, rk))
    h = copy.deepcopy(hdr)
    h["rank_cut"]["tag"] = "H16R3-pair-rank-cut-v2"
    run("D8 wrong tag", "reject", lambda: M.verify_tile_records("o20", h, rk))


# ------------------------------------------------------------------ E/F: subprocess tests
def sub(code, flags=()):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([PY] + list(flags) + ["-c", code], capture_output=True, text=True, env=env, cwd=ROOT)
    return p.returncode, (p.stdout + p.stderr).strip().splitlines()[-1:] if (p.stdout + p.stderr).strip() else [""]


def testsE():
    code = r"""
import sys, types, importlib.util, json
sys.dont_write_bytecode = True
fake = types.ModuleType('kc_strong')
class SInst: pass
fake.SInst = SInst
fake.check_record = lambda *a, **k: {'leaves': 1}
sys.modules['kc_strong'] = fake
spec = importlib.util.spec_from_file_location('obj', 'teams/team-a/runs/20260924-01/c14-rev5-lemmas/c14_rankcut_s1red.py')
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
n = M.kernel_check('kc', [[1,1],[2,2]], ['0101','0202'], [1,1], [(M.MMIN, M.MMAX), (M.MMIN, M.MMAX)], ['aa','wl'], {'garbage': True})
print('ACCEPTED garbage tree with a pre-imported fake kc_strong, leaves =', n)
"""
    rc, last = sub(code)
    got = "accept" if rc == 0 and "ACCEPTED" in last[0] else "reject"
    ROWS.append(("E1 pre-imported fake 'kc_strong' module; garbage tree via kernel 'kc'", "reject", got,
                 "OK" if got == "reject" else "UNEXPECTED", last[0][:90]))


def testsF():
    code = r"""
import sys, importlib.util
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('obj', 'teams/team-a/runs/20260924-01/c14-rev5-lemmas/c14_rankcut_s1red.py')
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
res = []
for fn in (M.load_o20, M.load_kc, M.load_c14x):
    try:
        fn(); res.append('loaded')
    except Exception as e:
        res.append('refused')
print('LOADERS', res)
"""
    rc, last = sub(code, ["-O"])
    got = "reject" if "LOADERS ['refused', 'refused', 'refused']" in last[0] else "accept"
    ROWS.append(("F1 python -O: the three kernel loaders", "reject", got, "OK" if got == "reject" else "UNEXPECTED", last[0][:90]))
    code2 = r"""
import sys, importlib.util, json, gzip
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('obj', 'teams/team-a/runs/20260924-01/c14-rev5-lemmas/c14_rankcut_s1red.py')
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
hdr, recs = M.read_tile('teams/team-a/runs/20260924-01/c14-rev5-lemmas/demo_tiles/DEMO_X_0101-0102_mm_rk')
rk = [r for r in recs if 'rk' in r]
print('RKONLY', M.verify_tile_records('o20', hdr, rk)[1])
bad = [{'box': [[str(M.R), '1/8'], [str(M.R), '1/8']], 'rk': M.RANK_CUT_TAG}]
try:
    M.verify_tile_records('o20', hdr, bad); print('RKBAD accepted')
except Exception as e:
    print('RKBAD refused under -O:', type(e).__name__)
"""
    rc, last = sub(code2, ["-O"])
    got = "reject" if "RKBAD refused" in last[0] else "accept"
    ROWS.append(("F2 python -O: bad rk leaf still refused (explicit raises)", "reject", got,
                 "OK" if got == "reject" else "UNEXPECTED", last[0][:90]))


def main():
    base = os.path.join(OBJ, "demo_tiles", "DEMO_X_0101-0102_mm_rk")
    hdr, recs = read_tile(base)
    testsA(hdr)
    b = testsB()
    testsC(hdr, recs)
    testsD(hdr, recs)
    testsE()
    testsF()
    w = max(len(r[0]) for r in ROWS)
    for r in ROWS:
        print(r[0].ljust(w), "| expect", r[1].ljust(6), "| got", r[2].ljust(6), "|", r[3].ljust(10), "|", r[4])
    unexpected = [r[0] for r in ROWS if r[3] != "OK"]
    print("tests", len(ROWS), "unexpected", len(unexpected))
    for u in unexpected:
        print("  UNEXPECTED:", u)
    print("B5/B6 option names after z-splits:", b)
    json.dump([list(r) for r in ROWS], open(os.path.join(HERE, "out", "mutations.json"), "w"), indent=0)
    print("ADV MUTATIONS DONE")


if __name__ == "__main__":
    main()
