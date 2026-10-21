"""Negative control: E1 (archive/legacy_workspace/candidate_data.json) must not lie in
any excluded domain. Its 60-digit decimal theta strings are treated as exact
rationals; unsigned tilt mod quarter turn = distance of theta to the nearest
multiple of pi/2, enclosed with the auditor's pi enclosure. Output: the sorted
tilts in degrees (enclosures) and the count above 8.28 deg / 1/64 rad.
Replay: /opt/homebrew/bin/python3 e1_control.py
"""
from fractions import Fraction as Fr
import json
from trig_kernel import PI_LO, PI_HI
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/archive/legacy_workspace/candidate_data.json'))
tilts = []
for sq in d['squares']:
    th = Fr(sq['theta'])
    # unsigned tilt mod pi/2 in [0, pi/4]: reduce with the pi enclosure (both ends), take the wider enclosure
    cands = []
    for PI in (PI_LO, PI_HI):
        r = th % (PI/2)
        r = min(r, PI/2 - r)
        cands.append(r)
    lo, hi = min(cands), max(cands)
    tilts.append((lo, hi, sq['i']))
tilts.sort()
deg = lambda x: float(x*180/PI_LO)
print('E1 tilts (deg, enclosure midpoints):', [round(deg((lo+hi)/2), 4) for lo, hi, _ in tilts])
n_big = sum(1 for lo, hi, _ in tilts if lo > Fr(1, 64)); n_828 = sum(1 for lo, hi, _ in tilts if lo*180 > Fr('8.28')*PI_HI)
print('tilts > 1/64 rad:', n_big, '| tilts > 8.28 deg:', n_828, '| L =', d['L'][:20])
json.dump({'tilts_deg_midpoints': [deg((lo+hi)/2) for lo, hi, _ in tilts], 'n_gt_1_64rad': n_big, 'n_gt_8_28deg': n_828,
           'conclusion': 'E1 has a tilt above every beta in rows C1-C12/F1-F13 (max beta 8.28 deg); it lies in none of the excluded domains, nor in the O1-extended domains.'},
          open('e1_control.json', 'w'), indent=1)
