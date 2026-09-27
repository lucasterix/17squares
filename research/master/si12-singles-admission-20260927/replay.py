"""Fresh, bounded SI12 singles replay. Run with Python assertions enabled.

Outputs must be absent. The old SI20 driver can exit zero on FAIL and can
resume old results; neither behavior is sufficient for this admission.
"""
import collections
import datetime
import gzip
import hashlib
import itertools
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time
from fractions import Fraction as F

assert __debug__, "Assertions must be enabled"
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2) + "\n")


def main():
    plan = json.loads((HERE / "REPLAY_PLAN.json").read_text())
    prov = json.loads((HERE / "PROVENANCE.json").read_text())
    outputs = ["master_records.jsonl", "MASTER_VERDICTS.json", "MASTER_CLOSURE.json",
               "driver.txt", "closure.txt", "CHECKS.json", "EXECUTION.json"]
    assert all(not (HERE / name).exists() for name in outputs), "Fresh output required"
    for row in prov["files"]:
        assert digest(HERE / row["path"]) == row["sha256"]
    start = time.monotonic()
    cpu0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    execution = {"started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                 "python": sys.version, "python_executable": sys.executable,
                 "replay_sha256": digest(Path(__file__)), "commands": [],
                 "resumed": False, "plan_sha256": digest(HERE / "REPLAY_PLAN.json")}
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

    def run(args, output):
        cpu_now = resource.getrusage(resource.RUSAGE_CHILDREN)
        used = cpu_now.ru_utime + cpu_now.ru_stime - cpu0.ru_utime - cpu0.ru_stime
        remaining_cpu = max(1, int(plan["cpu_limit_seconds"] - used))
        remaining_wall = plan["elapsed_limit_seconds"] - (time.monotonic() - start)
        assert remaining_wall > 0 and used < plan["cpu_limit_seconds"]

        def limit():
            resource.setrlimit(resource.RLIMIT_CPU, (remaining_cpu, remaining_cpu))

        cmd = [sys.executable] + args
        with (HERE / output).open("w") as fh:
            cp = subprocess.run(cmd, cwd=HERE, env=env, stdout=fh,
                                stderr=subprocess.STDOUT, timeout=remaining_wall,
                                preexec_fn=limit)
        execution["commands"].append({"argv": cmd, "returncode": cp.returncode})
        assert cp.returncode == 0

    try:
        run(["inputs/kernel2/sk12_verify.py", "0", "1", "master_records.jsonl"], "driver.txt")
        run(["inputs/kernel2/sk12_closure.py", "MASTER_VERDICTS.json",
             "MASTER_CLOSURE.json", "master_records.jsonl"], "closure.txt")
        records = [json.loads(x) for x in (HERE / "master_records.jsonl").read_text().splitlines()]
        keyed = {(r["job"], r["i"]): r for r in records}
        assert len(keyed) == len(records) == 535
        assert all(r["v"] == "PASS" for r in records)
        sys.path.insert(0, str(HERE / "inputs/kernel2"))
        import sk12_verify as adapter
        SK = adapter.SK
        universe, st = SK.cell_universe([[0, 1], [1, 2]])
        assert universe == ["0001", "0002", "000B", "0101", "0102", "010B", "0B01", "0B02", "0B0B"]
        assert [(a, b) for a, b, bands in st.cx] == [(F(0), F(172481, 64000))]
        assert [(a, b) for a, b, bands in st.cy] == [(F(7937, 8000), F(147339, 40000))]
        assert st.cx[0][2] == [0, 1] and st.cy[0][2] == [1, 2]
        lo, hi = F(1, 128), F(41422, 100000)
        expected_types = {(c, g) for c in universe if c not in {"0001", "0102"} for g in (-1, 1)}
        seen_types = set()
        jobs = []
        expected_keys = set()
        for hp in sorted((HERE / "inputs/certs_tile").glob("*.header.json")):
            job = hp.name.removesuffix(".header.json")
            hdr = json.loads(hp.read_text())
            holes, cells, signs, strong, n = adapter.check_header12(hdr)
            assert n == 1 and not hdr.get("sym01") and not hdr.get("derived_from")
            assert set(strong) == {"wl", "aa", "ta"}
            ty = (cells[0], signs[0])
            assert ty in expected_types and ty not in seen_types
            seen_types.add(ty)
            rawlines = gzip.decompress((hp.parent / (job + ".jsonl.gz")).read_bytes()).splitlines()
            intervals = []
            leaves = 0
            for i, raw in enumerate(rawlines):
                expected_keys.add((job, i))
                result = keyed[(job, i)]
                rec = json.loads(raw)
                assert result["sha"] == hashlib.sha256(raw).hexdigest()[:16]
                assert result["box"] == rec["box"]
                assert set(rec) == {"box", "tree"} and len(rec["box"]) == 1
                a, b = map(F, rec["box"][0])
                assert a <= b
                if max(a, lo) <= min(b, hi):
                    intervals.append((max(a, lo), min(b, hi)))
                leaves += result["n"]
            cursor = lo
            for a, b in sorted(intervals):
                assert a <= cursor, (job, "uncovered gap", cursor, a)
                cursor = max(cursor, b)
            assert cursor == hi
            jobs.append({"job": job, "type": list(ty), "roots": len(rawlines),
                         "leaves": leaves, "complete_closed_interval": True})
        assert seen_types == expected_types and expected_keys == set(keyed)
        assert len(jobs) == 14 and sum(j["leaves"] for j in jobs) == 16186
        vd = json.loads((HERE / "MASTER_VERDICTS.json").read_text())
        cl = json.loads((HERE / "MASTER_CLOSURE.json").read_text())
        assert vd["totals"] == {"records": 535, "PASS": 535, "FAIL": 0,
                                "UNSUPPORTED": 0, "MISSING": 0, "leaves": 16186,
                                "empty_leaves": sum(r["e"] for r in records)}
        labels = lambda ts: sorted(c + ("+" if g == 1 else "-") for c, g in ts)
        assert cl["closed_single_types"] == labels(expected_types)
        assert cl["closed_pair_types"] == []
        assert cl["multisets_total"] == 1140 and cl["multisets_open"] == 20
        residual = ["0001+", "0001-", "0102+", "0102-"]
        assert sorted(map(tuple, cl["open_multisets"])) == sorted(itertools.combinations_with_replacement(residual, 3))
        for j in jobs:
            v = vd["jobs"][j["job"]]
            assert v["pass"] == j["roots"] and v["leaves"] == j["leaves"]
        rowuse = collections.Counter()
        for r in records:
            rowuse.update(r["ru"])
        assert dict(rowuse) == vd["rowuse"]
        for row in prov["files"]:
            assert digest(HERE / row["path"]) == row["sha256"], "Input changed during execution"
        dump("CHECKS.json", {"ok": True, "jobs": jobs, "totals": vd["totals"],
                             "rowuse": dict(rowuse), "typed_universe": universe,
                             "residual_types": residual, "residual_multisets": 20,
                             "closed_endpoint_unions_independently_reconciled": True,
                             "source_files_unchanged": len(prov["files"])})
        execution["ok"] = True
    finally:
        cpu1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        execution["child_cpu_seconds"] = cpu1.ru_utime + cpu1.ru_stime - cpu0.ru_utime - cpu0.ru_stime
        execution["elapsed_seconds"] = time.monotonic() - start
        dump("EXECUTION.json", execution)
    print(json.dumps({"ok": True, "roots": 535, "leaves": 16186,
                      "cpu_seconds": execution["child_cpu_seconds"],
                      "elapsed_seconds": execution["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
