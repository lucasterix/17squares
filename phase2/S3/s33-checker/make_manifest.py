"""MANIFEST.json for p2-s33-checker: SHA-256 of every own file (sources, scripts, logs, outputs, tex) and of every
external input that was read (certificates, E1 data, a1b export, a2 Hessian files, configurations, A3 outputs used
only for the comparison table)."""
import hashlib, json, os, glob, time

ROOT = os.path.dirname(os.path.abspath(__file__))
A2 = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius"
A3 = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


own = {}
for pat in ["rust/src/*.rs", "rust/Cargo.toml", "rust/Cargo.lock", "run_all.sh", "run_extra.sh", "run_hess.sh", "neg_inputs/*.json", "logs/attempt1/*", "make_manifest.py",
            "compare/*.py", "compare/*.csv", "compare/*.md", "compare/*.json", "out/*.json", "logs/*.log", "logs/*.txt",
            "logs/*.out", "tex/*.tex", "tex/*.pdf", "STATE.md", "RESULT.md", "rust/target/release/s33check"]:
    for p in sorted(glob.glob(os.path.join(ROOT, pat))):
        own[os.path.relpath(p, ROOT)] = sha(p)
ext = [
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json.sha256",
    "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/rows_exact_Bprime.json",
    A2 + "/genuine_configs.json", A2 + "/check_a2_result.json",
] + sorted(glob.glob(A2 + "/bootstrap_*.json")) + sorted(glob.glob(A2 + "/hess_bounds_*.json")) + \
    sorted(glob.glob(A2 + "/hess_signed_*.json")) + sorted(glob.glob(A3 + "/out/replay_*.json"))
external = {p: sha(p) for p in ext}
m = dict(label="p2-s33-checker", created=time.strftime("%Y-%m-%d %H:%M:%S %Z"),
         note="own files relative to this directory; external inputs read-only (absolute paths)",
         files=own, external_inputs=external)
open(os.path.join(ROOT, "MANIFEST.json"), "w").write(json.dumps(m, indent=1, sort_keys=True))
print("MANIFEST.json: %d own files, %d external inputs, sha256 %s" % (len(own), len(external), sha(os.path.join(ROOT, "MANIFEST.json"))))
