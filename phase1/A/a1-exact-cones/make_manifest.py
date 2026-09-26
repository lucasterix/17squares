"""Write MANIFEST.json with SHA-256 of every certificate / witness / script in this directory (+ shared e1_exact.json)."""
import hashlib, json, os, time
D = os.path.dirname(os.path.abspath(__file__))
files = sorted(f for f in os.listdir(D) if os.path.isfile(os.path.join(D, f)) and not f.startswith(".")
               and f not in ("MANIFEST.json",) and not f.endswith(".pyc"))
man = {"generated": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "directory": D, "files": {}}
for f in files:
    b = open(os.path.join(D, f), "rb").read()
    man["files"][f] = {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
sh = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
b = open(sh, "rb").read()
man["shared"] = {sh: {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}}
man["roles"] = {
    "e1_exact.json": "exact E1 data in K (= phase1/shared/e1_exact.json)",
    "inventory.json": "exact contact inventory (zeros exact in K, certified bounds)",
    "certs_B.json": "zero-cone certificates, chart B, 32 derivative-distinct branches (128 raw)",
    "cones_extra.json": "chart A ray certificates (32) + exact nonzero cone directions for B-noS4/B-noS13/B-noshelf (32 each)",
    "hessian_distinct.json": "first- vs second-order distinct branch counts",
    "reconcile_full.json": "FLOAT reconciliation of the full 17-square stress with probe-local-e1",
    "kappa_float_B.json": "FLOAT face-LP moduli of chart B",
    "check_certs.py": "independent checker (exit 0 iff all pass and all negative controls rejected)",
    "check.log": "last checker run",
}
open(os.path.join(D, "MANIFEST.json"), "w").write(json.dumps(man, indent=1))
print("MANIFEST.json:", len(files), "files")
