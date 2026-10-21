"""f0_live.py -- c14-cut3-audit-f0: objection O1 and erratum E2 (own code, read-only on live files).

O1: read the LIVE si-4 continuation summary (runs/20260924-06/c14r3-moving/work4/certs/mtriples_summary.json;
    unmerged, not kernel-verified, still being written by PID 79260), record sha256/mtime, list its complete
    (open == []) si-4 triple jobs, map each to its signed (cell,sign) class and compare with the 7 L2 open si-4
    classes of the PINNED merge (open_signs.json 'C' at cff8876f) and with the pinned merged summary.
E2: compare the work4 hash in the producer's REPORT.txt with the one in cut3_controls.json / .log.
Output: f0_live.json (live data: not byte-reproducible by design).
"""
import hashlib
import json
import os
import re
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
LIVE = os.path.join(ROOT, "teams/team-a/runs/20260924-06/c14r3-moving/work4/certs/mtriples_summary.json")
MREL = "teams/team-a/runs/20260923-03/c14r2-merge"
PROD = os.path.join(ROOT, "teams/team-a/runs/20260924-07/c14-cut3")


def tok(region, sign):
    return ("p" if sign > 0 else "m") + "".join(map(str, region))


def cls(r):
    return " ".join(sorted(tok(g, s) for g, s in zip(r["regions"], r["signs"])))


def main():
    raw = open(LIVE, "rb").read()
    live = json.loads(raw)
    out = {"live_file": os.path.relpath(LIVE, ROOT), "live_sha256": hashlib.sha256(raw).hexdigest(),
           "live_mtime": os.path.getmtime(LIVE)}
    opens = json.loads(subprocess.run([GIT, "-C", ROOT, "show", f"cff8876f:{MREL}/open_signs.json"],
                                      capture_output=True, check=True).stdout)
    si4 = sorted(c for lst in opens["C"]["m4"].values() for c in lst)
    merged = {r["job"]: r for r in json.load(open(os.path.join(ROOT, MREL, "certs", "mtriples_summary.json")))}
    comp, still_open = {}, {}
    for r in live:
        if r["si"] != 4:
            continue
        c = cls(r)
        if not r["open"]:
            comp.setdefault(c, []).append(r["job"])
        else:
            still_open[r["job"]] = len(r["open"])
    closed = sorted(c for c in si4 if c in comp)
    out["si4_open_classes_pinned"] = si4
    out["live_complete_jobs_for_pinned_open_classes"] = {c: sorted(comp[c]) for c in closed}
    out["pinned_state_of_those_jobs"] = {j: (len(merged[j]["open"]) if j in merged else "absent")
                                         for c in closed for j in comp[c]}
    out["live_incomplete_si4_jobs"] = still_open
    out["n_pinned_open_si4_classes_with_live_complete_job"] = len(closed)
    # E2
    rep = open(os.path.join(PROD, "REPORT.txt")).read()
    m = re.search(r"mtriples_summary\.json \(sha256 ([0-9a-f]{8})", rep)
    ctl = json.load(open(os.path.join(PROD, "cut3_controls.json")))
    out["E2"] = {"REPORT_prefix": m.group(1) if m else None,
                 "controls_json_sha256": ctl["work4_snapshot"].get("sha256"),
                 "controls_json_mpm_open": ctl["work4_snapshot"]["jobs"]["mtriples_04_0e001e11-0e111e22-0e111e22_mpm"]["open"]}
    out["E2"]["consistent"] = bool(m) and out["E2"]["controls_json_sha256"].startswith(m.group(1))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "f0_live.json"), "w"), indent=1)
    print("live sha256", out["live_sha256"][:8], "pinned si-4 open classes", len(si4),
          "with a live complete job:", len(closed))
    for c in closed:
        print("  ", c, "<-", comp[c], "pinned open counts", [out["pinned_state_of_those_jobs"][j] for j in comp[c]])
    print("E2", out["E2"])
    print("F0 LIVE DONE")


if __name__ == "__main__":
    main()
