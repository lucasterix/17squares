"""Compare shard per-task lists with the matching slice of the kernel's full_author_run.json.
Usage: python3 compare_slice.py FULL.json FIRST LAST OUT1.json [OUT2.json ...]
Prints a short summary only (no large JSON)."""
import json, sys

def per_task(obj):
    for k in ("per_task", "tasks"):
        if k in obj:
            return obj[k]
    raise SystemExit("no per_task list; keys=%s" % sorted(obj))

full = json.load(open(sys.argv[1]))
first, last = int(sys.argv[2]), int(sys.argv[3])
mine = []
for f in sys.argv[4:]:
    mine.extend(per_task(json.load(open(f))))
def idx(t):
    return t["index"] if isinstance(t, dict) else t[0]
ref = [t for t in per_task(full) if first <= idx(t) <= last]
mine.sort(key=idx); ref.sort(key=idx)
print("shard entries", len(mine), "reference entries", len(ref))
print("indices exact", [idx(t) for t in mine] == list(range(first, last + 1)))
print("EQUAL" if mine == ref else "DIFFERENT")
if mine != ref:
    for a, b in zip(mine, ref):
        if a != b:
            print("first diff", a, b); break
