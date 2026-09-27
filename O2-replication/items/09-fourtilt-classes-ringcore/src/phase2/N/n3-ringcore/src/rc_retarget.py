# rc_retarget.py -- negative control "re-targeted certificate must fail" for n3-rc-charge-v1 certificates.
# The same design and integer weights are exported for a larger container T' at which a VIOLATING packing exists
# (for CF(10 deg, rho) with T' = 5: seventeen cells of the 5x5 grid of axis squares including the central cell,
# whose centre is (5/2, 5/2) = c0).  A sound verifier must reject.  We compute, with path A and with path B, the
# exact minima on a few intervals and show  ns*min_R(sel) + n_all*min_all(sel) <= M;  since Gamma_R <= min_R(sel)
# and Gamma_all <= min_all(sel), the certificate inequality fails at T'.   Exit 0 = rejected by both paths.
# usage: rc_retarget.py cert_Tprime.json j1,j2,...
import sys, os, json, subprocess, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
ENV = dict(os.environ, OMP_NUM_THREADS='1', NUMBA_NUM_THREADS='1')


def main():
    cert, sel = sys.argv[1], sys.argv[2]
    c = json.load(open(cert))
    M = int(c['budget_units']); ns = int(c['rc']['ns']); na = int(c['rc']['n_all'])
    pa = subprocess.run([PY, os.path.join(HERE, 'verify_rc_a.py'), cert, '--only', sel], capture_output=True, text=True, env=ENV)
    A = json.loads(pa.stdout.strip().splitlines()[-1])
    outb = cert + '.retarget_pathB.jsonl'
    pb = subprocess.run([PY, os.path.join(HERE, 'pathb_rc.py'), '--cert', cert, '--only', sel, '--out', outb],
                        capture_output=True, text=True, env=ENV)
    B, BR = {}, {}
    for l in open(outb):
        d = json.loads(l)
        if d.get('kind') == 'interval':
            B[d['idx']] = d['min']
            if 'minR' in d:
                BR[d['idx']] = d['minR']
    res = dict(cert=cert, sha=hashlib.sha256(open(cert, 'rb').read()).hexdigest(), T=c['L'], M=M,
               pathA_status=A.get('status'), pathB_exit=pb.returncode)
    ok = True
    for name, per, perR in (('A', {int(k): v for k, v in A.get('minima', {}).items()},
                             {int(k): v for k, v in A.get('minimaR', {}).items()}), ('B', B, BR)):
        if not perR:
            res['rejected_' + name] = False; ok = False; continue
        lhs = ns * min(perR.values()) + na * min(per.values())
        res['lhs_' + name] = lhs
        res['rejected_' + name] = lhs <= M
        ok &= lhs <= M
    res['paths_agree'] = ({int(k): v for k, v in A.get('minima', {}).items()} == B and
                          {int(k): v for k, v in A.get('minimaR', {}).items()} == BR)
    ok &= res['paths_agree']
    res['status'] = 'REJECTED_BY_BOTH' if ok else 'NOT_REJECTED'
    print(json.dumps(res))
    sys.exit(0 if ok else 3)


if __name__ == '__main__':
    main()
