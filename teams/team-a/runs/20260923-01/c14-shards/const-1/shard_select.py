"""shard_select.py (shard const-1, NEW helper, not producer code): build --select work
lists for c14x_run.py from the verifier closure (information only; the verifier
recomputes the closure from verified certificates, so a wrong list can only leave
multisets open).
Usage: python3 shard_select.py VERIFY_JSON LEVELSIZE(2|3) SI,SI,... > sel.json
Writes [[si, [region, region(, region)]], ...] for every sub-multiset of size
LEVELSIZE of an open multiset, in the region format of c14x_run.labeled_regions."""
import itertools
import json
import sys


def fmt(r):
    return [r[0], r[2]] if (r[1] == "*" and r[3] == "*") else list(r)


def main():
    vj = json.load(open(sys.argv[1]))
    n = int(sys.argv[2])
    only = [int(x) for x in sys.argv[3].split(",")]
    out = set()
    for c in vj["closure"]:
        if c["si"] not in only:
            continue
        for ms in c["open_multisets"]:
            for sub in itertools.combinations(ms, n):
                out.add((c["si"], tuple(tuple(fmt(r)) for r in sub)))
    res = [[si, [list(r) for r in sub]] for si, sub in sorted(out, key=lambda x: (x[0], json.dumps(x[1])))]
    sys.stderr.write(f"{len(res)} sub-multisets of size {n}\n")
    print(json.dumps(res))


if __name__ == "__main__":
    main()
