"""Does SEMI-Burns close kids that g10 cannot?  Member window kids (all squares +-0.01, +-12 t-cells) with the SLIDE
square 16 widened along its slide axis (chart x after g) to +-W: variants A = SEMI only, B = g10 only (e3sb piece trees
with SEMI disabled), C = combined.  usage: slide_test.py N W OUT.jsonl"""
import os, sys, json, resource
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import subnode, tsb, e3sb
import sbh_core as SB
e3sb.install()
E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/runs'
N, W, out = int(sys.argv[1]), F(sys.argv[2]), sys.argv[3]
sib = json.load(open(os.path.join(ROOT, 'data', 'sibcls_f11c3r1.json')))
confs = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(E3, 'conf_f11c3r1.jsonl'))}
tri = [json.loads(l) for l in open(os.path.join(ROOT, 'runs', 'triage2_f11c3r1.jsonl'))]
cand = [r for r in tri if r.get('XS_best')][:N]
fo = open(out, 'w')
for r in cand:
    nid = r['sib']; cf = subnode.load_conf(confs[nid])
    w = SB.search(subnode.point_node(cf), max_split=0); p = w['pieces'][0]; g = p['g']
    pocket = set(int(v) for v in p['pi'].values()); s16 = int(p['pi']['16'])
    x, y = cf[s16][0], cf[s16][1]
    b0 = SB.d4_box(g, (x, x, y, y)); bx = SB.d4_box(g, (x + F(1, 1000), x + F(1, 1000), y, y))
    axis = 'x' if bx[0] != b0[0] else 'y'           # member-frame axis that maps to the chart x (slide of 16)
    wn, keep, cuts, core = subnode.window_sep(sib[nid], cf, pocket, F(1, 100), 12, which='all', angles=True)
    m = subnode.match(cf, sib[nid])
    # locate the window class of square s16 (its own window, n = 1) and widen it along `axis`
    k16 = [k for k, i, ims in m if i == s16][0]; im = [ims for k, i, ims in m if i == s16][0][0]
    tgt = None
    for j, c in enumerate(wn):
        bb = [F(v) for v in c['box']]
        if c['n'] == 1 and bb[0] <= im[1] <= bb[1] and bb[2] <= im[2] <= bb[3] and c['name'].startswith(sib[nid][k16].get('name', 'c')):
            tgt = j; break
    if tgt is None:
        print(json.dumps(dict(sib=nid, skipped='window of 16 merged')), flush=True); continue
    cl = sib[nid][k16]; cb = [F(v) for v in cl['box']]
    # the canonical image may be rotated relative to the member frame: widen the image-frame coordinate that moves
    # when the member's 16 moves along `axis` (image = D4 image im[0] of the square)
    gi = im[0]; p0 = SB.d4_box(gi, (x, x, y, y)); p1 = SB.d4_box(gi, (x + F(1, 1000), x + F(1, 1000), y, y) if axis == 'x' else (x, x, y + F(1, 1000), y + F(1, 1000)))
    q = 0 if p1[0] != p0[0] else 2
    c = dict(wn[tgt]); bb = [F(v) for v in c['box']]
    v = im[1] if q == 0 else im[2]
    bb[q] = max(cb[q], v - W); bb[q + 1] = min(cb[q + 1], v + W)
    wn[tgt] = dict(c, box=[str(t) for t in bb])
    rec = dict(sib=nid, axis=axis, width=float(bb[q + 1] - bb[q]))
    for tag, kw, env in (('A_semi', dict(g10=False), '0'), ('B_g10', dict(g10=True, use_semi=False), '1'), ('C_comb', dict(g10=True), '0')):
        os.environ['SB_NO_SEMI'] = env
        od = os.path.join(ROOT, 'runs', 'slide_tmp'); os.makedirs(od, exist_ok=True)
        c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
        ok, rr, txt = tsb.produce(nid + '#sl', wn, max_surv=500, time_limit=60, split_depth=4, outdir=od, keep=keep, **kw)
        rec[tag] = [ok, rr.get('nsurv'), rr.get('nsemi'), rr.get('ng10'), round(resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0, 1)]
    fo.write(json.dumps(rec) + '\n'); fo.flush(); print(json.dumps(rec), flush=True)
