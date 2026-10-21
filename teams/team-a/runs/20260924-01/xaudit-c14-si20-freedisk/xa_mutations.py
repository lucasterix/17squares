"""xa_mutations.py -- negative controls for the AUDITOR's verifier xa_verify.py (not the producer's).
Each mutation corrupts one record of the producer's certificate in memory; the auditor's checks must reject it.
Prints one line per mutation and 'XA MUTATIONS PASS' if every mutation is rejected."""
import sys, os, json, gzip, copy
from fractions import Fraction as Fr

if not __debug__:
    raise SystemExit("refusing to run with python -O")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_geom as G
import xa_verify as XV


def trees_ok(rec):
    try:
        for cert in rec["certs"]:
            J = XV.JobCheck(cert["job"]); J.run(cert["tree"])
        return True
    except XV.Bad:
        return False


def cover_ok(rec):
    """radius condition + tilt coverage of one record (as in cover_main)."""
    x0, x1, y0, y1 = (Fr(v) for v in rec["pbox"]); rho = Fr(rec["rho"])
    if not (0 < rho < Fr(1, 2)) or (Fr(1, 2) - rho) ** 2 < ((x1 - x0) / 2) ** 2 + ((y1 - y0) / 2) ** 2:
        return False
    P = ((x0 + x1) / 2, (y0 + y1) / 2)
    jobs = []
    for cert in rec["certs"]:
        h = cert["job"]
        if (Fr(h["P"][0]), Fr(h["P"][1])) != P or Fr(h["rho"]) != rho:
            return False
        cells, ts, tilts, mode = XV.parse_header(h)
        if tilts is None or len(ts) == 0:
            jobs.append(("all", None))
        else:
            tb = tilts[ts[0]]; jobs.append((ts[0], (tb.sg, tb.m0, tb.m1)))
    return XV.tilt_cover(jobs)


def find(node, pred, path=()):
    if pred(node):
        return path
    for i, c in enumerate(node.get("ch", [])):
        r = find(c, pred, path + (i,))
        if r is not None:
            return r
    return None


def at(node, path):
    for i in path:
        node = node["ch"][i]
    return node


def first_job(rec, pred):
    for j, cert in enumerate(rec["certs"]):
        p = find(cert["tree"], pred)
        if p is not None:
            return j, p
    raise LookupError


def main(path, idx):
    rec0 = None
    for i, line in enumerate(gzip.open(path, "rt")):
        if i == idx:
            rec0 = json.loads(line); break
    assert trees_ok(rec0) and cover_ok(rec0), "unmutated record must pass"
    res = []

    def mut(name, f, check):
        rec = copy.deepcopy(rec0)
        f(rec)
        rejected = not check(rec)
        res.append((name, rejected))
        print("%-46s %s" % (name, "REJECTED" if rejected else "accepted (!)"))

    def drop_big_y(rec):
        j, p = first_job(rec, lambda n: "y" in n and len(n["y"]) > 1)
        n = at(rec["certs"][j]["tree"], p)
        k = max(n["y"], key=lambda k: Fr(n["y"][k])); del n["y"][k]

    def halve_one_y(rec):
        j, p = first_job(rec, lambda n: "y" in n and len(n["y"]) > 1)
        n = at(rec["certs"][j]["tree"], p)
        k = max(n["y"], key=lambda k: Fr(n["y"][k])); n["y"][k] = str(Fr(n["y"][k]) / 2)

    def neg_y(rec):
        j, p = first_job(rec, lambda n: "y" in n)
        n = at(rec["certs"][j]["tree"], p)
        k = next(iter(n["y"])); n["y"][k] = str(-abs(Fr(n["y"][k])) - 1)

    def drop_child(rec):
        j, p = first_job(rec, lambda n: "b" in n)
        n = at(rec["certs"][j]["tree"], p); n["ch"].pop()

    def rename_dis(rec):
        j, p = first_job(rec, lambda n: "b" in n)
        n = at(rec["certs"][j]["tree"], p); n["b"] = n["b"] + "x"

    def fake_dead(rec):
        j, p = first_job(rec, lambda n: "y" in n)
        tree = rec["certs"][j]["tree"]
        if p == ():
            rec["certs"][j]["tree"] = {"d": 1}
        else:
            par = at(tree, p[:-1]); par["ch"][p[-1]] = {"d": 1}

    def fake_empty(rec):
        j, p = first_job(rec, lambda n: "y" in n or "d" in n)
        tree = rec["certs"][j]["tree"]
        if p == ():
            rec["certs"][j]["tree"] = {"e": 1}
        else:
            par = at(tree, p[:-1]); par["ch"][p[-1]] = {"e": 1}

    def split_outside(rec):
        j, p = first_job(rec, lambda n: "s" in n)
        n = at(rec["certs"][j]["tree"], p); n["c"] = "100"

    def raise_rho(rec):
        r = Fr(rec["rho"]) + Fr(1, 1000); rec["rho"] = str(r)
        for c in rec["certs"]:
            c["job"]["rho"] = str(r)

    def grow_box(rec):
        x0 = Fr(rec["pbox"][0]); rec["pbox"][0] = str(x0 - Fr(1, 64))

    def drop_job(rec):
        # drop the job whose removal breaks tilt coverage (the one with the widest single-T strip)
        best = max(range(len(rec["certs"])), key=lambda j: (rec["certs"][j]["job"]["tilts"] is None,
                                                              len(rec["certs"][j]["job"]["ts"]) == 0))
        del rec["certs"][best]

    def widen_tilt(rec):
        for c in rec["certs"]:
            t = c["job"]["tilts"]
            if t:
                k = next(iter(t)); m0, m1, sg = t[k]
                t[k] = [m0, str(min(G.MMAX, Fr(m1) + (Fr(m1) - Fr(m0)) * 4 + Fr(1, 100))), sg]
                return
        raise LookupError

    def flip_sign(rec):
        for c in rec["certs"]:
            t = c["job"]["tilts"]
            if t:
                k = next(iter(t)); t[k][2] = -int(t[k][2]); return
        raise LookupError

    both = lambda r: trees_ok(r) and cover_ok(r)
    mut("drop the largest Farkas multiplier", drop_big_y, trees_ok)
    mut("halve the largest Farkas multiplier", halve_one_y, trees_ok)
    mut("negative multiplier", neg_y, trees_ok)
    mut("drop one option of a branch", drop_child, trees_ok)
    mut("rename a disjunction", rename_dis, trees_ok)
    mut("Farkas leaf -> fake dead-option leaf", fake_dead, trees_ok)
    mut("leaf -> fake empty-box leaf", fake_empty, trees_ok)
    mut("split value outside the box", split_outside, trees_ok)
    mut("raise rho by 1/1000", raise_rho, both)
    mut("grow the p-box by 1/64", grow_box, both)
    mut("drop the all-tilt job / a strip job", drop_job, both)
    mut("widen a tilt box", widen_tilt, both)
    mut("flip the sign of a single-T job", flip_sign, both)
    nrej = sum(1 for _, r in res if r)
    print("rejected %d of %d mutations" % (nrej, len(res)))
    print("XA MUTATIONS PASS" if nrej == len(res) else "XA MUTATIONS: some mutations accepted (see above)")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
