#!/usr/bin/env python3
"""FLOAT sanity check: evaluate the verbatim-copied source formulas (gen/e1_formulas.tex) at t0 (50 digits)
and compare with the floats stored in e1_exact.json. Exit 0 iff all agree to 1e-12."""
import json, re, sys
import mpmath as mp
mp.mp.dps = 50
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'))
t = mp.mpf(d['t0_float'])
Wn = d['W_num_desc']; Wd = d['W_den']
w = sum(mp.mpf(c) * t**(len(Wn) - 1 - i) for i, c in enumerate(Wn)) / Wd
T = t**2 + 1; D = t**2 - 2*t - 1
L = (t+1)*(t+5)/(1+2*t-t**2)
F = {
 3: ((t**6-12*t**5-9*t**4-13*t**2-4*t-3)/(2*T**2*D), -(t**6+12*t**5-9*t**4+16*t**3+11*t**2+4*t+5)/(2*T**2*D)),
 8: (-(t**6+4*t**5+7*t**4+24*t**3+11*t**2+4*t+5)/(2*T**2*D), (t**6-8*t**5-13*t**4-16*t**3-5*t**2-8*t-7)/(2*T**2*D)),
 0: (-(3*t**8-8*t**6+56*t**5+30*t**4+32*t**3+16*t**2+8*t+7)/(2*T**3*D), (t**8+4*t**7-36*t**6-36*t**5-18*t**4-20*t**3-20*t**2-12*t-7)/(2*T**3*D)),
 5: (-(t**4+16*t**3+10*t**2+8*t+9)/(2*T*D), (3*t**2+2*t+5)/(2*T)),
 13: ((151*t**6-1052*t**5-2151*t**4-2651*t**2-948*t-349)/(250*T**2*D), (125*t**6-2052*t**5+979*t**4-2000*t**3-1521*t**2+52*t-375)/(250*T**2*D)),
 4: (-(21*t**6+8*t**5+379*t**4+600*t**3+479*t**2+192*t+121)/(50*T**2*D), (75*t**6-308*t**5-359*t**4-400*t**3-159*t**2-92*t-125)/(50*T**2*D)),
}
x7 = (t**2*w**4-6*t**2*w**3+4*t**2*w**2+10*t**2*w+3*t**2-w**4-2*w**3-4*w**2-2*w-3)/(2*(t-1)*(t+1)*(w**2+1)**2)
y7 = -(3*t**4*w**4-2*t**4*w**3-8*t**4*w**2-2*t**4*w+5*t**4+10*t**3*w**4+4*t**3*w**3+48*t**3*w**2+4*t**3*w+6*t**3
       +6*t**2*w**4+4*t**2*w**3+24*t**2*w**2+4*t**2*w+2*t**2-10*t*w**4-4*t*w**3-16*t*w**2-4*t*w-6*t
       -9*w**4-2*w**3-16*w**2-2*w-7)/(2*(t-1)*(t+1)*(w**2+1)**2*D)
F[7] = (x7, y7)
y15 = -(t**4+14*t**3+6*t**2-6*t-7)/(2*(t-1)*(t+1)*D)
x10 = (2*t**3+7*t**2+2*t+3)/(2*T)
c = (1-t**2)/(1+t**2); s = 2*t/(1+t**2); c7 = (1-w**2)/(1+w**2); s7 = 2*w/(1+w**2)
sq = {q['i']: q['float'] for q in d['squares']}
err = 0.0
for i, (x, y) in F.items():
    err = max(err, abs(float(x) - sq[i][0]), abs(float(y) - sq[i][1]))
err = max(err, abs(float(y15) - sq[15][1]), abs(float(x10) - sq[10][0]), abs(float(L) - float(mp.mpf(d['U_float'].split()[0].strip('[')))))
for i in (0, 3, 4, 5, 8, 13):
    err = max(err, abs(float(c) - sq[i][2]), abs(float(s) - sq[i][3]))
err = max(err, abs(float(c7) - sq[7][2]), abs(float(s7) - sq[7][3]))
# chain identity L(cos+sin) = 3 + 2cos + 3 sin
chain = L*(c+s) - (3 + 2*c + 3*s)
Pt = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
ok_pt = Pt == d['P_t_desc']
print('max |formula - e1_exact float| =', err, ' w0 =', mp.nstr(w, 25), ' chain residual =', mp.nstr(chain, 5),
      ' theta_B deg =', mp.nstr(mp.degrees(2*mp.atan(t)), 15), ' theta_7 deg =', mp.nstr(mp.degrees(2*mp.atan(w)), 15),
      ' P_t matches json:', ok_pt, ' U =', mp.nstr(L, 30))
sys.exit(0 if (err < 1e-12 and abs(chain) < 1e-40 and ok_pt) else 1)
