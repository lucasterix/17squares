"""HEURISTIC: locate a centre where a square of tilt 2atan(1/128) has corner-phase count 3 (s'=0.993). Not evidence."""
import math
V = 11689 / 2500; sp = 0.993; dp = V - 4 * sp
X = sorted([dp + k * sp for k in range(4)] + [sp + k * sp for k in range(4)])
pts = [(x, y) for x in X for y in X]
u = 1 / 128; c = (1 - u * u) / (1 + u * u); s = 2 * u / (1 + u * u)
def cnt(cx, cy):
    return sum(1 for (x, y) in pts if abs((x - cx) * c + (y - cy) * s) < 0.5 and abs(-(x - cx) * s + (y - cy) * c) < 0.5)
found = []
n = 1200
for i in range(n):
    cx = 2.15 + 0.1 * i / n
    for j in range(n // 4):
        cy = 2.17 + 0.03 * j / (n // 4)
        if cnt(cx, cy) == 3: found.append((cx, cy))
print(len(found), found[:3], found[len(found)//2] if found else None)
