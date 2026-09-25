"""Offline master check of cut3's pinned summary-level assertions.

No geometric certificate tree is executed, and no feasible packing is claimed.
In particular, open-summary membership is not certified-box avoidance without
the separate coverage/disjointness audit. All decisions use exact rationals.
"""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import permutations
from pathlib import Path
import gzip
import hashlib
import json

BASE = Path(__file__).resolve().parent
R3, R2, M = Q(110276394, 2**32), Q(54310919, 2**30), Q(20711, 50000)
COUPLED = {"cpairs", "ctriples", "mcpairs", "mctriples"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tokens(record):
    require(len(record["regions"]) == len(record["signs"]), "Token dimensions")
    result = []
    for region, sign in zip(record["regions"], record["signs"]):
        require(sign in (-1, 1), "Sign")
        if len(region) == 2:
            region = [region[0], "*", region[1], "*"]
        require(len(region) == 4, "Region dimensions")
        result.append(("p" if sign == 1 else "m") + "".join(map(str, region)))
    return tuple(result)


def read_boxes(record):
    n = len(record["regions"])
    require(n in (1, 2, 3), "Unexpected job dimension")
    boxes = []
    for entry in record["open"]:
        require(len(entry) >= n, "Open box dimension")
        box = tuple((Q(pair[0]), Q(pair[1])) for pair in entry[:n])
        require(all(Q(1, 128) <= a < b <= M for a, b in box), "Box endpoints")
        boxes.append(box)
    return boxes


def inside(point, boxes):
    return any(len(point) == len(box) and
               all(a < value < b for value, (a, b) in zip(point, box))
               for box in boxes)


def classification(box, strict=False):
    # A d-slot projection needs at least d-1 of its angles above the pair cut.
    n = len(box)
    if strict:
        removed = any(b <= R3 for a, b in box) or sum(b > R2 for a, b in box) < n-1
    else:
        removed = any(b < R3 for a, b in box) or sum(b >= R2 for a, b in box) < n-1
    if removed:
        return "removed"
    if all(a >= R3 for a, b in box) and sum(a >= R2 for a, b in box) >= n-1:
        return "unchanged"
    return "reduced"


def main():
    manifest_raw = (BASE / "inputs/merge-manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)["certs"]["files"]
    producer = json.loads((BASE / "inputs/cut3-result.json").read_text())
    require(hashlib.sha256(manifest_raw).hexdigest() == producer["inputs"]["manifest_sha256"],
            "Producer manifest pin")
    ledger_raw = (BASE / "inputs/ledger.json").read_bytes()
    require(hashlib.sha256(ledger_raw).hexdigest() == producer["inputs"]["ledger_sha256"],
            "Ledger pin")
    ledger = json.loads(ledger_raw)
    jobs, by_orbit = {}, defaultdict(list)
    acquisitions = json.loads((BASE / "ACQUISITION.json").read_text())["members"]
    expected_summaries = {name for name in manifest if name.endswith("_summary.json")}
    require({Path(x["member"]).name for x in acquisitions} == expected_summaries,
            "All merged summary types present")
    for item in acquisitions:
        compressed = (BASE / item["local_path"]).read_bytes()
        require(hashlib.sha256(compressed).hexdigest() == item["compressed_sha256"], "Local digest")
        raw = gzip.decompress(compressed)
        name = Path(item["member"]).name
        digest = hashlib.sha256(raw).hexdigest()
        require(digest == item["sha256"] == manifest[name]["sha256"] ==
                producer["inputs"]["summary:"+name], "Summary digest")
        for row in json.loads(raw):
            job = row["job"]
            require(job not in jobs, "Duplicate job key")
            level = job.split("_", 1)[0]
            require(name == level + "_summary.json", "Job level")
            family = "moving" if level.startswith("m") else "constant"
            jobs[job] = (level, tokens(row), row)
            by_orbit[(family, row["si"])].append(job)

    open_classes = {}
    for orbit in ledger["orbits"]:
        for level in ("L1", "L2"):
            op = orbit["levels"][level].get("open") or {}
            open_classes[(level, orbit["family"], orbit["si"])] = {
                token_class for values in op.values() for token_class in values}

    cache = {}
    def boxes(job):
        if job not in cache:
            cache[job] = read_boxes(jobs[job][2])
        return cache[job]

    counts = Counter()
    orbit_results = {}
    for key, orbit in producer["orbits"].items():
        level, family, si = key.split(":")
        si = int(si)
        require(set(orbit["classes"]) == open_classes[(level, family, si)], "Class list differs")
        pool = [j for j in by_orbit[(family, si)] if level == "L2" or jobs[j][0] not in COUPLED]
        for label, record in orbit["classes"].items():
            class_tokens = tuple(label.split())
            require(len(class_tokens) == 3, "Class arity")
            # Enumerate keyed jobs and EVERY injective assignment independently.
            keyed = []
            for job in pool:
                job_level, job_tokens, _ = jobs[job]
                matches = [perm for perm in permutations(range(3), len(job_tokens))
                           if tuple(class_tokens[i] for i in perm) == job_tokens]
                if matches:
                    require(bool(boxes(job)), "A keyed complete job contradicts the open-class claim")
                    keyed.append((job, job_level, matches))
            for evidence in ("V_singles_only", "C_with_certfile_jobs", "U_all_residual_jobs"):
                result = record[evidence]
                require(result["closes_with_cut"] is False, "Unexpected producer closure")
                point = tuple(Q(x) for x in result["witness_m"])
                require(len(point) == 3 and all(x > R3 and x*x+2*x < 1 for x in point)
                        and sum(x > R2 for x in point) >= 2, "Point outside true cut")
                singles_found = set()
                for job, job_level, matches in keyed:
                    single = job_level in ("singles", "msingles")
                    use = single or evidence == "U_all_residual_jobs" or (
                        evidence == "C_with_certfile_jobs" and job + ".jsonl.gz" in manifest)
                    if not use:
                        continue
                    for perm in matches:
                        projected = tuple(point[i] for i in perm)
                        require(inside(projected, boxes(job)), "Point not strictly in an open leaf")
                        counts["single_assignments" if single else "higher_assignments"] += 1
                        if single:
                            singles_found.update(perm)
                require(singles_found == {0, 1, 2}, "Missing single-slot coverage")
                counts["points_checked"] += 1

        # Verify the exact classification counts for every recorded residual job.
        tally = Counter()
        for job, claimed in orbit["jobs"].items():
            require(job in pool, "Out-of-scope residual job")
            local = Counter(classification(box) for box in boxes(job))
            require(all(classification(box) == classification(box, strict=True)
                        for box in boxes(job)), "Strict boundary convention differs")
            for name in ("removed", "reduced", "unchanged"):
                require(local[name] == claimed.get(name, 0), "Classification count differs")
            require(sum(local.values()) == claimed["n_open"], "Open-box count differs")
            tally.update(local)
        orbit_results[key] = dict(classes=len(orbit["classes"]), jobs=len(orbit["jobs"]),
                                  box_classification=dict(tally))
    by_level = {level: Counter() for level in ("L1", "L2")}
    for key, row in orbit_results.items():
        by_level[key.split(":", 1)[0]].update(row["box_classification"])
    for level, tally in by_level.items():
        require(dict(tally) == producer["totals"]["by_level"][level], "Aggregate count differs")
    require(counts["points_checked"] == 1017, "Wrong scope size")
    output = dict(status="PINNED_SUMMARY_MEMBERSHIP_PASS", jobs_loaded=len(jobs),
                  counts=dict(counts), orbits=orbit_results,
                  certified_box_avoidance_checked=False,
                  full_geometric_proof_replayed=False,
                  packing_feasibility_asserted=False)
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
