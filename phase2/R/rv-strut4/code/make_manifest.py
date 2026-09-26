import hashlib, json, os, sys, time
root = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-strut4"
files = []
for dp, dn, fn in os.walk(root):
    for f in fn:
        p = os.path.join(dp, f)
        if f == "MANIFEST.json" or "__pycache__" in p:
            continue
        files.append({"path": os.path.relpath(p, root), "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "bytes": os.path.getsize(p)})
inputs = {}
S = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4"
for f in ("cert/cert_D02.npz", "cert/cert_D03.npz", "cert/cert_D03u18.npz", "cert/cert_D02u18.npz", "cert/tamper_TA.npz", "cert/tamper_TB.npz", "cert/tamper_TC.npz", "cert/tamper_TF.npz", "data/witness_d03u18.json", "code/check1.py", "code/check2.py", "tex/strut4_lemma.tex"):
    inputs[f] = hashlib.sha256(open(os.path.join(S, f), "rb").read()).hexdigest()
inputs["phase1/shared/e1_exact.json"] = hashlib.sha256(open("/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json", "rb").read()).hexdigest()
json.dump({"task": "rv-strut4", "written": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "files": sorted(files, key=lambda r: r["path"]), "inputs_reviewed": inputs}, open(os.path.join(root, "MANIFEST.json"), "w"), indent=1)
print(len(files), "files")
