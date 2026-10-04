"""cons-lpx exact export of walk/scan records (stdlib; never run with python -O).

Mode 'record': a catalogue record found AT exact rational stratum angles (state with cls, beta, basis):
   the recorded float basis is re-solved exactly (exact_lpx.exact_step), checked, master-verified.
Mode 'refined': an SLP-refined record at FLOAT angles: every free class angle is rationalised
   (t = tan(theta/2) -> Fraction.limit_denominator(max_den)), the branch cell is re-solved by the
   float LP at the rational angles (node lpx_cli.js solve), then exact_step as above.
Usage (library): export_record(rec, stratum, name) / export_refined(rec, stratum, name, max_den)
Outputs: exact/<name>.cell.json, exact/<name>.exact.json (CANDIDATE_FORMAT), exact/<name>.exact_record.json
"""
import json, math, os, subprocess, sys
from fractions import Fraction as F
import exact_lpx as E
import strata as ST

HERE = os.path.dirname(os.path.abspath(__file__))
EXD = os.path.join(HERE, 'exact')


def cell_from(stratum_classes, cls, beta, basis=None, x=None, y=None):
    cell = {'cos': [stratum_classes[k]['cos'] for k in cls], 'sin': [stratum_classes[k]['sin'] for k in cls],
            'beta': list(beta)}
    if basis is not None:
        cell['basis'] = list(basis)
    if x is not None:
        cell['x_float'] = list(x)
        cell['y_float'] = list(y)
    return cell


def node_solve(cell, name):
    os.makedirs(EXD, exist_ok=True)
    cp = os.path.join(EXD, name + '.cell.json')
    op = os.path.join(EXD, name + '.lpfloat.json')
    json.dump(cell, open(cp, 'w', encoding='utf-8', newline='\n'))
    pr = subprocess.run(['node', os.path.join(HERE, 'lpx_cli.js'), 'solve', cp, op], capture_output=True, text=True)
    lp = json.load(open(op, encoding='utf-8'))
    os.remove(op)
    return lp


def finish(cell, name, meta):
    os.makedirs(EXD, exist_ok=True)
    json.dump(cell, open(os.path.join(EXD, name + '.cell.json'), 'w', encoding='utf-8', newline='\n'))
    rec = E.exact_step(cell, os.path.join(EXD, name))
    rec.update(meta)
    with open(os.path.join(EXD, name + '.exact_record.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
    return rec


def export_record(rec, stratum, name, meta=None):
    st = rec['state']
    cell = cell_from(stratum['classes'], st['cls'], st['beta'], st['basis'], st['x'], st['y'])
    m = {'mode': 'record', 'L_float_walk': rec.get('L', st.get('L')), 'stratum_name': stratum.get('name'),
         'class_t': [c.get('t') for c in stratum['classes']], 'class_deg': [c.get('deg_exact_float') for c in stratum['classes']]}
    m.update(meta or {})
    return finish(cell, name, m)


def export_refined(rec, stratum, name, max_den=10 ** 6, meta=None):
    st = rec['state']
    angs = rec['angs_deg']
    parts = []
    for k, d in enumerate(angs):
        if k == 0:
            assert abs(d) < 1e-15
        parts.append((st['cls'].count(k), d))
    classes = []
    for k, d in enumerate(angs):
        t = ST.rational_t(d, max_den) if k else F(0)
        c, s = ST.cos_sin(t)
        classes.append({'t': str(t), 'cos': str(c), 'sin': str(s), 'deg_float_optimum': d,
                        'deg_exact_float': math.degrees(2 * math.atan(float(t))),
                        'offset_deg': math.degrees(2 * math.atan(float(t))) - d})
    cell = cell_from(classes, st['cls'], st['beta'], None, st['x'], st['y'])
    lp = node_solve(cell, name)
    if lp.get('status') != 'opt':
        return {'status': 'float LP infeasible at rationalised angles', 'name': name}
    cell['basis'] = lp['basis']
    m = {'mode': 'refined', 'L_float_refined_optimum': rec.get('L_refined'), 'L_float_at_rational_angles': lp['L'],
         'classes': classes, 'max_den': max_den}
    m.update(meta or {})
    return finish(cell, name, m)


if __name__ == '__main__':
    # python export_exact.py record|refined RECORD.json STRATUM.json NAME [max_den]
    mode, rp, sp, name = sys.argv[1:5]
    rec = json.load(open(rp, encoding='utf-8'))
    stratum = json.load(open(sp, encoding='utf-8'))
    if mode == 'record':
        out = export_record(rec, stratum, name)
    else:
        out = export_refined(rec, stratum, name, int(sys.argv[5]) if len(sys.argv) > 5 else 10 ** 6)
    print(json.dumps({k: v for k, v in out.items() if k not in ('stress_rows', 'classes')}, indent=1))
