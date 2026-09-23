#!/usr/bin/env python3
"""Run admit_indep.py and (for comparison only) the producer copy on every control.

Team A 20260923-03 admission-audit.  The producer program is executed from
producer_copy/ (verbatim `git show 00050cf:` extraction) as a subprocess; its
output is recorded for comparison and is never used as evidence.
Run from this directory:  /opt/homebrew/bin/python3 run_controls.py
Writes controls_results.json and prints one line per control plus a summary.
Exit 0 iff every observed exit code equals the expected one in EXPECTED.json.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
MINE = os.path.join(HERE, "admit_indep.py")
PROD = os.path.join(HERE, "producer_copy", "verify_rational_packing.py")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, timeout=600)
    info = ""
    try:
        out = json.loads(r.stdout.decode())
        if "status" in out:
            info = out["status"]
            if out.get("violations"):
                v = out["violations"]
                info += " n=%d first=%s" % (out.get("violation_count", len(v)),
                                            v[0]["type"] + ":" + str(v[0].get("pair", v[0].get("square"))))
            if out.get("L_vs_reference"):
                info += " vsU=" + out["L_vs_reference"]
            if out.get("error"):
                info += " (" + out["error"][:60] + ")"
        else:
            info = out.get("geometry", "?")
            if out.get("reason"):
                info += " " + out["reason"] + " " + str(out.get("pair", out.get("square")))
            if out.get("comparison_to_reference_U"):
                info += " vsU=" + out["comparison_to_reference_U"]
            if out.get("error"):
                info += " (" + out["error"][:60] + ")"
    except Exception:
        tail = r.stderr.decode(errors="replace").strip().splitlines()
        info = "NON-JSON stdout; stderr tail: " + (tail[-1][:80] if tail else "")
    return r.returncode, info


def main():
    expected = json.load(open(os.path.join(HERE, "controls", "EXPECTED.json")))
    results = {}
    bad = 0
    for name in sorted(expected):
        path = os.path.join(HERE, "controls", name)
        e = expected[name]
        row = {}
        for label, cmd in (("mine", [PY, MINE, path]),
                           ("mine_require_improvement", [PY, MINE, path, "--require-improvement"]),
                           ("producer", [PY, PROD, path]),
                           ("producer_require_improvement", [PY, PROD, path, "--require-improvement"])):
            code, info = run(cmd)
            row[label] = {"exit": code, "expected": e[label], "info": info}
            if code != e[label]:
                bad += 1
        results[name] = row
        flag = "OK " if all(row[k]["exit"] == row[k]["expected"] for k in row) else "MISMATCH"
        print("%s %-44s mine=%d/%d prod=%d/%d | %s | %s" % (
            flag, name, row["mine"]["exit"], row["mine_require_improvement"]["exit"],
            row["producer"]["exit"], row["producer_require_improvement"]["exit"],
            row["mine"]["info"][:70], row["producer"]["info"][:60]))
    with open(os.path.join(HERE, "controls_results.json"), "w") as fh:
        json.dump(results, fh, indent=1, sort_keys=True)
    print("controls: %d files, %d runs, %d unexpected exit codes" % (len(expected), 4 * len(expected), bad))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
