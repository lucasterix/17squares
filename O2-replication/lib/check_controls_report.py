#!/usr/bin/env python3
"""O2 package check (not part of the original checkers): compare the per-control exit codes in a controls report
written by a negative-control harness (g2 controls_cert2.py, n3 rc_controls.py) with the codes recorded on the
original Mac.

Why: these harnesses count ANY non-zero exit of a checker subprocess as a rejection, so a broken environment (for
example a missing module, exit 1) would look like a successful control. The checkers reject with exit 3; the
recorded codes pin that.

Usage: check_controls_report.py REPORT.json LISTKEY NAMEKEY AKEY BKEY name=A/B [name=A/B ...]
  LISTKEY  key of the list of records in the report ('-' if the report is the list itself)
  A/B      expected exit codes of path A and path B for that control ('x' = not compared)
Exit 0 iff every listed control is present with the expected codes and no other control appears."""
import json, sys


def main():
    if len(sys.argv) < 7:
        sys.exit(__doc__)
    rep, lk, nk, ak, bk = sys.argv[1:6]
    exp = {}
    for a in sys.argv[6:]:
        name, codes = a.rsplit("=", 1)
        ea, eb = codes.split("/")
        exp[name] = (ea, eb)
    r = json.load(open(rep))
    recs = r if lk == "-" else r[lk]
    got = {str(x[nk]): (str(x.get(ak)), str(x.get(bk))) for x in recs}
    n_ok = 0
    for name, (ea, eb) in exp.items():
        g = got.get(name)
        ok = g is not None and (ea == "x" or g[0] == ea) and (eb == "x" or g[1] == eb)
        n_ok += ok
        print("%-36s expected A/B %s/%s  got %s  %s" % (name, ea, eb, "%s/%s" % g if g else "MISSING", "ok" if ok else "DIFFERENT"))
    extra = sorted(set(got) - set(exp))
    if extra:
        print("controls not in the recorded list:", extra)
    print("controls as recorded %d/%d" % (n_ok, len(exp)))
    ok = n_ok == len(exp) and not extra
    print("CONTROLS AS RECORDED" if ok else "CONTROLS DIFFERENT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
