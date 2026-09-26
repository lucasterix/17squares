import time, math
from pocket_bnb import *
th0 = 0.8760780538; phi0 = math.radians(36.62378638344658932); cx0 = 1.430456380947585; cy0 = 3.372493861493854
print("th0 rad", math.radians(50.195041020232204944), "phi0 rad", phi0)
# negative control: tiny boxes around z0 must NOT be certified
for eps in [1e-12, 1e-9, 1e-6]:
    th0r = math.radians(50.195041020232204944)
    box = ((th0r - eps, th0r + eps), (phi0 - eps, phi0 + eps), (cx0 - eps, cx0 + eps), (cy0 - eps, cy0 + eps))
    print("NC box around z0 eps", eps, "->", box_cert(box, None))
t = time.time()
n = 0
import random
random.seed(1)
for i in range(2000):
    th = random.uniform(0.56, 0.876); p = random.uniform(0, 1.57); x = random.uniform(0.5, 4.2); y = random.uniform(0.5, 4.2)
    w = 0.01
    box_cert(((th, th + w), (p, p + w), (x, x + w), (y, y + w)), None); n += 1
print("per box ms", (time.time() - t)/n*1000)
