"""rd_run.py -- run rd_cert.certify_bin jobs in parallel and store one JSON per job in certs/.
Usage: python3 rd_run.py JOBS.txt NPROC
JOBS.txt lines:  NAME  WEIGHT.json  a  b  theta  [xlo xhi]      (# comments allowed)
Each job's JSON records the weight sha256, the bin, theta, the pin interval (if any), PASS/FAIL,
the number of exactly verified leaves and a hash of the accepted leaf sequence (deterministic)."""
import sys, os, json, time, hashlib
from fractions import Fraction as Fr
from multiprocessing import Pool
from rd_cert import load_weight, certify_bin
from rd_kernel import to_float_weight

def job(args):
    name, wfn, a, b, th, pin = args
    out = os.path.join("certs", name + ".json")
    if os.path.exists(out):
        J = json.load(open(out))
        if J.get("status") in ("PASS", "FAIL"):
            return name, J["status"], "cached"
    X, J = load_weight(wfn)
    Xf = to_float_weight(X)
    t0 = time.time()
    r = certify_bin(X, Xf, Fr(a), Fr(b), Fr(th), pin=(pin and (Fr(pin[0]), Fr(pin[1]))))
    r["seconds"] = round(time.time() - t0, 1)
    r["weight_file"] = wfn
    r["weight_sha256"] = hashlib.sha256(open(wfn, "rb").read()).hexdigest()
    r["pin"] = pin
    json.dump(r, open(out, "w"), indent=1)
    return name, r["status"], r["seconds"]

if __name__ == "__main__":
    jobs = []
    for line in open(sys.argv[1]):
        line = line.split("#")[0].split()
        if not line:
            continue
        name, wfn, a, b, th = line[:5]
        pin = line[5:7] if len(line) >= 7 else None
        jobs.append((name, wfn, a, b, th, pin))
    os.makedirs("certs", exist_ok=True)
    with Pool(int(sys.argv[2])) as P:
        for name, st, sec in P.imap_unordered(job, jobs):
            print(f"{name}: {st} ({sec})", flush=True)
