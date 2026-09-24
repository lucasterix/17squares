"""Item 1 of tls-fix-check: every file committed at ec6d3f2 under
teams/team-b/runs/20260924-05/tls/ is compared (sha256 of committed bytes via
git show / git ls-tree, read-only) with the working copy.  Also lists new files.
Replay: python teams/team-b/runs/20260924-06/tls-fix-check/identity_check.py
"""
import hashlib, subprocess, os, sys
COMMIT = "ec6d3f2"
DIR = "teams/team-b/runs/20260924-05/tls/"
root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip()
names = subprocess.run(["git", "ls-tree", "-r", "--name-only", COMMIT, DIR], capture_output=True, text=True, check=True, cwd=root).stdout.split("\n")
names = [n for n in names if n]
same, changed, missing = [], [], []
for n in names:
    blob = subprocess.run(["git", "show", f"{COMMIT}:{n}"], capture_output=True, check=True, cwd=root).stdout
    p = os.path.join(root, n)
    if not os.path.exists(p):
        missing.append(n); continue
    with open(p, "rb") as f:
        wc = f.read()
    hc, hw = hashlib.sha256(blob).hexdigest(), hashlib.sha256(wc).hexdigest()
    (same if hc == hw else changed).append((n, hc, hw))
committed = set(names)
new = []
for dp, dn, fn in os.walk(os.path.join(root, DIR)):
    for x in fn:
        rel = os.path.relpath(os.path.join(dp, x), root).replace("\\", "/")
        if rel not in committed:
            with open(os.path.join(dp, x), "rb") as f:
                new.append((rel, hashlib.sha256(f.read()).hexdigest()))
print("committed files:", len(names))
print("byte-identical:", len(same))
print("missing:", missing)
for n, hc, hw in changed:
    print("CHANGED", n, hc[:16], "->", hw[:16])
for n, h in sorted(new):
    print("NEW", n, h)
for n, hc, hw in same:
    if n.endswith("TLS.tex"):
        print("TLS.tex sha256", hw)
