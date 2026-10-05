"""SEMI-Burns pocket tube: g10 box for the pocket sub-packing (F2 labels) and a window_chain B&B on it.
Box spec (all rational): for pocket square q: x in X_q + [xlo_q, xhi_q], y in Y_q + [ylo_q, yhi_q],
angle in phi0_q + [elo_q, ehi_q] (phi0_q = Pythagorean reference of Burns F2 angle, g10 Config snapping).
usage (module): make_box(spec) ; solve_box(spec, target, budget) -> (cert or None, stats)"""
import sys, os, json, math, time, resource
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../g10src'); sys.path.insert(0, HERE)
import assemble, tighten, window_chain as wc
import bgeom as g
assemble.Node.PARVER = 2
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
POCKET = [3, 14, 11, 10, 16, 13, 9, 4]
BLOCK = [14, 11, 10, 4]
DEG = F(314159265358979, 18000000000000000)   # < pi/180 (rounded down); used only to TURN degrees into rational rad


def deg(v):
    return F(v) * DEG


def pocket_cfg(core=POCKET):
    P, L = g.load_f2()
    return assemble.Config('F2pocket', [P[i] for i in core], L), core


def box_from_params(cfg, core, rp, ra, beta=(0, 0), shift=None, pad=None):
    """uniform half-widths rp (pos), ra (rad) around Burns F2 + collective block rotation beta=[b0,b1] (rad) +
    optional per-square centre shifts shift[q]=(dx,dy) and per-square extra position pads pad[q]=(xl,xh,yl,yh)."""
    rp = F(rp); ra = F(ra)
    n = cfg.n
    X = list(cfg.X); Y = list(cfg.Y)
    xlo, xhi, ylo, yhi, elo, ehi = [], [], [], [], [], []
    for t, q in enumerate(core):
        dx, dy = (shift or {}).get(q, (F(0), F(0)))
        pl = (pad or {}).get(q, (F(0), F(0), F(0), F(0)))
        xlo.append(F(dx) - rp - pl[0]); xhi.append(F(dx) + rp + pl[1])
        ylo.append(F(dy) - rp - pl[2]); yhi.append(F(dy) + rp + pl[3])
        b0, b1 = (F(beta[0]), F(beta[1])) if q in BLOCK else (F(0), F(0))
        elo.append(b0 - ra); ehi.append(b1 + ra)
    # g10 boxes are symmetric in position about cfg.X: re-centre the Config
    Xc = [X[t] + (xlo[t] + xhi[t]) / 2 for t in range(n)]; Yc = [Y[t] + (ylo[t] + yhi[t]) / 2 for t in range(n)]
    rx = [(xhi[t] - xlo[t]) / 2 for t in range(n)]; ry = [(yhi[t] - ylo[t]) / 2 for t in range(n)]
    c2 = assemble.Config.__new__(assemble.Config)
    c2.__dict__.update(cfg.__dict__)
    c2.X = Xc; c2.Y = Yc
    return (c2, rx, ry, elo, ehi)


def solve_box(box, target=U_hi, budget=60, rounds=8, max_nodes=150):
    bud = wc.Budget(budget)
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
    cert = wc.solve(box[0], box, target, bud, rounds=rounds, max_nodes=max_nodes)
    cpu = resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0
    return cert, dict(ok=cert is not None, evals=bud.evals, closed=bud.closed, cpu=round(cpu, 1),
                      min_open=None if bud.min_open is None else float(bud.min_open - target))


if __name__ == '__main__':
    # usage: ptube.py rp ra_deg beta0_deg beta1_deg budget [target|Uhi] [tag]
    rp = F(sys.argv[1]); ra = deg(sys.argv[2]); b0 = deg(sys.argv[3]); b1 = deg(sys.argv[4]); budget = int(sys.argv[5])
    tgt = U_hi if (len(sys.argv) <= 6 or sys.argv[6] == 'Uhi') else F(sys.argv[6])
    tag = sys.argv[7] if len(sys.argv) > 7 else 'p'
    cfg, core = pocket_cfg()
    box = box_from_params(cfg, core, rp, ra, (b0, b1))
    cert, st = solve_box(box, tgt, budget)
    st.update(rp=sys.argv[1], ra_deg=sys.argv[2], beta=[sys.argv[3], sys.argv[4]], budget=budget, target=str(tgt) if tgt != U_hi else 'Uhi')
    if cert is not None:
        fn = HERE + '/../certs/ptube_%s_%s_%s_%s_%s.json' % (tag, sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
        json.dump(cert, open(fn, 'w')); st['cert'] = fn
    print(json.dumps(st), flush=True)
