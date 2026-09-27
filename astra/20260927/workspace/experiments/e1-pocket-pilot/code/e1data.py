"""E1 float data (from phase1/shared/e1_exact.json, 'float' field) and exact-ish constants."""
import json, math
E1 = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase1/shared/e1_exact.json'))
U = 4.675530093604550951634
SQ = {}
for s in E1['squares']:
    x, y, c, sn = s['float']
    SQ[s['i']] = (x, y, math.atan2(sn, c))
TH0 = SQ[8][2]            # 0.876068733976665640 rad
PHI7 = SQ[7][2]           # 0.639202... rad
def base_params():
    import word
    p = {k: 0.0 for k in word.PARAMS}
    p['th'] = TH0; p['p7'] = PHI7
    return p
