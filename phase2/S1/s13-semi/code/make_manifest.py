"""p2-s13-semi: MANIFEST.json with SHA-256 of every file in code/, data/, cert/, logs/, tex/ (+ read-only inputs)."""
import os, json, hashlib, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
INPUTS = ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/chart.py",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/kfield.py",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/inventory.json",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/rows_exact_Bprime.json",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/moduli_Bprime.json",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/growth_dir.jsonl",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/RESULT.md",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/tex/strut4_lemma.tex",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/RESULT.md",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/tex/type_forcing_003.tex",
          "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/local_e1_v2.tex"]


def h(p):
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            d.update(ch)
    return d.hexdigest()


files = {}
for sub in ("code", "data", "cert", "logs", "tex"):
    for dp, dn, fn in os.walk(os.path.join(ROOT, sub)):
        dn[:] = [x for x in dn if x != "__pycache__"]
        for f in sorted(fn):
            p = os.path.join(dp, f)
            files[os.path.relpath(p, ROOT)] = dict(sha256=h(p), bytes=os.path.getsize(p))
for f in ("STATE.md", "RESULT.md"):
    p = os.path.join(ROOT, f)
    if os.path.exists(p):
        files[f] = dict(sha256=h(p), bytes=os.path.getsize(p))
inputs = {p: dict(sha256=h(p), bytes=os.path.getsize(p)) for p in INPUTS if os.path.exists(p)}
json.dump(dict(label="p2-s13-semi", created=time.strftime("%Y-%m-%dT%H:%M:%S%z"), n_files=len(files), files=files,
               readonly_inputs=inputs), open(os.path.join(ROOT, "MANIFEST.json"), "w"), indent=1)
print("MANIFEST files", len(files), "inputs", len(inputs))
