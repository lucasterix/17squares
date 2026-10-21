"""DISCOVERY ONLY (floats). For each 16-square configuration file (formats of c14-rev5-lemmas/obstruction
and adversary-rks1/pack16), compute on a grid the clearance function
   c(p) = min over the 16 squares Q of dist(p, Q)
for p in [1/2, V-1/2]^2 and report its maximum (the radius of the largest free disk centred in the
admissible range) and its location. Nothing here is a proof."""
import json, math, sys
V = 11689/2500

def load(path):
    d = json.load(open(path))
    sq = []
    if "A" in d:
        for k, v in d["A"].items():
            sq.append(("A"+k, float(eval(v[0])), float(eval(v[1])), float(eval(v[2]))))
    else:
        for k, v in d["cores"].items():
            sq.append(("A"+k, float(eval(v[0])), float(eval(v[1])), 0.0))
    for i in range(2):
        m = d["signs"][i]*float(eval(d["m"][i]))
        sq.append(("T%d" % i, float(eval(d["T"][i][0])), float(eval(d["T"][i][1])), m))
    return d, sq

def dist_sq(px, py, cx, cy, m):
    c = (1-m*m)/(1+m*m); s = 2*m/(1+m*m)
    dx, dy = px-cx, py-cy
    u = c*dx + s*dy; v = -s*dx + c*dy
    eu = max(abs(u)-0.5, 0); ev = max(abs(v)-0.5, 0)
    return math.hypot(eu, ev)

def main():
    N = int(sys.argv[1]); files = sys.argv[2:]
    for f in files:
        d, sq = load(f)
        best = (-1, None)
        for i in range(N+1):
            px = 0.5 + (V-1)*i/N
            for j in range(N+1):
                py = 0.5 + (V-1)*j/N
                c = min(dist_sq(px, py, *q[1:]) for q in sq)
                if c > best[0]:
                    best = (c, (px, py))
        c, (px, py) = best
        near = sorted((dist_sq(px, py, *q[1:]), q[0]) for q in sq)[:4]
        print(f.split('/')[-1], d["signs"], [round(float(eval(x)),4) for x in d["m"]],
              "maxclear %.4f at (%.3f,%.3f)" % (c, px, py), "nearest", [(n, round(v,4)) for v,n in near])

main()
