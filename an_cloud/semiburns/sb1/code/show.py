import json, math, sys
from fractions import Fraction as F
P='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2'
def ang(c,s):
    a=math.degrees(math.atan2(float(F(s)),float(F(c))))
    a=a%90.0
    if a>45: a-=90
    return a
def load(fn):
    d=json.load(open(fn)); out=[]
    for i,s in enumerate(d['squares']):
        x=float(F(s['x'])); y=float(F(s['y']))
        out.append((i,x,y,ang(s['cos'],s['sin']), s.get('slot'), s.get('cls'), s.get('img')))
    return float(F(d['L'])), out
for fn in [P+'/E/le4-atlas-exact/data/burns_F2_exact.json', P+'/F/fa-nearpack/burns_f10c4_exact.json', P+'/F/fa-nearpack/burns_f11c3_exact.json']:
    L,o=load(fn); print(fn.split('/')[-1], 'L=%.10f'%L)
    for r in o: print('  %2d x=%.5f y=%.5f th=%8.3f  %s %s %s'%r)
