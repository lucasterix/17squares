"""a4b-slot-exact: SHA-256 manifest of every file in this directory (recursively), plus the E1 input file."""
import hashlib, json, os, time

D = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact"
out = {"created": time.strftime("%Y-%m-%d %H:%M:%S"), "input": {}, "files": {}}
E1 = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
out["input"][E1] = hashlib.sha256(open(E1, "rb").read()).hexdigest()
for root, _, files in os.walk(D):
    if "__pycache__" in root:
        continue
    for f in sorted(files):
        p = os.path.join(root, f)
        if f == "MANIFEST.json":
            continue
        out["files"][os.path.relpath(p, D)] = dict(sha256=hashlib.sha256(open(p, "rb").read()).hexdigest(), bytes=os.path.getsize(p))
json.dump(out, open(os.path.join(D, "MANIFEST.json"), "w"), indent=1, sort_keys=True)
print("MANIFEST.json: %d files" % len(out["files"]))
