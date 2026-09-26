"""p2-s12a-strut4: write MANIFEST.json (SHA-256 of every certificate, witness, data product, code, log, tex)."""
import hashlib, json, os, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROLE = {
    "cert/cert_D02.npz": "CERTIFICATE D02 (delta=1/50, umin=-4/25, full angle); check1+check2 exit 0",
    "cert/cert_D03.npz": "CERTIFICATE D03 (delta=3/100, umin=-4/25, theta in [13/25,123/100]); check1+check2 exit 0",
    "data/witness_d03u18.json": "WITNESS (negative control): relaxed-model configuration, delta .03, umin -.18, h<3/2",
}
out = {"task": "p2-s12a-strut4", "written": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "files": {}}
for sub in ("cert", "data", "code", "tex", "logs"):
    d = os.path.join(ROOT, sub)
    for fn in sorted(os.listdir(d)):
        p = os.path.join(d, fn)
        if not os.path.isfile(p) or fn.endswith((".aux", ".log.tmp")):
            continue
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        rel = f"{sub}/{fn}"
        role = ROLE.get(rel, {"cert": "certificate/scaling/tamper product", "data": "FLOAT data product",
                              "code": "code", "tex": "manuscript", "logs": "log"}[sub])
        if rel.startswith("cert/tamper_"):
            role = "tampered certificate (negative control; both checkers exit 1)"
        out["files"][rel] = {"sha256": h, "bytes": os.path.getsize(p), "role": role}
e1 = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
out["inputs"] = {"e1_exact.json": hashlib.sha256(open(e1, "rb").read()).hexdigest()}
json.dump(out, open(os.path.join(ROOT, "MANIFEST.json"), "w"), indent=1)
print(len(out["files"]), "files hashed")
