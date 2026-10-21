"""rs_collect.py -- run the RS branch and bound of rslp_cert, but COLLECT the unrefuted leaves at a
fixed resolution instead of stopping (exact; every point of RS(m;B) lies in some collected leaf,
because refuted cells are exactly excluded and the collected leaves plus refuted leaves tile the
root product).  Output JSON: list of leaf cells (y-intervals as fraction strings).
usage: python3 rs_collect.py m0,m1,m2,m3 a1:b1,... OUT.json res_exp [NL]"""
from fractions import Fraction as Fr
import sys, json, time
from rslp_cert import RSInstance
def collect(inst, res):
    root = tuple(inst.yrange(i) for i in range(inst.n))
    stack = [root]; out = []; n = 0
    while stack:
        cells = stack.pop(); n += 1
        if inst.vacuous(cells) or inst.refuted(cells):
            continue
        widths = [c[1] - c[0] for c in cells]
        i = max(range(inst.n), key=lambda k: widths[k])
        if widths[i] <= res:
            out.append(cells); continue
        a, b = cells[i]; mid = (a + b) / 2
        for half in ((a, mid), (mid, b)):
            nc = list(cells); nc[i] = half; stack.append(tuple(nc))
    return out, n
if __name__ == '__main__':
    m = tuple(int(x) for x in sys.argv[1].split(','))
    boxes = [tuple(Fr(v) for v in p.split(':')) for p in sys.argv[2].split(',')]
    res = Fr(1, 2 ** int(sys.argv[4])); NL = int(sys.argv[5]) if len(sys.argv) > 5 else 48
    inst = RSInstance(m, boxes, NL)
    t = time.time(); out, n = collect(inst, res)
    json.dump({'m': m, 'boxes': [[str(a), str(b)] for a, b in boxes], 'res': str(res), 'NL': NL,
               'leaves': [[[str(a), str(b)] for a, b in c] for c in out]}, open(sys.argv[3], 'w'))
    print('RS_COLLECT', sys.argv[1], 'unrefuted', len(out), 'nodes', n, 'secs %.1f' % (time.time() - t))
    if out:
        lo = [min(float(c[i][0]) for c in out) for i in range(inst.n)]
        hi = [max(float(c[i][1]) for c in out) for i in range(inst.n)]
        print('ranges', [(round(a, 3), round(b, 3)) for a, b in zip(lo, hi)])
