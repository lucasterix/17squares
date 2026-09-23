"""Exact level-A+L counter-configurations for every constant hole pattern (Task 3).

Building blocks (exact rationals):
  COVER(k,l): square of tilt atan(21/220) = 5.45 deg centred at the centre of hole box C_k x C_l
              (contains the box, meets no other box; footprints only on bands k and l);
  HIDE(i,j,sx,sy): square of tilt atan(3/4) = 36.87 deg centred at the gap-intersection centre
              (i s + d/2, j s + d/2) shifted by (sx, sy)*13/2000 (|shift| > (f-d)/2 = 0.00641), so
              that its footprints touch only the band on the shift side; zero band-box area.
For each of the 21 D4 orbit representatives, the script searches triples of blocks (at most two
COVER) and returns the first triple that passes witness_check.py at level A+L (exact).  The search
order and blocks are deterministic.  usage: python3 witness_all_constant.py  -> witnesses_constant.json"""
import json, itertools, io, contextlib
from fractions import Fraction as F
import witness_check as WC
import holes_classify as HC

V = F(11689, 2500); S = F(3937, 4000); D_ = V - 4 * S; H = S - D_
SH = F(13, 2000)

def cover(k, l):
    return dict(x=str(k * S + D_ + H / 2), y=str(l * S + D_ + H / 2), cos="220/221", sin="21/221", kind=f"COVER{(k, l)}")

def hide(i, j, sx, sy):
    return dict(x=str(i * S + D_ / 2 + sx * SH), y=str(j * S + D_ / 2 + sy * SH), cos="4/5", sin="3/5", kind=f"HIDE{(i, j, sx, sy)}")

def gap_options(labels):
    """interior gap index g in {1,2,3} with shift direction towards an allowed band: -1 touches C_{g-1}, +1 touches C_g"""
    out = []
    for g in (1, 2, 3):
        if g - 1 in labels: out.append((g, -1))
        if g in labels: out.append((g, +1))
    return out

def blocks(holes):
    K = [k for k, l in holes]; L = [l for k, l in holes]
    bl = [cover(k, l) for (k, l) in holes]
    for (i, sx) in gap_options(K):
        for (j, sy) in gap_options(L):
            bl.append(hide(i, j, sx, sy))
    return bl

def fast_disjoint(a, b):
    ax, ay, bx, by = F(a['x']), F(a['y']), F(b['x']), F(b['y'])
    return abs(ax - bx) >= F(3, 2) or abs(ay - by) >= F(3, 2) or (abs(ax - bx) > F(9, 10) and abs(ay - by) > F(9, 10))

def main():
    reps = [r for r in json.load(open('holes_classify.json'))['representatives'] if r['type'] == 'C']
    out = []
    for r in reps:
        holes = [tuple(r['supports'][0][0]), tuple(r['supports'][1][0])]
        bl = blocks(holes)
        found = None
        for tri in itertools.combinations(bl, 3):
            if sum(1 for b in tri if b['kind'].startswith('COVER')) > 2:
                continue
            if not all(fast_disjoint(a, b) for a, b in itertools.combinations(tri, 2)):
                continue
            W = dict(holes=[list(h) for h in holes], squares=[{k: v for k, v in b.items() if k != 'kind'} for b in tri])
            json.dump(W, open('_tmp_w.json', 'w'))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rep = WC.main('_tmp_w.json')
            if rep['LEVEL_P0_R3_LAB']:
                found = dict(holes=W['holes'], cls=r['cls'], rel=r['rel'], blocks=[b['kind'] for b in tri], squares=W['squares'],
                             tilts=rep['P0']['tilts_deg'], G_areas=rep['R3']['G_areas'], R1_ok=rep['R1']['ok'],
                             R1_first_violation=rep['R1']['first_violation'], LP_ok=rep['LP']['ok'])
                break
        out.append(found or dict(holes=[list(h) for h in holes], cls=r['cls'], rel=r['rel'], blocks=None))
        print(holes, r['cls'], r['rel'], '->', found['blocks'] if found else 'NO LEVEL-A+L WITNESS FROM THESE BLOCKS',
              ('R1 ok' if found and found['R1_ok'] else 'R1 fails') if found else '')
    import os
    os.remove('_tmp_w.json')
    json.dump(out, open('witnesses_constant.json', 'w'), indent=1)
    n = sum(1 for o in out if o.get('blocks'))
    print('WITNESS_ALL_CONSTANT', n, 'of', len(out), 'orbits have an exact level-A+L witness')

if __name__ == '__main__':
    main()
