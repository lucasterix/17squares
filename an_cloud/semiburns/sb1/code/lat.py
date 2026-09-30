import json, math
from fractions import Fraction as F
exec(open('show.py').read().split("for fn in")[0])
P='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2'
for fn in [P+'/E/le4-atlas-exact/data/burns_F2_exact.json', P+'/F/fa-nearpack/burns_f10c4_exact.json', P+'/F/fa-nearpack/burns_f11c3_exact.json']:
    L,o=load(fn); til=[r for r in o if abs(r[3])>5]
    th=math.radians(min(til,key=lambda r:abs(r[3]+39.7))[3])
    c,s=math.cos(-th),math.sin(-th)
    ref=til[0]
    print(fn.split('/')[-1])
    for r in til:
        dx,dy=r[1]-ref[1],r[2]-ref[2]
        print('   %2d  u=%8.4f v=%8.4f  th=%.3f'%(r[0], c*dx-s*dy, s*dx+c*dy, r[3]))
