"""p2-s12c-slide4: MANIFEST.json with SHA-256 of every certificate, data product, input, code and log file."""
import hashlib, json, os, time
root = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12c-slide4"
out = {"label": "p2-s12c-slide4", "generated": time.strftime("%Y-%m-%d %H:%M:%S"), "files": {}}
for d in ("cert", "inputs", "code", "logs", "tex", "data"):
    p = os.path.join(root, d)
    if not os.path.isdir(p):
        continue
    for fn in sorted(os.listdir(p)):
        f = os.path.join(p, fn)
        if os.path.isfile(f) and not fn.endswith(".pyc"):
            out["files"][d + "/" + fn] = {"sha256": hashlib.sha256(open(f, "rb").read()).hexdigest(), "bytes": os.path.getsize(f)}
for fn in ("STATE.md", "RESULT.md"):
    f = os.path.join(root, fn)
    if os.path.isfile(f):
        out["files"][fn] = {"sha256": hashlib.sha256(open(f, "rb").read()).hexdigest(), "bytes": os.path.getsize(f)}
out["external_inputs"] = {
    "phase1/shared/e1_exact.json": "c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b",
    "phase2/S1/s12b-types/data/final_bins_r0.03_L4.npz (copied to inputs/)": "f3c85de92ed3ef427a47685a5cfd978c72ee08bdf1b718f00c77322783330888"}
json.dump(out, open(os.path.join(root, "MANIFEST.json"), "w"), indent=1)
print(len(out["files"]), "files")
