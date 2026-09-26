"""validation cases (exact trees n=5..8).  s_prof = the profile's float optimum
(DFS+LP-polish, engine.profile_optimum; 'ub' = only an upper bound, DFS at s-1e-7 incomplete)."""
import math
S5 = 2 + 1 / math.sqrt(2)
OPT = {
    'n5_base': (S5, 'exact (known s5 packing, this profile)'),
    'n6_axis': (3.0, 'exact (floor(L)^2 bound)'),
    'n7_axis': (3.0, 'exact'),
    'n8_axis': (3.0, 'exact'),
    'n6_3x0_3x45': (3.023689270621825, 'float, DFS complete at s-1e-7 (11088 nodes)'),
    'n6_4x0_2x30': (3.0, 'float, DFS complete at s-1e-7 (559 nodes)'),
    'n7_4x0_3x30': (3.1471143170299736, 'float, DFS complete at s-1e-7 (109018 nodes)'),
    'n8_5x0_3x20': (3.2817127641115773, 'float, +-2e-7 (TOL_PACK loop)'),
    'n8_4x0_4x45': (3.474873734152917, 'float upper bound (DFS at s-1e-7 incomplete >3e5 nodes)'),
    'n8_rand': (3.6256267443111403, 'float upper bound (DFS at s-1e-7 incomplete >3e5 nodes)'),
}
ANG = {
    'n5_base': [0, 0, 0, 0, 45],
    'n6_axis': [0] * 6, 'n7_axis': [0] * 7, 'n8_axis': [0] * 8,
    'n6_3x0_3x45': [0, 0, 0, 45, 45, 45],
    'n6_4x0_2x30': [0, 0, 0, 0, 30, 30],
    'n7_4x0_3x30': [0, 0, 0, 0, 30, 30, 30],
    'n8_5x0_3x20': [0, 0, 0, 0, 0, 20, 20, 20],
    'n8_4x0_4x45': [0, 0, 0, 0, 45, 45, 45, 45],
    'n8_rand': [0, 7.3, 13.1, 21.7, 28.9, 33.3, 39.2, 44.0],
    # profiles whose optimum is computed on the fly (validate.py --opt)
    'n5_2x30': [0, 0, 0, 30, 30],
    'n5_mix': [0, 0, 20, 20, 40],
    'n7_6x0_1x45': [0, 0, 0, 0, 0, 0, 45],
}
CASES = {}
def add(base, eps, ctrl=1e-3, **kw):
    s, note = OPT.get(base, (None, 'computed on the fly'))
    name = '%s_e%d' % (base, round(-math.log10(eps)))
    CASES[name] = dict(base=base, angles=ANG[base], eps=eps, s_prof=s, L=(s - eps) if s else None,
                       ctrl_eps=ctrl, note=note, **kw)
for b in ['n5_base']:
    add(b, 1e-2); add(b, 1e-3)
for b in ['n6_axis', 'n7_axis', 'n8_axis']:
    add(b, 1e-2)
add('n6_4x0_2x30', 1e-3)
add('n6_3x0_3x45', 1e-2); add('n6_3x0_3x45', 1e-3); add('n6_3x0_3x45', 1e-5)
add('n5_2x30', 1e-3); add('n5_mix', 1e-3)
add('n7_4x0_3x30', 1e-2); add('n7_4x0_3x30', 1e-3)
add('n7_6x0_1x45', 1e-3)
add('n8_5x0_3x20', 1e-2); add('n8_5x0_3x20', 1e-3)
add('n8_4x0_4x45', 1e-2)
add('n8_rand', 1e-2)
add('n7_4x0_3x30', 1e-5)
add('n8_4x0_4x45', 1e-3)
add('n8_rand', 1e-3)
ORDER = list(CASES.keys())
