"""Tamper controls for the pinned-replay pipeline (driver pin_replay.py + adversary kernel copy).
Builds modified copies of cert2/r1_jb under out/tamper/<case>/ (only domain.json and tasks_0000/0001 are needed
for the shard of task 0, but the whole directory is copied so links resolve), runs the driver on shard
tasks_0000.jsonl (task 0 only), expects a non-zero, non-pause exit, and deletes the copies.
Usage (from this directory): /opt/homebrew/bin/python3 pin_tamper.py   -> PIN_TAMPER PASSED
"""
import base64, json, os, shutil, subprocess, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "../../core-plus-x/cert2/r1_jb"))
PY = "/opt/homebrew/bin/python3"


def edit(path, tid, fn):
    lines = open(path).read().splitlines()
    out = []
    for line in lines:
        t = json.loads(line)
        if t["id"] == tid:
            fn(t)
        out.append(json.dumps(t))
    open(path, "w").write("\n".join(out) + "\n")


def trace_edit(t, f):
    tr = zlib.decompress(base64.b64decode(t["trace_z"])).decode()
    t["trace_z"] = base64.b64encode(zlib.compress(f(tr).encode())).decode()


def owner_file(d, tid):
    for fn in sorted(os.listdir(d)):
        if fn.startswith("tasks_"):
            for line in open(os.path.join(d, fn)):
                if json.loads(line)["id"] == tid:
                    return os.path.join(d, fn)


CASES = {
    "T1_trace_K_to_dot": (0, lambda t: trace_edit(t, lambda s: s.replace("K", ".", 1))),
    "T2_trace_drop_last": (0, lambda t: trace_edit(t, lambda s: s[:-1])),
    "T3_stats_plus_one": (0, lambda t: t["stats"].__setitem__("P1", t["stats"]["P1"] + 1)),
    "T4_child_box_changed": (1, lambda t: t["box1"].__setitem__(6, t["box1"][6] ^ 1)),
    "T5_listed_child_changed": (0, lambda t: t["children"][0][1].__setitem__(6, t["children"][0][1][6] ^ 1)),
}


def main():
    res = {}
    base = os.path.join(HERE, "out/tamper")
    os.makedirs(base, exist_ok=True)
    for name, (tid, fn) in CASES.items():
        d = os.path.join(base, name)
        shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(SRC, d)
        edit(owner_file(d, tid), tid, fn)
        ck = os.path.join(base, name + ".ckpt.jsonl")
        if os.path.exists(ck):
            os.remove(ck)
        p = subprocess.run([PY, os.path.join(HERE, "pin_replay.py"), d, "tasks_0000.jsonl", ck, "--procs", "2"],
                           capture_output=True, text=True)
        rec = json.loads(p.stdout.strip().splitlines()[-1]) if p.stdout.strip() else {}
        res[name] = {"exit": p.returncode, "status": rec.get("status"), "failures": rec.get("failures"),
                     "kill_count_mismatches": rec.get("kill_count_mismatches")}
        shutil.rmtree(d)
        os.remove(ck)
    # untampered baseline on the real directory
    ck = os.path.join(base, "baseline.ckpt.jsonl")
    if os.path.exists(ck):
        os.remove(ck)
    p = subprocess.run([PY, os.path.join(HERE, "pin_replay.py"), SRC, "tasks_0000.jsonl", ck, "--procs", "2"],
                       capture_output=True, text=True)
    res["baseline_untampered"] = {"exit": p.returncode}
    os.remove(ck)
    json.dump(res, open(os.path.join(HERE, "out/tamper.json"), "w"), indent=1)
    ok = res["baseline_untampered"]["exit"] == 0 and all(v["exit"] == 1 for k, v in res.items() if k.startswith("T"))
    for k, v in res.items():
        print(k, v)
    print("PIN_TAMPER PASSED" if ok else "PIN_TAMPER FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
