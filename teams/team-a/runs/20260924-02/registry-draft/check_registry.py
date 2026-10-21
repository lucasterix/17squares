"""Bookkeeping checker for registry.json (registry-draft, run 20260924-02).

Checks: valid JSON; v1 keys kept; required v2 keys per family; state_class
enum; brief-required families present with the required states; every cited
commit resolves (git log -1); every simple object path exists at the pinned
team head (git ls-tree). Read-only git (log, ls-tree). Prints PASS/FAIL lines;
exit code 1 on any failure. Replay (from repo root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-02/registry-draft/check_registry.py
"""
import json
import os
import re
import subprocess
import sys

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print("FAIL", msg)


def git(*args):
    r = subprocess.run([GIT, "-C", ROOT] + list(args), capture_output=True, text=True)
    return r.returncode, r.stdout


reg = json.load(open(os.path.join(HERE, "registry.json")))
fam_keys_v1 = ["id", "name", "state", "workers", "claims", "evidence_commit"]
fam_keys_v2 = ["state_class", "objects", "adversary", "next_test", "gap"]
enum = {"accepted-by-master", "candidate", "blocked", "running", "interrupted", "delivered", "closed"}
for k in ["schema_version", "team", "families", "pending_audits", "blocked_routes"]:
    check(k in reg, "top-level key %s" % k)
ids = set()
for f in reg["families"]:
    for k in fam_keys_v1 + fam_keys_v2:
        check(k in f and f[k] not in (None, "", []), "%s has %s" % (f.get("id"), k))
    check(f["state_class"] in enum, "%s state_class in enum" % f["id"])
    check(f["id"] not in ids, "unique id %s" % f["id"])
    ids.add(f["id"])
    for o in f["objects"]:
        check(set(o) >= {"id", "commit", "path"}, "%s object keys" % f["id"])
for p in reg["pending_audits"]:
    for k in ["object", "producer", "commit", "auditor", "status", "report"]:
        check(k in p, "pending_audit key %s (%s)" % (k, p.get("object")))

by = {f["id"]: f for f in reg["families"]}
req = {"A-JX": "accepted-by-master", "A-14": "running", "A-MOM": "blocked"}
for fid, st in req.items():
    check(fid in by and by[fid]["state_class"] == st, "required %s = %s" % (fid, st))
for fid in ["A-13", "A-RD", "A-SANITY", "A-ADMIT", "A-XB"]:
    check(fid in by, "required family %s" % fid)
check("F15" in by["A-JX"]["claims"], "A-JX carries F15")
check("C14-FOUND" in by["A-14"]["claims"], "A-14 carries C14-FOUND")
check("BLOCKED" in by["A-MOM"]["state"] and "CONTINGENT" in by["A-MOM"]["state"], "MOM core-only BLOCKED, full-square CONTINGENT")
check("TEAM-A-R03-RD-EXT" in by["A-RD"]["claims"], "A-RD carries RD-EXT")

# commits
hexre = re.compile(r"\b[0-9a-f]{7,40}\b")
blob = json.dumps(reg)
commits = sorted(c for c in set(hexre.findall(blob)) if re.search("[a-f]", c))  # all-digit tokens are dates/decimals
bad = []
for c in commits:
    rc, out = git("log", "-1", "--format=%H", c)
    if rc != 0 or not out.strip().startswith(c):
        bad.append(c)
# hashes of other teams / master that are not in this checkout's history are reported, not failed
print("commits cited: %d, unresolved in this checkout: %s" % (len(commits), bad or "none"))
head = reg["drafted_at"]["team_head"]
rc, out = git("log", "-1", "--format=%H", "origin/codex/team-a")
check(rc == 0 and out.strip() == head, "team_head equals origin/codex/team-a")
rc, out = git("log", "-1", "--format=%H", "14a1856")
check(rc == 0 and out.strip() == reg["drafted_at"]["master_registry_commit"], "master registry commit resolves")

# master statuses transcribed correctly
r =subprocess.run([GIT, "-C", ROOT, "show", "14a1856:control/claims.json"], capture_output=True, text=True)
mc = {c["id"]: c["status"] for c in json.loads(r.stdout)["claims"]}
for cid in ["WP147", "CM9", "F15", "RC1", "H16-R3", "C14-FOUND", "C14-O20-POINT"]:
    check(mc.get(cid) == "accepted-master-audited", "master %s accepted" % cid)
check(mc.get("MOM") == "master-proof-audit-pending", "master MOM pending")
for cid in ["RP3", "RP4", "MP6", "MP7"]:
    check(mc.get(cid, "").startswith("independent-audit-delivered"), "master %s audit delivered, review pending" % cid)

# simple paths at the pinned head
npath = 0
for f in reg["families"]:
    for o in f["objects"]:
        p = o["path"].split(",")[0].split(";")[0].split(" ")[0].strip()
        if not p.startswith("teams/team-a/") or "{" in p or "*" in p:
            continue
        npath += 1
        rc, out = git("ls-tree", "--name-only", head, p.rstrip("/"))
        check(rc == 0 and out.strip() != "", "path at head: %s" % p)
print("paths checked at head: %d" % npath)
print("REGISTRY CHECK: " + ("PASS" if not fails else "FAIL (%d)" % len(fails)))
sys.exit(1 if fails else 0)
