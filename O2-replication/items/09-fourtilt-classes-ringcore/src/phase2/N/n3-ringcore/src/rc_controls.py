# rc_controls.py -- negative controls for an n3-rc-charge-v1 certificate: build tampered copies that a sound
# verifier MUST reject, run path A (verify_rc_a.py) and path B (pathb_rc.py; static/setup + a few intervals, or
# the final decision from supplied parts) on each, and require exit 3 from both.
# usage: rc_controls.py cert.json outdir       exit 0 = all tampers rejected by both paths
import sys, os, json, subprocess, copy, hashlib
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
ENV = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMBA_NUM_THREADS='1',
           VECLIB_MAXIMUM_THREADS='1')


def run(args, timeout=3000):
    p = subprocess.run([PY] + args, capture_output=True, text=True, env=ENV, timeout=timeout)
    return p.returncode, (p.stdout.strip().splitlines() or [''])[-1][:300]


def main():
    cert_path, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    base = json.load(open(cert_path))
    tampers = []

    def add(name, c):
        p = os.path.join(outdir, name + '.json')
        json.dump(c, open(p, 'w'), separators=(',', ':'))
        tampers.append((name, p))

    # 1. weight +1 in the first orbit (budget not updated)
    c = copy.deepcopy(base); c['threshold_orbits'][0]['weight'] += 1; add('t1_weight_plus1', c)
    # 2. region polygon shrunk towards c0 by 0.9 (no longer contains the quarter disk)
    c = copy.deepcopy(base)
    if c['rc']['region']['kind'] == 'cf':
        L = Fr(c['L']); c0 = L / 2
        c['rc']['region']['poly'] = [[str(c0 + (Fr(x) - c0) * Fr(9, 10)), str(c0 + (Fr(y) - c0) * Fr(9, 10))] for (x, y) in c['rc']['region']['poly']]
    else:
        c['rc']['region']['gap'] = str(Fr(c['rc']['region']['gap']) + Fr(1, 10))
    add('t2_region_shrunk', c)
    # 3. u_alpha below tan(alpha/2): u := tan(0.9*alpha/2) rational
    c = copy.deepcopy(base)
    import math
    c['rc']['u_alpha'] = str(Fr(math.tan(math.radians(0.9 * float(Fr(c['rc']['alpha_deg']))) / 2)).limit_denominator(10 ** 9))
    add('t3_u_alpha_low', c)
    # 4. statement radius enlarged without enlarging the region (region no longer contains the violation set)
    c = copy.deepcopy(base)
    if c['rc']['region']['kind'] == 'cf':
        r2 = Fr(c['rc']['region']['rho']) * 2
        c['rc']['region']['rho'] = str(r2)
        parts = c['rc']['stmt'].split(':'); parts[2] = str(r2); c['rc']['stmt'] = ':'.join(parts)
        add('t4_rho_doubled', c)
    else:   # aof: claim a stronger statement (gap halved) with the old region -> statement/region mismatch
        parts = c['rc']['stmt'].split(':'); parts[2] = str(Fr(parts[2]) / 2); c['rc']['stmt'] = ':'.join(parts)
        add('t4_gap_halved_in_statement', c)
    # 5. drop one D4 image of the first 8-image rule orbit
    c = copy.deepcopy(base)
    for e in c['threshold_orbits']:
        if len(e['sets']) == 8:
            e['sets'] = e['sets'][:-1]; break
    add('t5_drop_d4_image', c)
    # 6. core not strict: B := a value above the strict bound on interval 0
    c = copy.deepcopy(base); c['entries'][0][3] = '1'; add('t6_core_not_strict', c)
    # 7. chain gap: remove interval 5
    c = copy.deepcopy(base); del c['entries'][5]; add('t7_chain_gap', c)
    # 8. ns := 2 with n_all = 15 (claims more than proved; surplus sign changes? not necessarily) -> use ns=1, n_all=17
    c = copy.deepcopy(base); c['rc']['n_all'] = c['rc']['n_all'] + 1; add('t8_multiplicities', c)

    res = []
    ok_all = True
    for name, p in tampers:
        ea, oa = run([os.path.join(HERE, 'verify_rc_a.py'), p])
        # path B: setup/static checks + a small sample of intervals, then final decision on that sample only
        # (a tamper must already fail in setup, in the static checks, or give no surplus)
        partf = p + '.pathb_part.jsonl'
        eb1, ob1 = run([os.path.join(HERE, 'pathb_rc.py'), '--cert', p, '--only', '0,1', '--out', partf])
        if eb1 == 0:
            eb, ob = run([os.path.join(HERE, 'pathb_rc.py'), '--cert', p, '--final', '--parts', partf])
        else:
            eb, ob = eb1, ob1
        rej = (ea == 3) and (eb == 3)
        ok_all &= rej
        res.append(dict(tamper=name, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), pathA_exit=ea, pathA=oa,
                        pathB_exit=eb, pathB=ob, rejected_by_both=rej))
        print(json.dumps(res[-1])[:400], flush=True)
    json.dump(dict(cert=cert_path, results=res, all_rejected=ok_all), open(os.path.join(outdir, 'controls_report.json'), 'w'), indent=1)
    print(json.dumps(dict(all_rejected=ok_all)))
    sys.exit(0 if ok_all else 3)


if __name__ == '__main__':
    main()
