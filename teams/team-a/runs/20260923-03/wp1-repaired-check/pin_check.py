#!/usr/bin/env python3
"""Item 1 (wp1-repaired-check): check every MANIFEST_WP147.json pin against git blobs.

Own code (Team A). Reads blobs with read-only `git show <commit>:<path>` only.
Checks for each manifest file entry:
  - blob at 65d74da exists, sha256 and byte length equal the manifest;
  - lf_only claim (no CR byte) holds;
  - if committed_at is given, the blob at that commit (path or explicit path
    after ':') has sha256 == committed_blob_sha256 == sha256.
For external_read_only entries: blob at master commits 04b96a7 and 00050cf.
Also: the manifest itself is hashed and every wpoint file NOT in the manifest is listed
(information: unpinned files).
Replay (from worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp1-repaired-check/pin_check.py
Expected final line: PIN CHECK: <n> checks, 0 failures
"""
import hashlib, json, subprocess, sys

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
PROD = "65d74da"
MASTERS = ["04b96a7", "00050cf"]
BASE = "teams/team-b/runs/20260922-01/wpoint/"


def blob(commit, path):
    r = subprocess.run([GIT, "show", f"{commit}:{path}"], capture_output=True)
    if r.returncode != 0:
        return None
    return r.stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    checks = 0
    fails = []

    def check(cond, msg):
        nonlocal checks
        checks += 1
        if not cond:
            fails.append(msg)
        print(("ok   " if cond else "FAIL ") + msg)

    mb = blob(PROD, BASE + "MANIFEST_WP147.json")
    check(mb is not None, "manifest present at 65d74da")
    print("manifest sha256", sha(mb), "bytes", len(mb))
    man = json.loads(mb)
    listed = set()
    for e in man["files"]:
        p = e["path"]
        listed.add(p)
        b = blob(PROD, p)
        check(b is not None, f"{p}: blob exists at {PROD}")
        if b is None:
            continue
        check(sha(b) == e["sha256"], f"{p}: sha256 {sha(b)[:12]} == manifest {e['sha256'][:12]}")
        check(len(b) == e["bytes"], f"{p}: bytes {len(b)} == {e['bytes']}")
        if e.get("lf_only"):
            check(b"\r" not in b, f"{p}: LF only")
        ca = e.get("committed_at")
        if ca:
            if ":" in ca:
                c, rel = ca.split(":", 1)
                cp = BASE + rel
            else:
                c, cp = ca, p
            cb = blob(c, cp)
            check(cb is not None, f"{p}: blob exists at committed_at {c[:7]}:{cp.split('/')[-1]}")
            if cb is not None:
                check(sha(cb) == e["committed_blob_sha256"] == e["sha256"],
                      f"{p}: committed blob sha == committed_blob_sha256 == sha256")
    for e in man.get("external_read_only", []):
        for m in MASTERS:
            b = blob(m, e["path"])
            if b is None:
                print(f"info {e['path']}: absent at {m}")
                continue
            check(sha(b) == e["sha256"], f"{e['path']} @ {m}: sha256 {sha(b)[:12]} == manifest {e['sha256'][:12]}")
    # unpinned files (information)
    r = subprocess.run([GIT, "ls-tree", "-r", "--name-only", PROD, BASE], capture_output=True, text=True)
    allf = [x for x in r.stdout.split("\n") if x]
    unp = [x for x in allf if x not in listed and not x.endswith("MANIFEST_WP147.json")]
    print(f"info: {len(allf)} files under wpoint at {PROD}; {len(unp)} not pinned by the manifest (legacy/discovery, not load-bearing unless named below)")
    for x in unp:
        if any(k in x for k in ("WP147", "wp_verify", "wp_recheck", "test_v2", "WP_L1176")):
            print("  UNPINNED load-bearing-looking:", x)
    # key pins from the brief
    v2 = blob(PROD, BASE + "wp_verify_v2.py")
    check(sha(v2).startswith("67d20201") and sha(v2).endswith("f068"), "brief pin wp_verify_v2.py 67d20201...f068")
    c = blob(PROD, BASE + "certs/WP_L1176_256.txt")
    check(sha(c).startswith("b91dc884"), "brief pin certificate b91dc884...")
    print(f"PIN CHECK: {checks} checks, {len(fails)} failures")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
