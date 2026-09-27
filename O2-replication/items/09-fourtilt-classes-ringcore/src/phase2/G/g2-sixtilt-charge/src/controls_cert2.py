# controls_cert2.py -- negative controls for a g2-class-charge-v1 certificate:
#   path A = src/verify_class_a.py --only 0 (all static checks + one interval);
#   path B = src/pathb_class_check.py --static (S8 path-B parser/static checks + class split with elementary tan bound).
# Every tamper marked 'must_reject' must be rejected by BOTH paths (exit != 0).
import sys, os, json, subprocess, copy
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'


def run(cmd):
    r = subprocess.run([PY] + cmd, capture_output=True, text=True)
    return r.returncode, (r.stdout.strip() or r.stderr.strip())[-200:]


def main(cert_path, outdir):
    os.makedirs(outdir, exist_ok=True)
    base = json.load(open(cert_path))
    ua = Fr(base['class_split']['u_alpha'])
    ar = Fr(base['class_split']['alpha_rad'])
    tam = []
    c = copy.deepcopy(base); c['threshold_orbits'][0]['weight'] += 1
    tam.append(('weight_plus1', c, True))
    c = copy.deepcopy(base); c['class_split']['u_alpha'] = str(ar / 2)          # u_alpha = alpha/2 < tan(alpha/2)
    tam.append(('u_alpha_below_tan_half_alpha', c, True))
    c = copy.deepcopy(base); c['class_split']['alpha_rad'] = str(2 * ua + Fr(1, 10 ** 6))   # alpha too large for u_alpha
    tam.append(('alpha_rad_too_large', c, True))
    c = copy.deepcopy(base); del c['entries'][700]
    tam.append(('interval_removed', c, True))
    c = copy.deepcopy(base); c['entries'][5][3] = c['entries'][4][3] if c['entries'][4][3] != c['entries'][5][3] else '1'
    tam.append(('core_side_not_formula', c, False))     # a smaller core is still sound geometry; path A rejects by formula
    c = copy.deepcopy(base); del c['point_orbits'][0]
    tam.append(('point_orbit0_removed', c, True))
    c = copy.deepcopy(base)
    for e in c['threshold_orbits']:
        if len(e['sets']) == 8:
            e['sets'] = e['sets'][:-1]
            break
    tam.append(('d4_image_dropped', c, True))
    c = copy.deepcopy(base); c['class_split']['n_small'] = 13; c['class_split']['n_all'] = 5
    tam.append(('multiplicities_not_17', c, True))
    res = []
    ca, oa = run([os.path.join(HERE, 'src', 'verify_class_a.py'), cert_path, '--only', '0'])
    cb, ob = run([os.path.join(HERE, 'src', 'pathb_class_check.py'), '--static', cert_path])
    res.append(dict(name='original', A=ca, outA=oa, B=cb, outB=ob))
    print('original', 'A', ca, oa[:90], '| B', cb, ob[:90], flush=True)
    ok = True
    for name, cc, must in tam:
        p = os.path.join(outdir, name + '.json')
        json.dump(cc, open(p, 'w'))
        ca, oa = run([os.path.join(HERE, 'src', 'verify_class_a.py'), p, '--only', '0'])
        cb, ob = run([os.path.join(HERE, 'src', 'pathb_class_check.py'), '--static', p])
        rejA = ca != 0 and 'PARTIAL' not in oa
        rejB = cb != 0
        if must and not (rejA and rejB):
            ok = False
        res.append(dict(name=name, must_reject=must, A=ca, outA=oa, B=cb, outB=ob, rejA=rejA, rejB=rejB))
        print(name, 'must' if must else 'info', 'A', ca, oa[:90], '| B', cb, ob[:90], flush=True)
    json.dump(dict(all_required_rejections=ok, results=res), open(os.path.join(outdir, 'controls_report.json'), 'w'), indent=1)
    print('ALL REQUIRED REJECTIONS:', ok)
    sys.exit(0 if ok else 3)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
