"""DISCOVERY ONLY (floating point).  Closed-form corner excess for the
straddling square and the resulting frame-waste bound

  B(alpha, h) = 2hL - 2h^2 + 2h*D(alpha,h) - 4*gmax(alpha,h)

(see PROOF.md, Lemmas 3-6).  Grid search, not a certificate.
"""
import math

def Gs(u, th_, h, theta):
    s, c = math.sin(theta), math.cos(theta)
    t1 = (c - u) * s / c
    if t1 >= th_:
        return 0.0
    return ((u*u - h*u) / (2*s*c) + th_*th_ / (2*s*c)
            - (c/s) * (th_ - t1)**2 / 2 - (h/2) * (c - u + (s/c) * th_))

def gmax(alpha, h, n=60, m=90):
    best = 0.0
    for k in range(m + 1):
        theta = math.radians(alpha + (90 - 2*alpha) * k / m)
        for i in range(1, n + 1):
            u = h * i / n
            for j in range(1, n + 1):
                g = Gs(u, h * j / n, h, theta)
                if g > best:
                    best = g
    return best

def D(alpha, h, m=400):
    best = 1e9
    for k in range(m + 1):
        a = math.radians(alpha + (45 - alpha) * k / m)
        s, c = math.sin(a), math.cos(a)
        best = min(best, s * (1 - h / c), c * (1 - h / s))
    return max(0.0, best)

if __name__ == "__main__":
    L = 4.6756
    B0 = L * L - 17
    for alpha in (33, 34, 35, 36, 37, 38, 40):
        sa = math.sin(math.radians(alpha))
        row = []
        for f in (0.7, 0.8, 0.9, 0.95, 1.0):
            h = f * sa
            g = gmax(alpha, h, 30, 40)
            d = D(alpha, h)
            B = 2*h*L - 2*h*h + 2*h*d - 4*g
            row.append((f, round(g, 4), round(d, 4), round(B - B0, 4)))
        print(alpha, row, flush=True)
