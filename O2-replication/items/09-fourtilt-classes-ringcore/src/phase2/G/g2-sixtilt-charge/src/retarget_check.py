# retarget_check.py -- negative control "re-targeted certificate must fail".
# The same weights/design are exported for a larger container T' (make_cert --T T' --no_declared). If at T' a packing
# of the class exists (T'=5: 17 axis squares; T'=4.7072 > 4+1/sqrt2: the cross family), a sound verifier must NOT
# accept. We evaluate a few intervals with path A (verify_class_a.py --only ... --out) and path B (pathb.py --only
# ... --out) and show  n_s*m_{j_s} + (17-n_s)*m_{j_a} <= M  for some conditioned j_s and any j_a; since
# Gamma_s <= m_{j_s} and Gamma_a <= m_{j_a}, the class inequality fails, i.e. the control is rejected.
# usage: retarget_check.py cert.json pathA.jsonl pathB.jsonl n_small     exit 0 = rejected by both paths (expected)
import sys, json, hashlib
from fractions import Fraction as Fr


def main():
    cert_path, pa, pb, ns = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    raw = open(cert_path, 'rb').read(); sha = hashlib.sha256(raw).hexdigest(); cert = json.loads(raw)
    M = int(cert['budget_units']); ua = Fr(cert['class_split']['u_alpha'])
    small = {j for j, e in enumerate(cert['entries']) if Fr(e[0]) <= ua}
    A = {}
    for l in open(pa):
        d = json.loads(l)
        if 'idx' in d and 'min' in d:
            A[int(d['idx'])] = int(d['min'])
    B = {}
    for l in open(pb):
        d = json.loads(l)
        if d.get('kind') == 'header':
            assert d['sha'] == sha, 'path-B header sha mismatch'
        if d.get('kind') == 'interval':
            B[int(d['idx'])] = int(d['min'])
    out = dict(cert=cert_path, sha=sha, T=cert['L'], M=M, A=A, B=B)
    for name, m in (('A', A), ('B', B)):
        js = [j for j in m if j in small]
        if not js:
            out['rejected_' + name] = False; continue
        ms = min(m[j] for j in js); ma = min(m.values())
        lhs = ns * ms + (17 - ns) * ma
        out['lhs_' + name] = lhs; out['rejected_' + name] = lhs <= M
    out['paths_agree'] = all(A[j] == B[j] for j in A if j in B)
    ok = out['rejected_A'] and out['rejected_B'] and out['paths_agree']
    out['status'] = 'REJECTED_BY_BOTH' if ok else 'NOT_REJECTED'
    print(json.dumps({k: v for k, v in out.items() if k not in ('A', 'B')} | dict(A=A, B=B)))
    sys.exit(0 if ok else 3)


if __name__ == '__main__':
    main()
