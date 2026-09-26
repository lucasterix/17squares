# controls_cert.py -- negative controls for a g2-class-charge-v1 certificate (both verifiers must reject)
#   path A = src/verify_class_a.py (static + all intervals; here run with --only for speed where the tamper is static)
#   path B = S8 pathb.py --static  (independent parser; budget / D4 / chain / intersection checks)
import sys, os, json, subprocess, copy
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'


def runA(path, only=None):
    cmd = [PY, os.path.join(HERE, 'src', 'verify_class_a.py'), path]
    if only:
        cmd += ['--only', only]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, (r.stdout.strip() or r.stderr.strip())[-220:]


def runB(path):
    r = subprocess.run([PY, os.path.join(HERE, 'src', 's8copy', 'pathb.py'), '--cert', path, '--static'], capture_output=True, text=True)
    return r.returncode, (r.stdout.strip() or r.stderr.strip())[-220:]


def main(cert_path, outdir, u_alpha_bad):
    os.makedirs(outdir, exist_ok=True)
    base = json.load(open(cert_path))
    tam = []
    c = copy.deepcopy(base); c['threshold_orbits'][0]['weight'] += 1
    tam.append(('weight_plus1', c, True))
    c = copy.deepcopy(base)
    c['threshold_orbits'][0]['weight'] += 1
    b = c['threshold_orbits'][0]
    n = len(b['sets'][0]); co = b.get('coefficients', [1] * n)
    per = 1 if 'winning_masks' in b else sum(co) // b['threshold']
    c['budget_units'] += per * len(b['sets'])
    tam.append(('weight_plus1_budget_recomputed', c, False))      # static checks pass; only the minima decide
    c = copy.deepcopy(base); c['class_split']['u_alpha'] = u_alpha_bad
    tam.append(('u_alpha_below_tan_half_alpha', c, True))
    c = copy.deepcopy(base); del c['entries'][700]
    tam.append(('interval_removed', c, True))
    c = copy.deepcopy(base); c['entries'][5][3] = c['entries'][4][3] if c['entries'][4][3] != c['entries'][5][3] else '1'
    tam.append(('core_side_not_formula', c, True))
    c = copy.deepcopy(base); del c['point_orbits'][-1]
    tam.append(('point_orbit_removed', c, True))
    c = copy.deepcopy(base)
    for e in c['threshold_orbits']:
        if len(e['sets']) == 8:
            e['sets'] = e['sets'][:-1]
            break
    tam.append(('d4_image_dropped', c, True))
    c = copy.deepcopy(base); c['class_split']['n_small'] = 13; c['class_split']['n_all'] = 5
    tam.append(('multiplicities_not_17', c, True))
    res = []
    code, out = runA(cert_path, only='0')
    res.append(dict(name='original_static+interval0', A=code, outA=out, B=runB(cert_path)))
    for name, cc, static in tam:
        p = os.path.join(outdir, name + '.json')
        json.dump(cc, open(p, 'w'))
        ca, oa = runA(p, only='0') if static else (None, 'full sweep needed (see RESULT)')
        cb, ob = runB(p)
        res.append(dict(name=name, A=ca, outA=oa, B=(cb, ob)))
        print(name, 'A', ca, oa[:100], '| B', cb, ob[:100], flush=True)
    json.dump(res, open(os.path.join(outdir, 'controls_report.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
