"""Load the E1 (Bidwell-type) packing from candidate_data.json (60-digit decimals) - floats for the eye."""
import json, math
D = json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
L = float(D['L'])
SQ = []
for s in D['squares']:
    x, y, c, sn = float(s['x']), float(s['y']), float(s['cos']), float(s['sin'])
    th = math.atan2(sn, c)
    SQ.append((x, y, c, sn, th))
def verts(x, y, c, s):
    return [(x + c*a - s*b, y + s*a + c*b) for (a, b) in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
if __name__ == '__main__':
    print('L =', L)
    for i,(x,y,c,s,th) in enumerate(SQ):
        thd = math.degrees(th) % 90
        print(f'{i:2d} x={x:.6f} y={y:.6f} theta_mod90={thd:9.5f}  w={abs(c)+abs(s):.6f}')
