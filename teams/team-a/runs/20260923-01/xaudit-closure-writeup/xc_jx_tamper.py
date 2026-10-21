"""xc_jx_tamper.py -- non-vacuity controls for xc_jx_verify.py (own code only).

Takes the first N Farkas records of a few X-mode classes and checks that each mutation below makes
xc_jx_verify's leaf check reject at least one record, while the unmutated records all pass:
  M1  verify X-mode certificates with R-mode component ends (iota = delta0 = 0);
  M2  reverse the children of every split (options assigned to the wrong children);
  M3  halve every multiplier of the rows 'pw:*' in every leaf;
  M4  swap the lo/hi extreme-vertex normals;
  M5  use the class geometry of the neighbouring type (C1c certificates checked as C2c);
  M6  drop the sat-split children's sat rows (replace by cont rows);
  M7  enlarge the window width: pw 'hi' row uses m + gamma + 1/100 (a weaker, invalid-for-contradiction row
      must not be needed) -- expected: still passes or fails; reported only (not a control);
Expected final line: XC-JX-TAMPER PASS
"""
import gzip, json, copy, sys
from fractions import Fraction as Fr
import xc_jx_verify as X

CLASSES = [("C1c", 1), ("SW", 1), ("C0", 2), ("C2f", 0)]
N = 60


def load(ct, r):
    out = []
    with gzip.open("../joint-x-decide/certs/%s_r%d.jsonl.gz" % (ct, r), "rt") as fh:
        for line in fh:
            rec = json.loads(line)
            out.append(rec)
            if len(out) >= N:
                break
    return out


def check(rec, ct, r, mode="X"):
    s = Fr(3937, 4000)
    Ts = [X.tilt(rec["s1"], Fr(rec["a1"]), Fr(rec["b1"])), X.tilt(rec["s2"], Fr(rec["a2"]), Fr(rec["b2"]))]
    sy = X.LeafSystem(ct, r, s, mode, Ts)
    if sy.empty:
        return True
    acc = {"leaves": 0, "min": None}
    try:
        X.check_tree(sy, rec["cert"], sy.always(), frozenset(), sy.disjunctions(), acc)
        return True
    except AssertionError:
        return False


def mutate_tree(node, fn):
    node = copy.deepcopy(node)
    def walk(n):
        if "y" in n:
            fn(n)
            return
        for c in n["ch"]:
            walk(c)
    walk(node)
    return node


def reverse_children(node):
    node = copy.deepcopy(node)
    def walk(n):
        if "y" in n:
            return
        n["ch"] = list(reversed(n["ch"]))
        for c in n["ch"]:
            walk(c)
    walk(node)
    return node


def main():
    res = {}
    base_ok = True
    data = {c: load(*c) for c in CLASSES}
    for (ct, r), recs in data.items():
        for rec in recs:
            base_ok &= check(rec, ct, r)
    res["base_all_pass"] = base_ok

    def rejects(fn):
        n = 0
        for (ct, r), recs in data.items():
            for rec in recs:
                if not fn(rec, ct, r):
                    n += 1
        return n

    res["M1_R_geometry"] = rejects(lambda rec, ct, r: check(rec, ct, r, "R"))
    res["M2_reverse_children"] = rejects(lambda rec, ct, r: check(dict(rec, cert=reverse_children(rec["cert"])), ct, r))

    def halve_pw(leaf):
        leaf["y"] = {k: (str(Fr(v) / 2) if k.startswith("pw:") else v) for k, v in leaf["y"].items()}
    res["M3_halve_pw"] = rejects(lambda rec, ct, r: check(dict(rec, cert=mutate_tree(rec["cert"], halve_pw)), ct, r))

    orig = X.ext_normals
    X.ext_normals = lambda T, S: tuple(reversed(orig(T, S)))
    res["M4_swap_normals"] = rejects(lambda rec, ct, r: check(rec, ct, r))
    X.ext_normals = orig

    other = {"C1c": "C2c", "C0": "C1c", "SW": "C1i", "C2f": "C1f"}
    res["M5_wrong_type"] = rejects(lambda rec, ct, r: check(rec, other[ct], r))

    def drop_sat(leaf):
        leaf["y"] = {(("cont:0:L") if k.startswith("sat:") else k): v for k, v in leaf["y"].items()}
    res["M6_drop_sat"] = rejects(lambda rec, ct, r: check(dict(rec, cert=mutate_tree(rec["cert"], drop_sat)), ct, r))

    ok = base_ok and all(res[k] > 0 for k in res if k.startswith("M"))
    res["records"] = sum(len(v) for v in data.values())
    print(json.dumps(res))
    json.dump(res, open("out/xc_jx_tamper.json", "w"), indent=1)
    print("XC-JX-TAMPER PASS" if ok else "XC-JX-TAMPER FAIL")


if __name__ == "__main__":
    main()
