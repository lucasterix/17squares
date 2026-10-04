"""SN-REDOCK classifier and duplicate rule, version sn_classify_v1 (Python 3 standard library only).

M4 correction (master finding, research/master/construction-gate-20260925/REPORT.md): rigid group motion does NOT
preserve k or the short-neighbour graph. Every output state is therefore classified afresh from its ACTUAL poses;
the six initial group labels are only a parametrization and are never used as an invariant here.

EXACT classification (rational poses x, y, cos, sin with cos^2 + sin^2 = 1 exactly):
  unsigned tilt t in [0, pi/4] satisfies sin t = m := min(|cos|, |sin|).  t > 1/64  <=>  m > sin(1/64)
  (sin is increasing on [0, pi/2]).  sin(1/64) is irrational, so m != sin(1/64); it is decided exactly by the
  alternating Taylor partial sums S_1 > S_3 > ... > sin(1/64) > ... > S_4 > S_2 (x = 1/64 < 1): more terms are
  taken until m lies strictly outside [S_even, S_odd]; after 40 terms the square would be reported 'undecided'
  (never happens for rational m that differs from sin(1/64) by more than ~1e-300; recorded, never guessed).
  k = number of squares with t > 1/64.  Short-neighbour edge {i, j}  <=>  (x_i-x_j)^2 + (y_i-y_j)^2 < 5/4, exact.
FLOAT classification (engine states, poses x, y, theta as IEEE doubles; labelled 'float'):
  short-neighbour edges exactly on the binary values (Fraction(float) is exact); tilt from theta folded modulo pi/2
  in double arithmetic, decided only if |tilt - 1/64| > 1e-9 (double error of the fold < 1e-15), else 'undecided'.

DUPLICATE RULE (preregistered; used for the DISTINCT-success count, never to increase any count):
  Two zero-overlap output states A, B (containers L_A, L_B) describe the SAME PACKING iff for one of the 8
  symmetries sigma of the square container (x -> L-x, y -> L-y, x <-> y and compositions) there is a bijection
  between the 17 squares of sigma(A) and of B, IGNORING square labels, with every matched pair satisfying
  max(|dx|, |dy|) <= TAU_POS = 1e-3 and circular distance of the frame angles modulo pi/2 <= TAU_ANG = 1e-3 rad.
  A frame angle theta enters only modulo pi/2 (a unit square is invariant under rotation by pi/2 about its centre),
  and an orientation-reversing sigma maps it to -theta (mod pi/2).  Hence every D4 element of a group and every
  continuous group rotation that produce the same set of squares give the same key.  Label-free matching merges at
  least everything a label-ordered rule, or a rule unordered only within identical-shape groups, would merge, so it
  can never inflate the distinct count relative to those rules; justification: a packing is a SET of 17 congruent
  closed unit squares, labels are a parametrization only.  With TAU_POS < 1/2 the match is unique for zero-overlap
  states (centres of unit squares with disjoint interiors are >= 1 apart); if a square nevertheless has != 1
  candidate the pair is declared 'ambiguous' and treated as a DUPLICATE (conservative).
  Start duplicates (two preregistered starts whose expanded INITIAL poses coincide label-wise within 1e-9 up to
  angles modulo pi/2) are flagged 'duplicate_start' and counted once.
"""
import math
from fractions import Fraction as F

THR = F(1, 64)
FIVE_QUARTERS = F(5, 4)
TAU_POS = 1e-3
TAU_ANG = 1e-3
TAU_START = 1e-9
HALF_PI = math.pi / 2


# ---------------------------------------------------------------- exact ----
def exact_rows(data):
    """{L, squares:[{x,y,cos,sin}]} with integer or 'p/q' strings -> (L, [(x,y,c,s)]); raises on non-unit frames."""
    L = F(data['L'])
    rows = []
    for r in data['squares']:
        q = tuple(F(r[k]) for k in ('x', 'y', 'cos', 'sin'))
        if q[2] * q[2] + q[3] * q[3] != 1:
            raise ValueError('non-unit frame')
        rows.append(q)
    return L, rows


def tilt_exceeds_exact(c, s, thr=THR):
    """True iff the unsigned tilt of the frame (c, s) exceeds thr (thr must be 1/64 here); exact."""
    if thr != THR:
        raise ValueError('only 1/64 is supported')
    m = min(abs(c), abs(s))
    if m == 0:
        return False
    x = thr
    term = x
    lo = hi = None
    S = F(0)
    for n in range(40):
        S += term if n % 2 == 0 else -term
        if n % 2 == 0:
            hi = S          # odd-degree partial sums ending with a + term are upper bounds
        else:
            lo = S          # ... ending with a - term are lower bounds
        if hi is not None and m > hi:
            return True
        if lo is not None and m < lo:
            return False
        term = term * x * x / ((2 * n + 2) * (2 * n + 3))
    return None


def graph_exact(rows):
    n = len(rows)
    edges = []
    for i in range(n):
        for j in range(i + 1, n):
            dx = rows[i][0] - rows[j][0]
            dy = rows[i][1] - rows[j][1]
            if dx * dx + dy * dy < FIVE_QUARTERS:
                edges.append([i, j])
    return edges


def components(n, edges):
    par = list(range(n))

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for i, j in edges:
        a, b = f(i), f(j)
        if a != b:
            par[a] = b
    comp = {}
    for i in range(n):
        comp.setdefault(f(i), []).append(i)
    return sorted(sorted(c) for c in comp.values())


def tilt_deg_float(c, s):
    m = min(abs(float(c)), abs(float(s)))
    return math.degrees(math.asin(min(1.0, m)))


def classify_exact(rows):
    exc, und = [], []
    for i, (x, y, c, s) in enumerate(rows):
        t = tilt_exceeds_exact(c, s)
        if t is None:
            und.append(i)
        elif t:
            exc.append(i)
    edges = graph_exact(rows)
    tilts = [tilt_deg_float(r[2], r[3]) for r in rows]
    return {'mode': 'exact', 'k': len(exc), 'k_decided': not und, 'exceptional': exc, 'undecided': und,
            'short_neighbour_edges': edges, 'n_edges': len(edges), 'components': components(len(rows), edges),
            'max_tilt_deg_float': max(tilts), 'tilts_deg_float': [round(t, 9) for t in tilts]}


# ---------------------------------------------------------------- float ----
def fold(theta):
    return theta - round(theta / HALF_PI) * HALF_PI


def classify_float(poses):
    """poses: list of (x, y, theta) doubles.  Label: float classification of a float state (discovery)."""
    exc, und = [], []
    tilts = []
    for i, (x, y, th) in enumerate(poses):
        t = abs(fold(th))
        tilts.append(math.degrees(t))
        if abs(t - 1 / 64) <= 1e-9:
            und.append(i)
        elif t > 1 / 64:
            exc.append(i)
    rows = [(F(x), F(y)) for (x, y, th) in poses]
    n = len(rows)
    edges = []
    for i in range(n):
        for j in range(i + 1, n):
            dx = rows[i][0] - rows[j][0]
            dy = rows[i][1] - rows[j][1]
            if dx * dx + dy * dy < FIVE_QUARTERS:
                edges.append([i, j])
    return {'mode': 'float (discovery; edges exact on the binary values, tilts with margin 1e-9)',
            'k': len(exc), 'k_decided': not und, 'exceptional': exc, 'undecided': und,
            'short_neighbour_edges': edges, 'n_edges': len(edges), 'components': components(n, edges),
            'max_tilt_deg_float': max(tilts) if tilts else None}


# ------------------------------------------------------- duplicate rule ----
def _alpha(theta):
    a = math.fmod(theta, HALF_PI)
    if a < 0:
        a += HALF_PI
    if a >= HALF_PI:
        a -= HALF_PI
    return a


def _angdist(a, b):
    d = abs(a - b) % HALF_PI
    return min(d, HALF_PI - d)


def container_image(poses, L, k):
    """k in 0..7: bit 4 = swap x<->y, bit 1 = x -> L-x, bit 2 = y -> L-y (applied after the swap)."""
    out = []
    refl = ((k >> 2) & 1) + (k & 1) + ((k >> 1) & 1)
    for (x, y, th) in poses:
        if k & 4:
            x, y = y, x
        if k & 1:
            x = L - x
        if k & 2:
            y = L - y
        a = _alpha(th)
        if refl % 2 == 1:
            a = (HALF_PI - a) % HALF_PI
        out.append((x, y, a))
    return out


def same_packing(A, LA, B, LB, tau_pos=TAU_POS, tau_ang=TAU_ANG):
    """Label-free comparison under the 8 container symmetries.  Returns (verdict, sigma) with verdict in
    {'same', 'different', 'ambiguous'}; 'ambiguous' is treated as a duplicate by the caller."""
    if len(A) != len(B):
        return 'different', None
    Bn = [(x, y, _alpha(th)) for (x, y, th) in B]
    ambiguous = False
    for k in range(8):
        Ak = container_image(A, LA, k)
        used = set()
        ok = True
        for (x, y, a) in Ak:
            cand = [j for j, (u, v, b) in enumerate(Bn)
                    if max(abs(x - u), abs(y - v)) <= tau_pos and _angdist(a, b) <= tau_ang]
            if len(cand) != 1 or cand[0] in used:
                if len(cand) > 1 or (len(cand) == 1 and cand[0] in used):
                    ambiguous = True
                ok = False
                break
            used.add(cand[0])
        if ok:
            return 'same', k
    return ('ambiguous' if ambiguous else 'different'), None


def same_start(A, B, tau=TAU_START):
    """Label-ordered comparison of two INITIAL expanded states (angles modulo pi/2); no container symmetry."""
    if len(A) != len(B):
        return False
    for (x, y, th), (u, v, ph) in zip(A, B):
        if max(abs(x - u), abs(y - v)) > tau or _angdist(_alpha(th), _alpha(ph)) > tau:
            return False
    return True


# ------------------------------------------------ consistency flags (S4) ----
EXT461 = F(461300, 99853)
V = F(11689, 2500)


def consistency_flags(L, cls):
    """Flags for escalation (S4) on an EXACTLY admitted packing at side L; NOT determinations of any theorem's
    scope.  Checked against admitted unrestricted statements only; no k = 7 statement is used."""
    flags = []
    if L <= EXT461:
        flags.append('side <= 461300/99853 (EXT461 lower bound)')
    if L <= V and cls['k_decided'] and cls['k'] < 3:
        flags.append('fewer than three tilts > 1/64 at side <= V (F15 / H16W105 scope: escalate)')
    if L <= V and cls['max_tilt_deg_float'] is not None and cls['max_tilt_deg_float'] <= 9.0 + 1e-9:
        flags.append('max tilt <= 9 degrees (float) at side <= V (CM9 scope: escalate)')
    return flags
