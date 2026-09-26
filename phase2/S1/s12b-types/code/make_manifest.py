"""p2-s12b-types: write MANIFEST.json with the SHA-256 of every file under code/, data/, logs/, tex/, inputs/ and the
top-level STATE.md / RESULT.md, plus the read-only external inputs that were used (by absolute path)."""
import hashlib, json, os, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
EXTERNAL = [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/check_exact.py",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/check2_vertex.py",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/search_bb.py",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/search_slot.py",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/combin.py",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/e1arb.py",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/d4_arb.py",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/growth_dir.jsonl",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/typemargins.jsonl",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/local_e1_v2.tex",
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


files = {}
for sub in ("code", "data", "logs", "tex", "inputs"):
    for dp, dn, fn in os.walk(os.path.join(ROOT, sub)):
        dn[:] = [d for d in dn if d not in ("__pycache__",)]
        for f in sorted(fn):
            p = os.path.join(dp, f)
            files[os.path.relpath(p, ROOT)] = dict(sha256=sha(p), bytes=os.path.getsize(p))
for f in ("STATE.md", "RESULT.md"):
    p = os.path.join(ROOT, f)
    if os.path.exists(p):
        files[f] = dict(sha256=sha(p), bytes=os.path.getsize(p))
ext = {p: dict(sha256=sha(p), bytes=os.path.getsize(p)) for p in EXTERNAL if os.path.exists(p)}
json.dump(dict(label="p2-s12b-types", generated=time.strftime("%Y-%m-%d %H:%M:%S %Z"), root=ROOT, files=files,
               external_read_only_inputs=ext), open(os.path.join(ROOT, "MANIFEST.json"), "w"), indent=1)
print("MANIFEST.json: %d files, %d external inputs" % (len(files), len(ext)))
