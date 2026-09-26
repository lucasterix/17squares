"""Merge census passes into census.json and a readable table (FLOAT data)."""
import json, os, sys, glob, math, hashlib
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out')
TIGHT = 1e-6

raw = {}
for fn in sorted(glob.glob(os.path.join(OUT, 'census_raw_w*.jsonl'))):
    for l in open(fn):
        r = json.loads(l)
        raw[r['id']] = r
ch2 = {}
for l in open(os.path.join(OUT, 'chains2.jsonl')):
    r = json.loads(l)
    ch2[r['id']] = r
# extra KKT levels found by the arch-structural cross-check (src/archcheck.py, src/run_extra.py)
if os.path.exists(os.path.join(OUT, 'census_extra.jsonl')):
    for l in open(os.path.join(OUT, 'census_extra.jsonl')):
        r = json.loads(l); raw[r['id']] = r
    for l in open(os.path.join(OUT, 'chains2_extra.jsonl')):
        r = json.loads(l); ch2[r['id']] = r


def groups_of(tilts, tol=0.05):
    t = sorted([x for x in tilts if abs(x) > 2.0])
    g = []
    for x in t:
        if g and abs(x - g[-1][-1]) < tol:
            g[-1].append(x)
        else:
            g.append([x])
    return [(round(float(np.mean(v)), 3), len(v)) for v in sorted(g, key=lambda v: -len(v))]


def dir_family(nonaxis, main):
    """label chain directions relative to the main tilt group (the two face normals n1, n2 of the main block):
    'blk1' = uses exactly one block normal, 'blk2' = uses both, '+other' = uses normals of other tilt groups,
    'axis' = no non-axis direction."""
    if main is None:
        return 'n/a'
    u = main % 180.0; up = (main + 90.0) % 180.0
    nb = set(); other = False
    for d in nonaxis:
        if min(abs(d - u), 180 - abs(d - u)) < 0.05:
            nb.add(1)
        elif min(abs(d - up), 180 - abs(d - up)) < 0.05:
            nb.add(2)
        else:
            other = True
    lab = ('blk%d' % len(nb)) if nb else ''
    if other:
        lab = (lab + '+other') if lab else 'other'
    return lab if lab else 'axis'


recs = []
order = ['E1exact', 'BurnsF2'] + sorted([k for k in raw if k[0] in 'BX' and k[1:].isdigit()], key=lambda k: raw[k]['L'])
for k in order:
    r = raw.get(k)
    c = ch2.get(k)
    if r is None:
        continue
    rec = dict(id=k, L=r['L'], src=r.get('src'), mult=r.get('mult'))
    if 'err' in r:
        rec['error'] = r['err']
        # partial chain info still available
    tilts = r.get('tilts') or []
    rec['types'] = r.get('types')
    rec['n_axis'] = sum(1 for x in tilts if abs(x) <= 2)
    rec['n_tilt'] = sum(1 for x in tilts if abs(x) >= 20)
    rec['n_mid'] = len(tilts) - rec['n_axis'] - rec['n_tilt']
    rec['tilt_groups'] = groups_of(tilts)
    main = rec['tilt_groups'][0][0] if rec['tilt_groups'] else None
    st = r.get('straight', {})
    rec['straight_axisanchor'] = dict(slack=st.get('slack'), phi=st.get('phi'), seq=st.get('seq'))
    if c:
        rec['straight_pinned'] = c['straight2']
        m = c['multi']
        rec['multi'] = dict(slack=m['slack'], nonaxis=m['nonaxis'], n_turn=m['n_turn'], turns=m['turns'],
                            squares=m['squares'], converged=m['converged'])
    sl = [x for x in (st.get('slack'), (c or {}).get('straight2', {}).get('slack'), (c or {}).get('multi', {}).get('slack')) if x is not None]
    rec['best_chain_slack'] = min(sl) if sl else None
    s1 = min([x for x in (st.get('slack'), (c or {}).get('straight2', {}).get('slack')) if x is not None], default=None)
    rec['best_straight_slack'] = s1
    # stress
    stv = r.get('stress', {})
    tr = stv.get('trans', {}); fu = stv.get('full', {})
    rec['n_stressed'] = len(fu.get('stressed', [])) if fu.get('ok') else None
    rec['disj_used'] = bool(fu.get('disj_used')) or bool(tr.get('disj_used'))
    mins = tr.get('minimal', [])
    rec['trans_minimal'] = [dict(size=mm['size'], kind=mm['kind'], nonaxis=mm['nonaxis'], turning=mm['turning'],
                                 S=mm['S'], walls=mm['walls'], fam=dir_family(mm['nonaxis'], main)) for mm in mins]
    rec['trans_enum_status'] = tr.get('enum_status')
    rec['full_minimal_sizes'] = [mm['size'] for mm in fu.get('minimal', [])]
    rec['full_enum_status'] = fu.get('enum_status')
    pd = r.get('pocket_decomp', [])
    rec['pocket_decomp'] = [dict(C=p.get('C'), C_kind=p.get('C_kind'), alpha=p.get('alpha'), pocket_only=p.get('pocket_only'),
                                 R_minimal=[dict(size=q['size'], kind=q['kind'], nonaxis=q['nonaxis'], S=q['S'],
                                                 fam=dir_family(q['nonaxis'], main)) for q in p.get('R_minimal', [])])
                            for p in pd]
    # mechanism class
    sp = rec['best_straight_slack']; ms = (rec.get('multi') or {}).get('slack')
    if sp is not None and sp <= TIGHT:
        cls = 'S'   # tight straight layered chain
    elif ms is not None and ms <= TIGHT:
        fam = dir_family(rec['multi']['nonaxis'], main)
        cls = 'B' if fam in ('blk1', 'blk2') else 'G'
    elif min(x for x in (sp, ms) if x is not None) <= 1e-4:
        cls = 'n'   # near-tight (1e-6 < slack <= 1e-4): chain with a tiny gap
    else:
        cls = 'N'
    # composition of the best straight chain (pinned version if available)
    seq = (rec.get('straight_pinned') or {}).get('seq') or st.get('seq') or []
    uch = [x for x in seq if ':u' in x]
    rec['straight_u_types'] = ''.join(x.split(':u')[1][0] for x in uch)
    rec['straight_anchor_terms'] = [x for x in seq if (':x' in x or ':y' in x)]
    rec['mechanism'] = cls
    # translational structure summary
    kinds = [mm['kind'] for mm in mins]
    rec['trans_has_straight'] = 'straight' in kinds
    rec['trans_min_size'] = min([mm['size'] for mm in mins], default=None)
    if pd:
        rec['alpha_best'] = pd[0].get('alpha')
    recs.append(rec)

json.dump(dict(label='b2-chain-census', status='FLOAT (all numbers), except exact E1 chain check in out/exact_e1_chain.log',
               tight_threshold=TIGHT, n=len(recs), records=recs), open(os.path.join(ROOT, 'census.json'), 'w'), indent=1,
          default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))

# table
lines = []
hdr = '%-8s %-10s %4s %-5s %-24s %9s %9s %9s %-3s %-26s %5s %s' % ('id', 'L', 'mult', 'axTM', 'tilt groups', 'st_axis', 'st_pin', 'multi', 'cls', 'multi dirs (nonaxis)', 'alpha', 'trans-minimal (size:kind)')
lines.append(hdr)
for rec in recs:
    tg = ' '.join('%g×%d' % (a, n) for a, n in rec['tilt_groups'][:3])
    tm = ' '.join('%d:%s' % (m['size'], {'straight': 'S', 'multi-angle': 'M', 'axis-only': 'A'}[m['kind']]) for m in rec['trans_minimal'][:6])
    lines.append('%-8s %-10.7f %4s %-5s %-24s %9.2e %9.2e %9.2e %-3s %-26s %5s %s' % (
        rec['id'], rec['L'], rec.get('mult') or '', '%d%d%d' % (rec['n_axis'], rec['n_tilt'], rec['n_mid']), tg[:24],
        rec['straight_axisanchor']['slack'] if rec['straight_axisanchor']['slack'] is not None else float('nan'),
        rec.get('straight_pinned', {}).get('slack', float('nan')),
        (rec.get('multi') or {}).get('slack', float('nan')), rec['mechanism'],
        ','.join('%g' % d for d in (rec.get('multi') or {}).get('nonaxis', []))[:26],
        ('%.3f' % rec['alpha_best']) if rec.get('alpha_best') is not None else '', tm))
open(os.path.join(OUT, 'census_table.txt'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines[:100]))
