"""c14x_summary.py -- human-readable summary of certs/verify.json (the verifier's
output): verified job counts, Farkas leaves, and the closure per structure/pattern.
Information only; the evidence is c14x_verify.py's own run.

Usage: /opt/homebrew/bin/python3 c14x_summary.py [certs_dir] > summary.txt
"""
import json
import os
import sys


def main():
    cdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "certs")
    with open(os.path.join(cdir, "verify.json")) as fh:
        v = json.load(fh)
    jobs = v["jobs"]
    by = {}
    for name, j in jobs.items():
        lvl = name.split("_")[0]
        b = by.setdefault(lvl, [0, 0, 0, 0])
        b[0] += 1
        b[1] += j["complete"]
        b[2] += j["leaves"]
        b[3] += j["boxes"]
    print("verification failures:", len(v["fail"]))
    for lvl, (n, c, lv, bx) in sorted(by.items()):
        print(f"{lvl:10s} jobs {n:6d}  complete {c:6d}  certified boxes {bx:8d}  Farkas/empty leaves {lv:9d}")
    print()
    print("constant-hole structures (C14^c):")
    closed = 0
    for c in v["closure"]:
        n = len(c["open_multisets"])
        closed += (n == 0)
        tag = "EXCLUDED" if n == 0 else f"open multisets: {n}"
        print(f"  {c['si']:2d} holes {c['holes']:28s} cells {len(c['cells']):2d}  {tag}")
        if 0 < n <= 6:
            for ms in c["open_multisets"]:
                print("       ", ms)
    print(f"  structures excluded: {closed} of {len(v['closure'])}")
    if "closure_moving" in v:
        cm = v["closure_moving"]
        nm = sum(1 for c in cm if not c["open_multisets"])
        print()
        print(f"moving-hole patterns (C14^m): excluded {nm} of {len(cm)}")
        open_ids = [c["si"] for c in cm if c["open_multisets"]]
        print("  patterns still open:", len(open_ids))


if __name__ == "__main__":
    main()
