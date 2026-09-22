"""xaudit-family-F: INDEPENDENT Fraction-only enclosures (written from scratch; nothing imported
from family-F).  Every function returns (lo, hi) with lo <= true value <= hi.
pi: Machin 16 atan(1/5) - 4 atan(1/239) with explicit alternating-series tail bounds.
sin, cos on [0,1] rad: Taylor partial sums, alternating with decreasing terms -> bracket by
the next term's magnitude.
"""
from fractions import Fraction as Fr

def atan_inv_enc(n, N=40):
    """(lo, hi) for atan(1/n), n >= 2, via alternating series; error <= next term."""
    x = Fr(1, n)
    s = Fr(0)
    for k in range(N):
        s += Fr((-1) ** k) * x ** (2 * k + 1) / (2 * k + 1)
    tail = x ** (2 * N + 1) / (2 * N + 1)
    return s - tail, s + tail

def pi_enc():
    a5 = atan_inv_enc(5); a239 = atan_inv_enc(239)
    lo = 16 * a5[0] - 4 * a239[1]
    hi = 16 * a5[1] - 4 * a239[0]
    return lo, hi

PI_LO, PI_HI = pi_enc()
# independent sanity anchor (30 digits of pi, typed from memory: 3.141592653589793238462643383279)
_PI30 = Fr(3141592653589793238462643383279, 10 ** 30)
assert abs(_PI30 - PI_LO) < Fr(1, 10 ** 29) and PI_HI - PI_LO < Fr(1, 10 ** 40)  # 30-digit anchor within 1e-29; enclosure width < 1e-40

def cos_enc_pt(x, N=30):
    """x rational in [0,1]. bracket of cos x."""
    assert 0 <= x <= 1
    s = Fr(0); term = Fr(1)
    for k in range(N):
        s += term
        term = -term * x * x / ((2 * k + 1) * (2 * k + 2))
    t = abs(term)
    return s - t, s + t

def sin_enc_pt(x, N=30):
    assert 0 <= x <= 1
    s = Fr(0); term = Fr(x)
    for k in range(N):
        s += term
        term = -term * x * x / ((2 * k + 2) * (2 * k + 3))
    t = abs(term)
    return s - t, s + t

def angle_rad_enc(val, unit):
    """enclosure of the angle in radians; val rational; unit 'deg' or 'rad'."""
    v = Fr(val)
    if unit == 'rad':
        return v, v
    assert unit == 'deg'
    return v * PI_LO / 180, v * PI_HI / 180

def trig_enc(val, unit):
    """(cos_lo, cos_hi, sin_lo, sin_hi) for an angle in [0, pi/4]."""
    rlo, rhi = angle_rad_enc(val, unit)
    assert 0 <= rlo <= rhi < Fr(8, 10)   # comfortably inside [0, pi/4]
    clo = cos_enc_pt(rhi)[0]; chi = cos_enc_pt(rlo)[1]   # cos decreasing
    slo = sin_enc_pt(rlo)[0]; shi = sin_enc_pt(rhi)[1]   # sin increasing
    return clo, chi, slo, shi

def w_enc(val, unit):
    clo, chi, slo, shi = trig_enc(val, unit)
    return clo + slo, chi + shi

def sincos_enc(val, unit):
    clo, chi, slo, shi = trig_enc(val, unit)
    assert clo >= 0 and slo >= 0
    return slo * clo, shi * chi

if __name__ == "__main__":
    print("pi in [%.20f, %.20f]" % (float(PI_LO), float(PI_HI)))
    for a, u in ((Fr(0), 'deg'), (Fr(1, 2), 'deg'), (Fr(1, 64), 'rad'), (Fr(373, 50), 'deg'),
                 (Fr(15, 2), 'deg'), (Fr(8), 'deg'), (Fr(81, 10), 'deg'), (Fr(41, 5), 'deg'), (Fr(42, 5), 'deg')):
        lo, hi = w_enc(a, u)
        print("w(%s %s) in [%.16f, %.16f]  width %.1e" % (a, u, float(lo), float(hi), float(hi - lo)))
