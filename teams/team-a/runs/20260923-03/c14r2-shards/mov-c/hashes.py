"""hashes.py -- sha256 of every file in certs/ (new vs hard-linked) and of the helper code."""
import hashlib, os
H = os.path.dirname(os.path.abspath(__file__))
linked = set(l.split()[1][6:] for l in open(os.path.join(H, "LINKED_SHA256.txt")) if l.strip())
new, tot = [], 0
for f in sorted(os.listdir(os.path.join(H, "certs"))):
    if f in linked: continue
    p = os.path.join(H, "certs", f); b = open(p, "rb").read(); tot += len(b)
    new.append(f"{hashlib.sha256(b).hexdigest()}  certs/{f}")
open(os.path.join(H, "NEW_CERTS_SHA256.txt"), "w").write("\n".join(new) + "\n")
code = []
for f in ("discover.py", "discover3.py", "plan.py", "preview.py", "closure_split.py", "e1_control.py", "hashes.py"):
    code.append(f"{hashlib.sha256(open(os.path.join(H, f), 'rb').read()).hexdigest()}  {f}")
open(os.path.join(H, "NEW_CODE_SHA256.txt"), "w").write("\n".join(code) + "\n")
print("new cert files", len(new), "bytes", tot)
