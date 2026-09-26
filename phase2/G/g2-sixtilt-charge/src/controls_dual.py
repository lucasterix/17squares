# controls_dual.py -- negative controls for g2-dual-obstruction-v1 certificates (check_dual.py must reject each)
import sys, os, json, subprocess, copy
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'


def run(path):
    r = subprocess.run([PY, os.path.join(HERE, 'src', 'check_dual.py'), path], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()[-200:]


def main(cert_path, outdir):
    os.makedirs(outdir, exist_ok=True)
    base = json.load(open(cert_path))
    res = []
    code, out = run(cert_path)
    res.append(dict(name='original', exit=code, out=out))
    P = base['positions']
    # 1 total mass != 17: scale one mass by 1/2
    c = copy.deepcopy(base); i = max(range(len(P)), key=lambda k: Fr(P[k][3]))
    c['positions'][i][3] = str(Fr(P[i][3]) / 2)
    tampers = [('mass_halved_one', c)]
    # 2 declared lambda altered
    c = copy.deepcopy(base); c['lam'] = str(Fr(base['lam']) - Fr(1, 10 ** 9))
    tampers.append(('lambda_declared_lower', c))
    # 3 conditioned flag on a large-tilt interval (move a conditioned position to interval 2047, keep centre inside)
    c = copy.deepcopy(base)
    k = next(k for k in range(len(P)) if P[k][4])
    c['positions'][k][0] = 2047
    c['positions'][k][1] = c['positions'][k][2] = str(Fr(23378, 10000))   # near the container centre
    tampers.append(('cond_flag_on_large_interval', c))
    # 4 position outside the envelope
    c = copy.deepcopy(base); c['positions'][0][1] = '0'
    tampers.append(('position_outside_envelope', c))
    # 5 conditioned mass below n_cond: unflag the heaviest conditioned position
    c = copy.deepcopy(base)
    k = max((k for k in range(len(P)) if P[k][4]), key=lambda k: Fr(P[k][3]))
    c['positions'][k][4] = False
    tampers.append(('cond_mass_below_ncond', c))
    # 6 uniform masses (a genuinely weak dual): lambda recomputed by the checker must be >= 1 or mismatch
    c = copy.deepcopy(base)
    n = len(P)
    for k in range(n):
        c['positions'][k][3] = str(Fr(17, n))
    tampers.append(('uniform_masses', c))
    for name, cc in tampers:
        p = os.path.join(outdir, name + '.json')
        json.dump(cc, open(p, 'w'))
        code, out = run(p)
        res.append(dict(name=name, exit=code, out=out))
    json.dump(res, open(os.path.join(outdir, 'controls_report.json'), 'w'), indent=1)
    for r in res:
        print(r['name'], r['exit'], r['out'][:120])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
