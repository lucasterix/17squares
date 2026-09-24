"""fd_mutations.py -- negative controls for fd_verify: each mutation of a valid certificate must be REJECTED.
Uses the first records of a (small) certificate file.  Prints one line per mutation and 'FD MUTATIONS PASS' if all
mutations are rejected and the unmutated sample is accepted."""
import json, sys, os, copy, gzip, itertools
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fd_verify as FV

def accepts(rec):
    try:
        FV.check_pbox(rec, {"leaves": 0, "dead": 0, "jobs": 0})
        return True
    except (FV.Fail, AssertionError, KeyError, ValueError, TypeError):
        return False

def first_node(tree, key):
    stack = [tree]
    while stack:
        nd = stack.pop()
        if key in nd:
            return nd
        for c in nd.get("ch", []):
            stack.append(c)
    return None

def main(path, nrec):
    fh = gzip.open(path, 'rt') if path.endswith('.gz') else open(path)
    recs = [json.loads(l) for l in itertools.islice(fh, nrec) if l.strip()]
    ok = True
    for r in recs:
        if not accepts(r):
            print("UNMUTATED record rejected!", r["pbox"]); ok = False
    muts = []
    # pick a record with a Farkas leaf and a branch
    for r in recs:
        for ci, cert in enumerate(r["certs"]):
            if first_node(cert["tree"], "y") and first_node(cert["tree"], "b"):
                base = r; cidx = ci; break
        else:
            continue
        break
    def m_scale_y(rec):
        nd = first_node(rec["certs"][cidx]["tree"], "y"); k = next(iter(nd["y"])); nd["y"][k] = str(F(nd["y"][k]) / 1000); return rec
    def m_drop_y(rec):
        nd = first_node(rec["certs"][cidx]["tree"], "y"); k = max(nd["y"], key=lambda z: F(nd["y"][z])); del nd["y"][k]; return rec
    def m_drop_option(rec):
        nd = first_node(rec["certs"][cidx]["tree"], "b"); nd["ch"].pop(); return rec
    def m_rho_down(rec):
        rho = F(rec["rho"]) - F(1, 1000); rec["rho"] = str(rho)
        for c in rec["certs"]:
            c["job"]["rho"] = str(rho)
        return rec
    def m_rho_up(rec):
        rho = F(rec["rho"]) + F(1, 100); rec["rho"] = str(rho)
        for c in rec["certs"]:
            c["job"]["rho"] = str(rho)
        return rec
    def m_grow_box(rec):
        b = [F(v) for v in rec["pbox"]]; b[1] += F(1, 50); rec["pbox"] = [str(v) for v in b]; return rec
    def m_drop_job(rec):
        rec["certs"].pop(); return rec
    def m_wrong_disj(rec):
        nd = first_node(rec["certs"][cidx]["tree"], "b"); nd["b"] = nd["b"] + "x"; return rec
    def m_dead_fake(rec):
        nd = first_node(rec["certs"][cidx]["tree"], "b")
        for i, c in enumerate(nd["ch"]):
            if "d" not in c:
                nd["ch"][i] = {"d": 1}; break
        return rec
    def m_tilt_widen(rec):
        for c in rec["certs"]:
            if c["job"]["tilts"]:
                for i, v in c["job"]["tilts"].items():
                    v[1] = str(min(F(v[1]) + F(1, 20), F(41422, 100000)))
                return rec
        rec["certs"][0]["job"]["mode"] = []; return rec
    for name, fn in (("scale a multiplier /1000", m_scale_y), ("drop the largest multiplier", m_drop_y),
                     ("drop a branch option", m_drop_option), ("rename a disjunction", m_wrong_disj),
                     ("claim a live option dead", m_dead_fake), ("rho increased by 1/100 (radius condition)", m_rho_up),
                     ("p-box grown (radius condition)", m_grow_box), ("drop a job (tilt coverage)", m_drop_job),
                     ("widen a tilt box", m_tilt_widen)):
        rec = fn(copy.deepcopy(base))
        rej = not accepts(rec)
        print("%-45s %s" % (name, "rejected" if rej else "ACCEPTED (bad)"))
        ok &= rej
    print("FD MUTATIONS PASS" if ok else "FD MUTATIONS FAIL")

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3)
