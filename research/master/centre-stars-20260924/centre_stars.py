"""Exact angle elimination for square-versus-incircle constraints.

Author implementation, independent audit pending. This is a NECESSARY
relaxation of square packing, not a full packing decision procedure.
Uses only rational arithmetic and one real square root at a time.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product, combinations


@dataclass(frozen=True)
class Quad:
    a: F
    b: F
    d: F

    def __post_init__(self):
        object.__setattr__(self, 'a', F(self.a))
        object.__setattr__(self, 'b', F(self.b))
        object.__setattr__(self, 'd', F(self.d))
        if self.d < 0:
            raise ValueError('The radicand must be nonnegative.')

    def coerce(self, other):
        if isinstance(other, Quad):
            if self.d != other.d:
                raise ValueError('Operations between different quadratic fields are forbidden.')
            return other
        return Quad(F(other), 0, self.d)

    def __add__(self, other):
        t = self.coerce(other)
        return Quad(self.a+t.a, self.b+t.b, self.d)
    __radd__ = __add__

    def __neg__(self):
        return Quad(-self.a, -self.b, self.d)

    def __sub__(self, other):
        return self + (-self.coerce(other))

    def __rsub__(self, other):
        return self.coerce(other) + (-self)

    def __mul__(self, other):
        t = self.coerce(other)
        return Quad(self.a*t.a+self.b*t.b*self.d, self.a*t.b+self.b*t.a, self.d)
    __rmul__ = __mul__

    def sign(self):
        a, b, d = self.a, self.b, self.d
        if not b or not d:
            return (a > 0)-(a < 0)
        if not a:
            return (b > 0)-(b < 0)
        if (a > 0) == (b > 0):
            return (a > 0)-(a < 0)
        difference = a*a-b*b*d
        return ((a > 0)-(a < 0))*((difference > 0)-(difference < 0))

    def __abs__(self):
        return self if self.sign() >= 0 else -self

    def positive_part(self):
        return self if self.sign() >= 0 else Quad(0, 0, self.d)

    def record(self):
        return {'rational': str(self.a), 'coefficient': str(self.b), 'radicand': str(self.d)}


def line_circle(A, B, C):
    """All real intersections of A*c+B*s=C with c*c+s*s=1."""
    A, B, C = map(F, (A, B, C))
    q = A*A+B*B
    if not q:
        return []
    d = q-C*C
    if d < 0:
        return []
    signs = (1,) if not d else (-1, 1)
    return [(Quad(A*C/q, -sign*B/q, d), Quad(B*C/q, sign*A/q, d)) for sign in signs]


def squared_distance_to_square(dx, dy, c, s):
    X, Y = dx*c+dy*s, dy*c-dx*s
    U, V = (abs(X)-F(1, 2)).positive_part(), (abs(Y)-F(1, 2)).positive_part()
    return U*U+V*V


def allowed(c, s, h, offsets):
    if (c*c+s*s-1).sign():
        raise ValueError('Candidate frame is not a unit vector.')
    if (abs(c)+abs(s)-2*h).sign() > 0:
        return False
    return all((squared_distance_to_square(dx, dy, c, s)-F(1, 4)).sign() >= 0
               for dx, dy in offsets)


def sensitive_squared_distance(r2):
    """r < (1+sqrt(2))/2, without a floating-point comparison."""
    return r2 < F(3, 4) or (r2-F(3, 4))**2 < F(1, 2)


def star(h, offsets):
    """Return an exact permitted frame, or None for an impossible star.

    Assumes centre distances >=1. Far circles impose no constraint.
    The closed boundaries and singleton orientation sets are retained.
    """
    h = F(h)
    offsets = [tuple(map(F, p)) for p in offsets]
    if h < F(1, 2) or any(dx*dx+dy*dy < 1 for dx, dy in offsets):
        return None
    near = [(dx, dy) for dx, dy in offsets if sensitive_squared_distance(dx*dx+dy*dy)]
    candidates = [(Quad(1, 0, 0), Quad(0, 0, 0))]
    for e, f in product((-1, 1), repeat=2):
        candidates.extend(line_circle(e, f, 2*h))
    for dx, dy in near:
        r2 = dx*dx+dy*dy
        for e in (-1, 1):
            candidates.extend(line_circle(dx, dy, e))
            candidates.extend(line_circle(dy, -dx, e))
        for e, f in product((-1, 1), repeat=2):
            candidates.extend(line_circle(e*dx+f*dy, e*dy-f*dx, r2+F(1, 4)))
    for c, s in candidates:
        if allowed(c, s, h, near):
            return {'cos': c.record(), 'sin': s.record(), 'sensitive_neighbours': len(near),
                    'candidates_generated': len(candidates)}
    return None


def packing_relaxation(L, centres):
    """Decide exactly the independent square/incircle relaxation at rational centres."""
    L = F(L)
    centres = [tuple(map(F, p)) for p in centres]
    if any(sum((a[k]-b[k])**2 for k in (0, 1)) < 1 for a, b in combinations(centres, 2)):
        return {'relaxation_feasible': False, 'reason': 'overlapping open incircles'}
    frames, failures = [], []
    for i, (x, y) in enumerate(centres):
        h = min(x, y, L-x, L-y)
        f = star(h, [(u-x, v-y) for j, (u, v) in enumerate(centres) if i != j])
        frames.append(f)
        if f is None:
            failures.append(i)
    return {'relaxation_feasible': not failures, 'impossible_stars': failures, 'frames': frames,
            'scope': 'Squares contained in the container and avoiding every other open incircle. Full square separation is NOT asserted.'}
