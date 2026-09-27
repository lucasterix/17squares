# pathb_compare.py -- choose a path-B sample from the path-A per-interval minima and compare afterwards
#   select: python pathb_compare.py select <pathA.jsonl> <n_small_smallest> <n_all_smallest> <n_random> -> comma list
#   compare: python pathb_compare.py compare <pathA.jsonl> <pathB.jsonl> <cert.json>
#            -> checks equality on the sample; recomputes the class inequality from path-B minima restricted to the
#               sample is NOT a proof by itself; it reports agreement counts, exit 0 iff all sampled minima agree.
import sys, json, random


def load_a(p):
    out = {}
    for l in open(p):
        d = json.loads(l)
        out[d['idx']] = (d['min'], d['small'])
    return out


def main():
    mode = sys.argv[1]
    A = load_a(sys.argv[2])
    if mode == 'select':
        ns, na, nr = map(int, sys.argv[3:6])
        small = sorted((v[0], k) for k, v in A.items() if v[1])
        allm = sorted((v[0], k) for k, v in A.items())
        sel = set(k for _, k in small[:ns]) | set(k for _, k in allm[:na])
        rng = random.Random(20260926)
        rest = [k for k in A if k not in sel]
        sel |= set(rng.sample(rest, min(nr, len(rest))))
        print(','.join(str(k) for k in sorted(sel)))
    else:
        B = {}
        for l in open(sys.argv[3]):
            d = json.loads(l)
            if d.get('kind') == 'interval':
                B[d['idx']] = d['min']
        agree = sum(1 for k in B if A[k][0] == B[k])
        bad = [k for k in B if A[k][0] != B[k]]
        cert = json.load(open(sys.argv[4]))
        res = dict(sampled=len(B), agree=agree, disagree=bad[:20],
                   smallest_small_in_sample=min((B[k], k) for k in B if A[k][1]) if any(A[k][1] for k in B) else None,
                   smallest_all_in_sample=min((B[k], k) for k in B))
        print(json.dumps(res))
        sys.exit(0 if not bad else 3)


if __name__ == '__main__':
    main()
