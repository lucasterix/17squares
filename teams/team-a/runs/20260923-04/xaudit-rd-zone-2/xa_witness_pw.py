"""xa_witness_pw.py -- consistency control of the certified curves against the producer's exact covering
witnesses (run 03, witness_cover_T*.json; data only).  Each witness square Q_i (centre g_kl + (u,v), signed
tilt 2 atan(tau)) is an actual unit square; hence every certified bin [a,b] -> theta containing its unsigned
tilt must satisfy I_W(Q_i) >= theta.  We evaluate I_W(Q_i) EXACTLY (own Green kernel) for WA and WB and
compare with theta of every bin (from the producer's spec_curves bins, i.e. the bins the auditor certifies)
containing the tilt; a violation would refute a certificate.  Also prints sum_i (1 - I_W(Q_i)), which
(PW) at every phase forces to be >= 1 (integrate (PW) against W)."""
import os, json, sys
from fractions import Fraction as Fr
from xa_kernel import S, D, Band, load_weight, rot_u, atan_bracket, PI_LO, PI_HI, square_ccw
HERE = os.path.dirname(os.path.abspath(__file__))
R3 = os.path.join(HERE, '..', '..', '20260923-03', 'rd-zone-2')
BINS = {'WA': [(0,6,'451/500'),(6,8,'451/500'),(8,9,'451/500'),(9,'19/2','437/500'),('19/2','39/4','107/125'),('39/4',10,'417/500'),(10,'21/2','79/100'),('21/2',11,'187/250'),(11,'23/2','709/1000')],
        'WB': [(0,6,'447/500'),(6,8,'447/500'),(8,9,'447/500'),(9,'19/2','447/500'),('19/2','39/4','869/1000'),('39/4','99/10','853/1000'),('99/10',10,'843/1000'),(10,'41/4','41/50'),('41/4','21/2','793/1000'),('21/2',11,'149/200'),(11,'23/2','7/10')]}
ok = True
for nm, fn in (('WA', 'WA_9x8_105.json'), ('WB', 'WB_95x8_10.json')):
    B = Band(load_weight(os.path.join(R3, 'r04', 'weights', fn))[0])
    for wf in ('witness_cover_T10.25.json', 'witness_cover_T10.5.json', 'witness_cover_T11.json'):
        J = json.load(open(os.path.join(R3, wf)))
        tot = Fr(0); worst = None
        for p in J['pinwheels']:
            k, l = p['cell']; tau = Fr(p['tau'])
            c, s = rot_u(abs(tau))
            if tau < 0: s = -s
            v = B.integral(square_ccw(k * S + D / 2 + Fr(p['u']), l * S + D / 2 + Fr(p['v']), c, s, Fr(1, 2)))
            tot += 1 - v
            lo, hi = atan_bracket(abs(tau))            # unsigned tilt in [2lo, 2hi] rad
            for (a, b, th) in BINS[nm]:
                a, b, th = Fr(a), Fr(b), Fr(th)
                # bin certainly contains the tilt if a*pi/180 <= 2lo and 2hi <= b*pi/180
                if a * PI_HI / 180 <= 2 * lo and 2 * hi <= b * PI_LO / 180:
                    marg = v - th
                    worst = marg if worst is None else min(worst, marg)
                    ok &= v >= th
        print(f'{nm} {wf}: sum(1 - I_W) = {float(tot):.4f} (>= 1: {tot >= 1}); min over squares of I_W - theta(bin) = {float(worst):.5f}')
        ok &= tot >= 1
print('XA WITNESS-PW CONTROL:', 'PASS' if ok else 'FAIL')
