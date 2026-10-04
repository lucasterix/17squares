"""snredock-pilot-check: OWN exact re-run of the M4 control (non-author; stdlib Fractions; never -O).

Master M4 countercheck (research/master/construction-gate-20260925/CLASS_INVARIANCE_CHECK.json at 6943f6e7): rotate the
group G = {2, 6, 9, 15} of the joint-model witness W (research/master/joint-model-20260924/WITNESS_SIMPLE.json at
1a66aa9b; NOT a packing) by the rational rotation (cos, sin) = (3/5, 4/5) about the centroid of its centres, then translate
the group so that the bounding box of its 16 vertices is centred in [0, L]^2, L = 2337/500.  Own implementation from this
description; the master's and the producer's scripts are not imported.
Checks: inputs byte-identical to the Git blobs (read with `git show`, read-only); every square of the moved state contained;
all intra-group centre distances and relative frames preserved exactly; k (tilts > 1/64, decided by
1/64 - (1/64)^3/6 < sin(1/64) < 1/64) and the short-neighbour graph (|c_i - c_j|^2 < 5/4) before and after; the moved
state equals the master's CLASS_INVARIANCE_CHECK squares exactly; the producer's Stage-0 m4 result agrees.
Writes pc_m4_v1.json.  Replay: python pc_m4_v1.py
"""
import hashlib, json, os, subprocess, sys
from fractions import Fraction as F

if not __debug__:
    raise SystemExit('never run with -O')
HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.normpath(os.path.join(HERE, '..', 'snredock'))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
X64 = F(1, 64)


def git_blob(commit, path):
    return subprocess.run(['git', '-C', REPO, 'show', f'{commit}:{path}'], capture_output=True, check=True).stdout


w_raw = git_blob('1a66aa9b9c36af8a87fea6fc62318bf57ac7cf9c', 'research/master/joint-model-20260924/WITNESS_SIMPLE.json')
m_raw = git_blob('6943f6e7f78beb3605895f4732462cd02a3b83cb', 'research/master/construction-gate-20260925/CLASS_INVARIANCE_CHECK.json')
copies_equal = (w_raw == open(os.path.join(SN, 'inputs', 'WITNESS_SIMPLE.json'), 'rb').read(),
                m_raw == open(os.path.join(SN, 'inputs', 'master', 'CLASS_INVARIANCE_CHECK.json'), 'rb').read())
W = json.loads(w_raw)
M = json.loads(m_raw)
L = F(W['L'])
rows = [[F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])] for s in W['squares']]
G = [2, 6, 9, 15]
rc, rs = F(3, 5), F(4, 5)
if rc * rc + rs * rs != 1:
    raise ValueError("non-unit rotation")


def k_of(rs_):
    k, exc = 0, []
    for i, (x, y, c, s) in enumerate(rs_):
        m = min(abs(c), abs(s))
        if m >= X64:
            exc.append(i)
        elif m > X64 - X64 ** 3 / 6:
            raise ValueError('tilt undecided')
    return len(exc), exc


def graph(rs_):
    e = [[i, j] for i in range(17) for j in range(i + 1, 17) if (rs_[i][0] - rs_[j][0]) ** 2 + (rs_[i][1] - rs_[j][1]) ** 2 < F(5, 4)]
    par = list(range(17))

    def f(a):
        while par[a] != a:
            a = par[a]
        return a
    for i, j in e:
        par[f(i)] = f(j)
    comp = {}
    for i in range(17):
        comp.setdefault(f(i), []).append(i)
    return e, sorted(comp.values())


def verts(r):
    x, y, c, s = r
    return [(x + a * c - b * s, y + a * s + b * c) for a in (F(-1, 2), F(1, 2)) for b in (F(-1, 2), F(1, 2))]


gx = sum(rows[i][0] for i in G) / len(G)
gy = sum(rows[i][1] for i in G) / len(G)
new = [list(r) for r in rows]
for i in G:
    x, y, c, s = rows[i]
    dx, dy = x - gx, y - gy
    new[i] = [gx + rc * dx - rs * dy, gy + rs * dx + rc * dy, rc * c - rs * s, rs * c + rc * s]
vs = [v for i in G for v in verts(new[i])]
tx = (L - min(v[0] for v in vs) - max(v[0] for v in vs)) / 2
ty = (L - min(v[1] for v in vs) - max(v[1] for v in vs)) / 2
for i in G:
    new[i][0] += tx
    new[i][1] += ty
contained = all(0 <= vx <= L and 0 <= vy <= L for r in new for (vx, vy) in verts(r))
dist_ok = all((rows[i][0] - rows[j][0]) ** 2 + (rows[i][1] - rows[j][1]) ** 2 == (new[i][0] - new[j][0]) ** 2 + (new[i][1] - new[j][1]) ** 2
              for i in G for j in G)
# relative frames preserved: frame_i * conj(frame_j) unchanged
relf_ok = all((rows[i][2] * rows[j][2] + rows[i][3] * rows[j][3], rows[i][3] * rows[j][2] - rows[i][2] * rows[j][3]) ==
              (new[i][2] * new[j][2] + new[i][3] * new[j][3], new[i][3] * new[j][2] - new[i][2] * new[j][3]) for i in G for j in G)
unit_ok = all(r[2] * r[2] + r[3] * r[3] == 1 for r in new)
kb, eb = k_of(rows)
ka, ea = k_of(new)
Eb, Cb = graph(rows)
Ea, Ca = graph(new)
master_rows = [[F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])] for s in M['squares']]
equal_master = master_rows == new and F(M['L']) == L
prod = json.load(open(os.path.join(SN, 'controls', 'results', 'm4.json'), encoding='utf-8'))
prod_agree = (prod['before']['k'], prod['after']['k'], prod['before']['edges'], prod['after']['edges']) == (kb, ka, Eb, Ea)
out = {'tool': 'pc_m4_v1.py', 'scope': 'kinematic counterexample to k-invariance of the rigid parametrization; NOT a packing',
       'inputs_equal_git_blobs': {'WITNESS_SIMPLE': copies_equal[0], 'CLASS_INVARIANCE_CHECK': copies_equal[1]},
       'w_sha256': hashlib.sha256(w_raw).hexdigest(), 'group': G, 'rotation': ['3/5', '4/5'], 'translation': [str(tx), str(ty)],
       'contained': contained, 'intra_group_distances_preserved': dist_ok, 'relative_frames_preserved': relf_ok, 'unit_frames': unit_ok,
       'k_before': kb, 'k_after': ka, 'exceptional_after': ea, 'edges_before': len(Eb), 'edges_after': len(Ea),
       'components_before': len(Cb), 'components_after': len(Ca), 'equals_master_state_exactly': equal_master,
       'producer_stage0_m4_agrees': prod_agree}
out['PASS'] = all([copies_equal[0], copies_equal[1], contained, dist_ok, relf_ok, unit_ok, kb == 7, ka == 11, equal_master, prod_agree])
with open(os.path.join(HERE, 'pc_m4_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps(out, indent=1))
sys.exit(0 if out['PASS'] else 1)
