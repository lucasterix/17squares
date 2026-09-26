"""Write MANIFEST.json: sha256 of every file in this directory (recursively, except __pycache__ and build aux)."""
import os, json, hashlib, time
HERE = os.path.dirname(os.path.abspath(__file__))
out = dict(generated=time.strftime("%Y-%m-%d %H:%M:%S"), dir=HERE, files={})
for root, dirs, files in os.walk(HERE):
    dirs[:] = [d for d in dirs if d != "__pycache__"]
    for f in sorted(files):
        if f == "MANIFEST.json" or f.startswith("_neg_"):
            continue
        p = os.path.join(root, f)
        rel = os.path.relpath(p, HERE)
        out["files"][rel] = dict(sha256=hashlib.sha256(open(p, "rb").read()).hexdigest(), bytes=os.path.getsize(p))
# external inputs (read-only)
EXT = ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/chart.py",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/kfield.py",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/inventory.json",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/moduli_Bprime.json",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/rows_exact_Bprime.json",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/certs_Bprime.json"]
out["external_inputs"] = {p: hashlib.sha256(open(p, "rb").read()).hexdigest() for p in EXT}
json.dump(out, open(os.path.join(HERE, "MANIFEST.json"), "w"), indent=1)
print("MANIFEST.json: %d files, %d external inputs" % (len(out["files"]), len(out["external_inputs"])))
