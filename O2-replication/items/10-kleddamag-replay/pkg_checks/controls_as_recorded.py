#!/usr/bin/env python3
"""O2 package check (not part of the original checker code): src/controls.py always exits 0 and writes
out/controls/controls_report.json. This compares the exit codes of path A (verify_a.py) and path B (pathb.py
--static) for every control with the values recorded on the original Mac (their out/controls/controls_report.json).
Usage (cwd = phase2/S8/s8-kleddamag): controls_as_recorded.py out/controls/controls_report.json"""
import json, sys

RECORDED = {  # name: (pathA_exit, pathB_static_exit)
    "none_control": (0, 0), "weight_plus1": (3, 3), "weight_plus1_consistent_budget": (3, 3), "delete_site": (3, 3),
    "break_intersection": (3, 3), "drop_d4_image": (3, 3), "drop_d4_image_consistent_budget": (3, 3),
    "remove_interval": (3, 3), "remove_last_interval": (3, 3), "core_not_strict": (3, 3), "declared_min_too_high": (3, 0)}
r = json.load(open(sys.argv[1]))
got = {c["name"]: (c.get("pathA_exit"), c.get("pathB_static_exit")) for c in r["controls"]}
n_ok = 0
for k, v in RECORDED.items():
    g = got.get(k)
    same = g == v
    n_ok += same
    print("%-34s recorded A/B %s  now %s  %s" % (k, v, g, "ok" if same else "DIFFERENT"))
extra = sorted(set(got) - set(RECORDED))
if extra:
    print("unexpected controls:", extra)
print("binding_interval", r.get("binding_interval"), "gamma", r.get("gamma"))
ok = n_ok == len(RECORDED) and not extra and r.get("binding_interval") == 1207 and r.get("gamma") == 998727933
print("controls %d/%d with the recorded exit codes of path A and path B" % (n_ok, len(RECORDED)))
print("CONTROLS OK" if ok else "CONTROLS DIFFERENT")
sys.exit(0 if ok else 1)
