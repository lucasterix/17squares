"""Task 3: version matching of the shared inputs and of the replayed artifacts.

(1) Shared archive inputs (TOKEN_STRUCTURE.tex, family-C and xaudit-C reports, master r2 review with the
    boundary-column lemma, SAME_CELL.tex and SC1 certificates, AH1/CF1 source) are byte-identical at the
    migration baseline c317736, at the wave-2 input 8a8f82d and at c6f8e6f, and in the worktree.
(2) Route documents and verifiers at c6f8e6f equal the worktree copies that the adversaries audited.
(3) Certificates: the adversary-pinned SHA-256 values (JX: ax_cert_hashes.json; joint-lp: prefixes quoted in
    its RESULT.md) equal the current local files; the large sets kept out of Git equal LARGE_CERT_MANIFEST.json;
    Git-tracked certificate sets equal their c6f8e6f blobs.

Git is used read-only (git show, git ls-tree).  Replay: /opt/homebrew/bin/python3 check_versions.py
Expected last line: VERSIONS: ALL PASS
"""
import hashlib
import json
import os
import subprocess
import sys

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
ROOT = subprocess.run([GIT, "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
RUN = "teams/team-a/runs/20260923-01/"
results = []


def check(name, ok, detail=""):
    results.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


def git_blob(commit, path):
    r = subprocess.run([GIT, "-C", ROOT, "show", f"{commit}:{path}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def sha(b):
    return hashlib.sha256(b).hexdigest()


def local(path):
    p = os.path.join(ROOT, path)
    return open(p, "rb").read() if os.path.exists(p) else None


def ls_tree(commit, path):
    r = subprocess.run([GIT, "-C", ROOT, "ls-tree", "-r", "--name-only", commit, path], capture_output=True, text=True)
    return [x for x in r.stdout.splitlines() if x]


# (1) shared archive inputs
A = "archive/packing17_proof_7pc6f5x7/"
shared = [
    A + "responses/master-parallel-20260922/TOKEN_STRUCTURE.tex",
    A + "responses/r3_20260922/family-C/REPORT.md",
    A + "responses/r3_20260922/xaudit-family-C/REPORT.md",
    A + "responses/r3_20260922/xaudit-family-C/myR.py",
    A + "reviews/master_parallel_audit_r2_20260922/REPORT.md",
    A + "responses/r3_20260922/family-B/SAME_CELL.tex",
    A + "responses/r3_20260922/family-B/exact_core.py",
    A + "responses/r3_20260922/family-B/checker.py",
]
shared += [A + "responses/r3_20260922/family-B/" + f"cert_k{k}r{r}.jsonl" for k in range(4) for r in range(4)]
summary = {}
for p in shared:
    hs = {c: (sha(git_blob(c, p)) if git_blob(c, p) is not None else None) for c in ("c317736", "8a8f82d", "c6f8e6f")}
    lw = local(p)
    hs["worktree"] = sha(lw) if lw is not None else None
    same = len(set(hs.values())) == 1 and None not in hs.values()
    summary[p] = hs["c6f8e6f"]
    check(f"archive input unchanged c317736 = 8a8f82d = c6f8e6f = worktree: {p.split('/')[-1]}"
          + ("" if "cert_k" not in p else f" ({p.split('/')[-2]})"), same, hs["c6f8e6f"][:12] if same else str(hs))
check("TOKEN_STRUCTURE.tex sha256 prefix equals chain-audit's 4fd26bc29bda",
      summary[shared[0]].startswith("4fd26bc29bda"), summary[shared[0]][:16])
ts = git_blob("c6f8e6f", shared[0]).decode()
check("TOKEN_STRUCTURE.tex at c6f8e6f contains the lem:gaps repair (E subset [0,L])",
      r"open interval $E\subset[0,L]$" in ts)

# (2) route documents and verifiers: c6f8e6f vs worktree
route_files = []
for d in ("joint-x-decide", "joint-lp-decide", "core-plus-x"):
    for f in ls_tree("c6f8e6f", RUN + d + "/"):
        if f.endswith((".md", ".py", ".json")) and "/cert" not in f and "/runs/" not in f.replace(RUN, ""):
            route_files.append(f)
diff = [f for f in route_files if sha(git_blob("c6f8e6f", f)) != (sha(local(f)) if local(f) is not None else None)]
check(f"route documents/verifiers/claims at c6f8e6f equal the worktree ({len(route_files)} files)", not diff, str(diff[:5]))

# (3a) JX: adversary-pinned hashes (xaudit-joint-x-decide/ax_cert_hashes.json)
pin = json.load(open(os.path.join(ROOT, RUN + "xaudit-joint-x-decide/ax_cert_hashes.json")))
for key in ("certs", "certs_alt", "certs_R"):
    files = pin[key]["files"]
    bad = []
    for fn, h in files.items():
        b = local(RUN + "joint-x-decide/" + key + "/" + fn)
        if b is None or sha(b) != h:
            bad.append(fn)
    check(f"JX {key}: {len(files)} files equal the adversary-pinned SHA-256", not bad, str(bad[:4]))
for fn, h in pin["producer_text_files"].items():
    b = git_blob("c6f8e6f", RUN + "joint-x-decide/" + fn)
    check(f"JX {fn} at c6f8e6f equals the adversary-pinned SHA-256", b is not None and sha(b) == h)
for key in ("certs", "certs_alt"):
    tracked = [f for f in ls_tree("c6f8e6f", RUN + "joint-x-decide/" + key + "/")]
    bad = [f for f in tracked if sha(git_blob("c6f8e6f", f)) != sha(local(f))]
    check(f"JX {key}: Git-tracked at c6f8e6f ({len(tracked)} files) and equal to worktree", tracked and not bad, str(bad[:3]))

# (3b) joint-lp: prefixes quoted by its adversary
for rel, pref in (("JOINT_BUDGET.md", "63ba0e4c"), ("verify_certs.py", "b6c4510f")):
    b = git_blob("c6f8e6f", RUN + "joint-lp-decide/" + rel)
    check(f"joint-lp {rel} at c6f8e6f matches adversary-pinned prefix {pref}", b is not None and sha(b).startswith(pref),
          sha(b)[:12] if b else "missing")

# (3c) large certificate sets vs manifest
man = json.load(open(os.path.join(ROOT, RUN + "LARGE_CERT_MANIFEST.json")))
bad, missing = [], []
for rel, meta in man["files"].items():
    b = local(RUN + rel)
    if b is None:
        missing.append(rel)
    elif sha(b) != meta["sha256"] or len(b) != meta["bytes"]:
        bad.append(rel)
check(f"LARGE_CERT_MANIFEST: {len(man['files'])} local files present and equal (sha256, bytes)", not bad and not missing,
      f"bad={bad[:3]} missing={missing[:3]}")
jlp11 = man["files"].get("joint-lp-decide/certs/const11.jsonl.gz", {}).get("sha256", "")
check("joint-lp certs/const11 in manifest matches adversary-quoted prefix 18174", jlp11.startswith("18174"), jlp11[:12])
patch = [v["sha256"] for k, v in man["files"].items() if k.startswith("joint-lp-decide/certs_patch/")]
check("joint-lp certs_patch in manifest contains the adversary-quoted prefix 9ff2a357", any(h.startswith("9ff2a357") for h in patch),
      str([h[:10] for h in patch]))

# (3d) core-plus-x cert2: Git-tracked at c6f8e6f and equal to worktree
tracked = ls_tree("c6f8e6f", RUN + "core-plus-x/cert2/")
bad = [f for f in tracked if local(f) is None or sha(git_blob("c6f8e6f", f)) != sha(local(f))]
check(f"core-plus-x cert2: {len(tracked)} Git-tracked files equal the worktree", tracked and not bad, str(bad[:3]))

ok = all(r["ok"] for r in results)
json.dump({"results": results, "all_pass": ok}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_versions.json"), "w"), indent=1)
print("VERSIONS: ALL PASS" if ok else "VERSIONS: FAILURES PRESENT")
sys.exit(0 if ok else 1)
