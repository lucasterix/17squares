"""p2-s1-scout: MANIFEST.json with SHA-256 of every file in the agent directory (code, data, logs, docs) and of the
external read-only inputs used."""
import os, json, hashlib, time
ROOT = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout"
EXT = ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/rows_exact_Bprime.json",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/chart.py",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/inventory.json",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/moduli_Bprime.json",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius/hess_bounds_1_100.json",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius/hess_bounds_17_1000.json",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a5-review/a5_model.py",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a5-review/a5_break.py",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/PROGRESS-a7356c5cb46397564.md",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius/hessbox.py",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius/a2common.py",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/slot_exact.tex",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/kfield.py",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b3-max-tilt/pocket_theorem.tex",
       "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/PLAN.md"]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


files = {}
for d, _, fs in os.walk(ROOT):
    if "__pycache__" in d:
        continue
    for f in sorted(fs):
        p = os.path.join(d, f)
        if f == "MANIFEST.json":
            continue
        files[os.path.relpath(p, ROOT)] = dict(sha256=sha(p), bytes=os.path.getsize(p))
ext = {p: dict(sha256=sha(p), bytes=os.path.getsize(p)) for p in EXT if os.path.exists(p)}
json.dump(dict(label="p2-s1-scout", generated=time.strftime("%Y-%m-%d %H:%M:%S"), status="all data FLOAT",
               files=files, external_inputs_readonly=ext), open(os.path.join(ROOT, "MANIFEST.json"), "w"), indent=1)
print("MANIFEST: %d files, %d external" % (len(files), len(ext)))
