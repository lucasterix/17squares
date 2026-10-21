#!/usr/bin/env python3
"""zb_consolidate.py -- metadata consolidation of the ZB release (TEAM-A-R04-RDZ2-ZB, master id RDZB).

Read-only: every input is read with `git show <commit>:<path>` from immutable commits.
No geometry and no bin scan: this script only hashes files, parses certificate METADATA
(bin endpoints, theta, leaf counts, status fields), and checks exact set-containment of the
sixty profile orthants in the run-03 candidate cubes (pure rational comparisons).

Replay (from the worktree root):
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 \
      teams/team-a/runs/20260924-06/zb-consolidate/zb_consolidate.py
Writes zb_pins.json next to this script; ends with 'ZB CONSOLIDATION: ALL CHECKS PASS'.
Python 3 standard library only; never run with python -O (asserts are the checks).
"""
import gzip, hashlib, json, os, subprocess, sys
from fractions import Fraction as F

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "zb_pins.json")

PROD = "1822393ebf0bd9fa5365e570bb87e5dd5a0d91fb"    # producer + audit release commit
HEADPIN = "d52f461953d156b584dde1020606bdf829f0e85f"  # codex/team-a at run 20260924-06 intake
MAIN = "8425ba2318e4814f75456848a4508ed10caf7ed5"     # origin/main, queue revision 10
E1SRC = "49d4f23"                                      # Team B exact E1 at L = V
PD = "teams/team-a/runs/20260923-03/rd-zone-2/"
AD = "teams/team-a/runs/20260923-04/xaudit-rd-zone-2/"
MD = "research/master/status-review-20260924-r10/"

assert sys.flags.optimize == 0, "never run with python -O"


def show(commit, path):
    return subprocess.run([GIT, "-C", ROOT, "show", f"{commit}:{path}"],
                          check=True, capture_output=True).stdout


def exists(commit, path):
    r = subprocess.run([GIT, "-C", ROOT, "cat-file", "-e", f"{commit}:{path}"],
                       capture_output=True)
    return r.returncode == 0


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fr(x):
    return F(x)


checks = []


def ok(label, cond):
    assert cond, label
    checks.append(label)


# ---------------------------------------------------------------- 1. file pins
LOAD_BEARING = [  # (role, path relative to PD)
    ("proof text (Theorem ZB, s.12)", "RD_ZONE2.md"),
    ("frozen claim metadata (superseded by claim_zb_v2.json)", "claim_zb.json"),
    ("60-profile scope + curve spec", "r04/spec_ZB.json"),
    ("curve spec (bins used, drop_bins)", "r04/spec_curves.json"),
    ("weight WA", "r04/weights/WA_9x8_105.json"),
    ("weight WB", "r04/weights/WB_95x8_10.json"),
    ("certificate", "r04/certs/WA_plateau.json"),
    ("certificate", "r04/certs/WA_tail.json"),
    ("certificate", "r04/certs/WA_tail2.json"),
    ("certificate", "r04/certs/WA_tail3.json"),
    ("certificate", "r04/certs/WB_plateau.json"),
    ("certificate", "r04/certs/WB_tail.json"),
    ("bin list", "r04/certs/bins_WA_plateau.txt"),
    ("bin list", "r04/certs/bins_WA_tail.txt"),
    ("bin list", "r04/certs/bins_WA_tail2.txt"),
    ("bin list", "r04/certs/bins_WA_tail3.txt"),
    ("bin list", "r04/certs/bins_WB_plateau.txt"),
    ("bin list", "r04/certs/bins_WB_tail.txt"),
    ("primary certifier (Lemma IR, D4 reduction)", "rdz_cert.py"),
    ("primary area kernel", "rdz_kernel.py"),
    ("second kernel (run-03 bins)", "rdz_kernel2.py"),
    ("third kernel (run-04 bins)", "r04/rdz4_kernel3.py"),
    ("orthant checker", "r04/rdz4_profile.py"),
    ("controls", "r04/rdz4_controls.py"),
    ("replay driver", "r04/final_checks_r04.sh"),
    ("regression spec", "r04/spec_regress.json"),
    ("negative control spec", "r04/spec_neg.json"),
    ("negative control spec", "r04/spec_neg2.json"),
    ("E1 control input", "inputs/e1_rational_at_V.json"),
    ("orthant table", "r04/table_ZB.txt"),
]
AUDIT_PINS = {  # 16-hex sha256 prefixes printed in the audit report (RESULT.md, 'Scope and pinning')
    "RD_ZONE2.md": "dfcf9f43ddad8352",
    "claim_zb.json": "f5393fb6eb0cc3f2",
    "r04/spec_ZB.json": "8030db1ba65e0799",
    "r04/spec_curves.json": "b9a0b38adc07a1c0",
    "r04/weights/WA_9x8_105.json": "e8d07a7b897e0019",
    "r04/weights/WB_95x8_10.json": "3b9cc85e16a6a7cc",
    "rdz_cert.py": "8884761e2cb7a197",
    "rdz_kernel.py": "340120168328a9e5",
    "r04/rdz4_kernel3.py": "8f5879ad15c54153",
}
audit_md = show(PROD, AD + "RESULT.md").decode()
for p, pre in AUDIT_PINS.items():
    ok(f"audit pin text present for {p}", pre in audit_md)

files = []
H = {}
for role, rel in LOAD_BEARING:
    b = show(PROD, PD + rel)
    h = sha(b)
    H[rel] = h
    ok(f"unchanged at HEAD pin: {rel}", sha(show(HEADPIN, PD + rel)) == h)
    pin = AUDIT_PINS.get(rel)
    if pin is not None:
        ok(f"audit pin matches: {rel}", h.startswith(pin))
    files.append({"path": PD + rel, "role": role, "sha256": h, "bytes": len(b),
                  "audit_pin_prefix": pin,
                  "audit_pin_check": ("MATCH" if pin else "no audit pin")})

# certificate files must pin the weight and bin-list hashes they were made from
for rel in [r for _, r in LOAD_BEARING if r.startswith("r04/certs/") and r.endswith(".json")]:
    c = json.loads(show(PROD, PD + rel))
    ok(f"{rel}: weight sha matches", c["weight_sha256"] == H["r04/" + c["weight_file"].split("r04/", 1)[1]])
    ok(f"{rel}: bin-list sha matches", c["bins_sha256"] == H["r04/" + c["bins_file"].split("r04/", 1)[1]])

# audit files
AUDIT_FILES = ["RESULT.md", "AUDIT_ZB.md", "RESULT.json", "REPORT.md", "REPORT.txt", "certs/SHA256SUMS",
               "xa_kernel.py", "xa_cert.py", "xa_run.py", "xa_profile.py", "xa_controls.py",
               "xa_test_kernel.py", "xa_negctl.py", "xa_witness_18_19.py", "xa_witness_pw.py",
               "xa_check_prod_tangents.py", "xa_final_checks.sh", "jobs_P1.txt", "jobs_P2.txt",
               "inputs/e1_rational_at_V.json"]
afiles = []
for rel in AUDIT_FILES:
    b = show(PROD, AD + rel)
    ok(f"audit file unchanged at HEAD pin: {rel}", sha(show(HEADPIN, AD + rel)) == sha(b))
    afiles.append({"path": AD + rel, "sha256": sha(b), "bytes": len(b)})

# audit certificate archive: SHA256SUMS vs committed blobs
sums = show(PROD, AD + "certs/SHA256SUMS").decode().split("\n")
sums = [l.split() for l in sums if l.strip()]
nsum = 0
for h, rel in sums:
    ok(f"SHA256SUMS {rel}", sha(show(PROD, AD + rel)) == h)
    nsum += 1

# informational replay copies in the audit are byte-identical to the producer files
for rel in ["rdz_cert.py", "rdz_kernel.py", "r04/rdz4_kernel3.py", "r04/weights/WA_9x8_105.json",
            "r04/certs/WA_tail2.json"]:
    ok(f"audit info_replay copy identical: {rel}", sha(show(PROD, AD + "info_replay/" + rel)) == sha(show(PROD, PD + rel)))

# master inputs identical to producer/audit files and to PROVENANCE sha256
prov = json.loads(show(MAIN, MD + "PROVENANCE.json"))
pv = {f["path"]: f for f in prov["files"]}
for mpath, src in [("inputs/zb-claim.json", PD + "claim_zb.json"),
                   ("inputs/zb-spec.json", PD + "r04/spec_ZB.json"),
                   ("inputs/zb-audit.md", AD + "RESULT.md")]:
    hb = sha(show(MAIN, MD + mpath))
    ok(f"master {mpath} == {src}", hb == sha(show(PROD, src)))
    ok(f"master PROVENANCE sha for {mpath}", pv[MD + mpath]["sha256"] == hb and pv[MD + mpath]["source_path"] == src)
master_inputs = {mpath: pv[MD + mpath]["sha256"] for mpath in
                 ["inputs/zb-claim.json", "inputs/zb-spec.json", "inputs/zb-audit.md"]}
ok("master source commit for ZB inputs is de617024", all(
    pv[MD + m]["source_commit"].startswith("de617024") for m in master_inputs))

# E1 identity across producer, audit and Team B source
e1 = sha(show(E1SRC, "teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"))
ok("E1 producer copy == 49d4f23", H["inputs/e1_rational_at_V.json"] == e1)
ok("E1 audit copy == 49d4f23", sha(show(PROD, AD + "inputs/e1_rational_at_V.json")) == e1)

# foundations: RD_AREA (run 20260923-01) and its non-author audit; run-03 phase-count claim PC
RDC = "061367e1"
FOUND = [(RDC, "teams/team-a/runs/20260923-01/rd-area/RD_AREA.txt"),
         (RDC, "teams/team-a/runs/20260923-01/rd-area/claim_rd_zone.json"),
         (RDC, "teams/team-a/runs/20260923-01/rd-area/claim_rd_ext.json"),
         (RDC, "teams/team-a/runs/20260923-01/xaudit-rd-area/RESULT.md"),
         (PROD, PD + "claim_pc.json")]
found = []
for cm, p in FOUND:
    b = show(cm, p)
    ok(f"foundation unchanged at HEAD pin: {p}", sha(show(HEADPIN, p)) == sha(b))
    found.append({"commit": cm, "path": p, "sha256": sha(b)})
ok("RD-ZONE / RD-EXT claim files still say audit pending (stale; adversary SOUND)", all(
    json.loads(show(RDC, f"teams/team-a/runs/20260923-01/rd-area/claim_rd_{x}.json"))["independent_audit"]["status"] == "pending"
    for x in ("zone", "ext")))
ok("RD audit verdicts SOUND recorded", all(v in show(RDC, "teams/team-a/runs/20260923-01/xaudit-rd-area/RESULT.md").decode()
    for v in ("RD-ZONE: SOUND", "RD-EXT: SOUND")))
reg_ids = [c["id"] for c in json.loads(show(MAIN, "control/claims.json"))["claims"]]
ok("master registry has RDZB and no RD-ZONE/RD-EXT entry", "RDZB" in reg_ids and not any(i.startswith("RD-") or "RD-ZONE" in i for i in reg_ids))

# evidence paths named in the frozen claim_zb.json that are NOT in the release tree
cz = json.loads(show(PROD, PD + "claim_zb.json"))
missing_evidence = [p for p in cz["evidence"] if not exists(PROD, p)]
ok("frozen claim_zb has producer_commit null and audit pending (stale)",
   cz["producer_commit"] is None and cz["independent_audit"]["status"] == "pending")

# ---------------------------------------------------------------- 2. bins used, leaf counts
spec = json.loads(show(PROD, PD + "r04/spec_ZB.json"))
curves = json.loads(show(PROD, PD + "r04/spec_curves.json"))
ok("spec_ZB curve part equals spec_curves", {k: spec[k] for k in ("T_z", "weights")} == curves)
used = {}
for w in spec["weights"]:
    drops = w.get("drop_bins", [])
    rows = []
    for cf in w["certs"]:
        c = json.loads(show(PROD, PD + "r04/" + cf))
        if cf == "certs/WA_tail2.json":   # holds the recorded FAIL [18,19] at 81/250 (negative evidence)
            ok(f"{cf} all_pass false only because of [18,19]",
               c["all_pass"] is False and [(b["a"], b["b"]) for b in c["bins"] if b["status"] != "PASS"] == [("18", "19")])
        else:
            ok(f"{cf} all_pass", c["all_pass"] is True)
        for b in c["bins"]:
            a, bb = fr(b["a"]), fr(b["b"])
            dropped = any((len(d) == 2 and fr(d[0]) == a and fr(d[1]) == bb) or
                          (len(d) == 3 and d[0] == cf and fr(d[1]) == a and fr(d[2]) == bb) for d in drops)
            if cf == "certs/WA_tail2.json" and b["a"] == "18" and b["b"] == "19":
                ok("WA_tail2 [18,19] is the recorded FAIL and is dropped", b["status"] != "PASS" and dropped)
                continue
            if dropped:
                continue
            ok(f"{w['name']} bin [{b['a']},{b['b']}] PASS", b["status"] == "PASS" and not b["fails"])
            rows.append({"a": b["a"], "b": b["b"], "theta": b["theta"], "producer_leaves": b["leaves"],
                         "producer_leaf_hash": b["leaf_hash"], "cert": cf})
    rows.sort(key=lambda r: fr(r["a"]))
    # contiguous coverage from 0 (closed bins, no gaps)
    ok(f"{w['name']} starts at 0", fr(rows[0]["a"]) == 0)
    for r0, r1 in zip(rows, rows[1:]):
        ok(f"{w['name']} contiguous at {r1['a']}", fr(r0["b"]) == fr(r1["a"]))
    used[w["name"]] = rows
ok("WA uses 23 bins", len(used["WA"]) == 23)
ok("WB uses 18 bins", len(used["WB"]) == 18)

# auditor's independent certificates: aggregate leaf counts per (weight, bin) from record metadata
WSHA = {"WA": H["r04/weights/WA_9x8_105.json"], "WB": H["r04/weights/WB_95x8_10.json"]}
aud = {}
for h, rel in sums:
    wname = rel.split("/")[1].split("_")[0]
    recs = [json.loads(l) for l in gzip.decompress(show(PROD, AD + rel)).decode().splitlines() if l.strip()]
    keyset = {(r["a"], r["b"], r["theta"]) for r in recs}
    ok(f"{rel}: one bin per file", len(keyset) == 1)
    ok(f"{rel}: all records PASS, no fails", all(r["status"] == "PASS" and not r["fails"] for r in recs))
    ok(f"{rel}: weight sha", all(r["weight_sha256"] == WSHA[wname] for r in recs))
    (a, b, th), = keyset
    aud[(wname, fr(a), fr(b))] = {"theta": th, "leaves": sum(r["leaves"] for r in recs),
                                  "records": len(recs), "file": rel}
for wname, rows in used.items():
    for r in rows:
        k = (wname, fr(r["a"]), fr(r["b"]))
        ok(f"auditor certified {wname} [{r['a']},{r['b']}]", k in aud)
        ok(f"auditor theta equals producer theta {wname} [{r['a']},{r['b']}]", fr(aud[k]["theta"]) == fr(r["theta"]))
        r["auditor_leaves"] = aud[k]["leaves"]
        r["auditor_file"] = aud[k]["file"]
ok("auditor files == used bins (41)", len(aud) == 41 == len(used["WA"]) + len(used["WB"]))
tot = {wn: {"producer_leaves": sum(r["producer_leaves"] for r in rows),
            "auditor_leaves": sum(r["auditor_leaves"] for r in rows), "bins": len(rows)}
       for wn, rows in used.items()}
ok("auditor WA total 413869", tot["WA"]["auditor_leaves"] == 413869)
ok("auditor WB total 186678", tot["WB"]["auditor_leaves"] == 186678)
wa89 = [r for r in used["WA"] if r["a"] == "8" and r["b"] == "9"][0]
ok("WA [8,9]: producer 201051 leaves, auditor 306744", wa89["producer_leaves"] == 201051 and wa89["auditor_leaves"] == 306744)

# ---------------------------------------------------------------- 3. the 60-profile scope
TAIL = "1/64rad"


def val(x):
    return None if x == TAIL else fr(x)   # None = the exact symbol '<= 1/64 rad'


orth = spec["orthants"]
ok("exactly 60 orthants", len(orth) == 60)
# every listed degree value is >= 9 > 1/64 rad (1/64 rad < 0.9 deg since pi > 3.125 = 3125/1000: 180/(64 pi) < 0.9)
ok("1/64 rad < 9 deg (180/(64*3.125) = 0.9)", F(180, 64) / F(3125, 1000) < 9)
for o in orth:
    g = [fr(x) for x in o["gen"]]
    ok("generator sorted non-increasing", all(g[i] >= g[i + 1] for i in range(len(g) - 1)))
    t = val(o["tail"])
    ok("tail below generator", t is None or t <= g[-1])
    ok("all degree values >= 9", min(g) >= 9 and (t is None or t >= 9))
ok("min y_1 is 19/2 (> CM9 width 9.026)", min(fr(o["gen"][0]) for o in orth) == F(19, 2))
# run-03 candidate cubes (claim_z95.json, claim_k3..k8.json at 1822393e): all tilts <= T,
# at most k tilts > 1/64 rad (k = 17: no count restriction)
CUBES = [("Z95", 17, F(19, 2)), ("K3", 3, F(1746, 100)), ("K4", 4, F(25, 2)), ("K5", 5, F(1118, 100)),
         ("K6", 6, F(104, 10)), ("K7", 7, F(10)), ("K8", 8, F(975, 100))]
for cid, k, T in CUBES:
    st = json.loads(show(PROD, PD + f"claim_{cid.lower()}.json"))["statement"]
    ok(f"cube {cid} threshold appears in its claim", (str(float(T)).rstrip("0").rstrip(".") in st))


def contained(o, k, T):
    g = [fr(x) for x in o["gen"]]
    t = val(o["tail"])
    ntilted_max = len(g) if t is None else 17
    return ntilted_max <= k and g[0] <= T and (t is None or t <= T)


top = {wn: fr(rows[-1]["b"]) for wn, rows in used.items()}
for o in orth:
    ok("orthant y_1 within its weight's certified range", fr(o["gen"][0]) <= top[o["weight"]])
ymax = max(fr(o["gen"][0]) for o in orth)
ok("largest generator y_1 is 21", ymax == 21)

# E1 control (exact, metadata-level): some E1 square has unsigned tilt > 22.5 deg > 21 >= every y_1.
# tilt > 22.5 deg  <=>  min(|c|,|s|)/max(|c|,|s|) > tan(22.5 deg) = sqrt2 - 1, and sqrt2 - 1 < 4143/10000
# because (14143/10000)^2 > 2.  Hence E1 lies outside all sixty (down-closed) orthants.
ok("sqrt2 < 14143/10000", F(14143, 10000) ** 2 > 2)
e1sq = json.loads(show(E1SRC, "teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"))["squares"]
ok("E1 has 17 squares with exact unit rotations", len(e1sq) == 17 and all(fr(q["cos"]) ** 2 + fr(q["sin"]) ** 2 == 1 for q in e1sq))
big = sum(1 for q in e1sq if min(abs(fr(q["cos"])), abs(fr(q["sin"]))) > F(4143, 10000) * max(abs(fr(q["cos"])), abs(fr(q["sin"]))))
ok("E1 has a square of tilt > 22.5 deg, so it is outside every orthant", big >= 1 and F(45, 2) > ymax)

new, old = [], []
for i, o in enumerate(orth):
    inside = [cid for cid, k, T in CUBES if contained(o, k, T)]
    rec = {"index": i, "weight": o["weight"], "gen": o["gen"], "tail": o["tail"], "note": o["note"],
           "inside_run03_cube": inside}
    (old if inside else new).append(rec)
ok("38 orthants not contained in any run-03 cube", len(new) == 38)
ok("22 orthants contained in some run-03 cube", len(old) == 22)

# ---------------------------------------------------------------- output
out = {
    "generated_by": "teams/team-a/runs/20260924-06/zb-consolidate/zb_consolidate.py",
    "commits": {"producer_and_audit_release": PROD, "team_a_head_pin": HEADPIN, "master_review": MAIN,
                "e1_source": E1SRC},
    "load_bearing_files": files,
    "audit_files": afiles,
    "audit_cert_archive": {"sha256sums_file": AD + "certs/SHA256SUMS", "files_checked": nsum},
    "master_inputs_sha256": master_inputs,
    "e1_sha256": e1,
    "foundations": found,
    "frozen_claim_missing_evidence_paths": missing_evidence,
    "bins_used": used,
    "leaf_totals": tot,
    "orthants_new_vs_run03": new,
    "orthants_inside_run03_cube": old,
    "checks_passed": len(checks),
}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1, sort_keys=True)
    f.write("\n")

print(f"release {PROD[:8]} (unchanged at {HEADPIN[:8]}); master review {MAIN[:8]}")
print(f"load-bearing files hashed: {len(files)}; audit pins matched: {sum(1 for x in files if x['audit_pin_prefix'])}/9")
print(f"audit certificate files matching SHA256SUMS: {nsum}; master inputs byte-identical: 3/3; E1 sha {e1[:16]}")
print(f"bins used: WA {tot['WA']['bins']} (producer {tot['WA']['producer_leaves']} / auditor {tot['WA']['auditor_leaves']} leaves), "
      f"WB {tot['WB']['bins']} (producer {tot['WB']['producer_leaves']} / auditor {tot['WB']['auditor_leaves']} leaves)")
print(f"orthants: {len(orth)}; not in any run-03 cube: {len(new)}; inside some run-03 cube: {len(old)}")
print(f"frozen claim_zb evidence paths absent from the release tree: {len(missing_evidence)}")
print(f"checks passed: {len(checks)}")
print("ZB CONSOLIDATION: ALL CHECKS PASS")

# ---------------------------------------------------------------- 4. consistency of claim_zb_v2.json
CV2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "claim_zb_v2.json")
if os.path.exists(CV2):
    cv = json.load(open(CV2))
    ok("v2 status", cv["status"] == "candidate-master-integration-pending")
    ok("v2 producer commit", cv["producer_commit"] == PROD and cv["independent_audit"]["commit"] == PROD)
    ok("v2 supersedes frozen claim hash", cv["supersedes"]["sha256"] == H["claim_zb.json"])
    ok("v2 pins complete and equal", {p: v["sha256"] for p, v in cv["pins"].items()} == {f["path"]: f["sha256"] for f in files})
    ok("v2 audit pins equal", cv["audit_file_pins"] == {f["path"]: f["sha256"] for f in afiles})
    ok("v2 spec hash and count", cv["scope"]["spec"]["sha256"] == H["r04/spec_ZB.json"] and cv["scope"]["spec"]["orthant_count"] == 60)
    ok("v2 new list", [int(s.split()[0][1:]) for s in cv["scope"]["new_relative_to_run03_cubes"]["orthants"]] == [o["index"] for o in new])
    ok("v2 leaf totals", cv["independent_audit"]["independent_certification"]["WA"]["leaves"] == tot["WA"]["auditor_leaves"]
       and cv["independent_audit"]["independent_certification"]["WB"]["leaves"] == tot["WB"]["auditor_leaves"])
    ok("v2 master inputs", cv["master_review"]["inputs_sha256"] == master_inputs and cv["e1_control"]["sha256"] == e1)
    ok("v2 foundation pins", cv["dependencies"]["foundation_pins"] == {f"{f['commit']}:{f['path']}": f["sha256"] for f in found})
    print(f"claim_zb_v2.json consistent with recomputation ({len(checks)} checks in total)")
    print("ZB CLAIM V2: CONSISTENT")
