"""Assemble runs/result_input.json (structured result) from the run outputs + fixed text.  Numbers FLOAT unless labelled."""
import json, os
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
U = 4.675530093604550951634
LM2 = 4.678926432077857


def load(p):
    p = ME + '/' + p
    return json.load(open(p)) if os.path.exists(p) else None


def jl(p):
    p = ME + '/' + p
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


A = load('data/atlas_table.json')
tier1 = [r for r in A if r['L'] <= U + 0.01]
tier2 = [r for r in A if U + 0.01 < r['L'] <= U + 0.0205]
hfam = [r['level'] for r in A if r['status'].startswith('h-word (') or r['name'] == 'Burns']
scan = load('runs/m2_scan_hfix.json')
box = load('runs/m2_box.json')
h36 = load('runs/m2_scan_h36.json')
full = load('runs/m2_scan_full.json')
D = jl('runs/m2_nlp_D.jsonl'); B = jl('runs/m2_nlp_B.jsonl'); Aa = jl('runs/m2_nlp_A.jsonl')
cpu = load('runs/cpu_total.json') or dict(cpu_h=None)
extra = load('runs/extra_levels.json') or dict(new_levels=[])


def minwin(d):
    if not d:
        return None
    k, v = min(d['dirs'].items(), key=lambda kv: kv[1]['window_deg'])
    return '%.3f deg (%s)' % (v['window_deg'], k)


def dprof():
    by = {}
    for d in D:
        if d['feasible']:
            by.setdefault(d['b_deg'], []).append(d['L'])
    return ', '.join('%.2f->%.4f' % (b, min(v)) for b, v in sorted(by.items()))


boxtxt = 'n/a'
if box:
    boxtxt = 'common box (worst of 2^8 vertices, h-word): %.3f deg at b_M2, %.4f deg at b*, %.3f deg at 38 deg' % (
        box['bM2']['window_cells_deg'], box['bstar']['window_cells_deg'], box['b38']['window_cells_deg'])
out = dict(label='g4a-atlas-m2', dir=ME)
out['_computed'] = dict(n_tier1=len(tier1), n_tier2=len(tier2), var1=sum(r['variants'] for r in tier1), var2=sum(r['variants'] for r in tier2),
                        hfam=hfam, minwin_hfix=minwin(scan), minwin_h36=minwin(h36), minwin_full=minwin(full), box=boxtxt,
                        D=dprof(), nB=len(B), nA=len(Aa), extra=extra)
json.dump(out, open(ME + '/runs/result_computed.json', 'w'), indent=1)
print(json.dumps(out['_computed'], indent=1)[:3000])
