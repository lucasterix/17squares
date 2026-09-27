# Geometric explanation of the selected pair contradiction

This checks the already selected pair's closed residual product, without
assuming the validity of its partial single certificate on other angles.
Use the admitted SI4 pattern/type interface, L <= V = 11689/2500,
s = 3937/4000, d = V - 4s = 3693/5000 and gamma = V - 4 = 1689/2500.
Both squares have type (0,e11,1,e12) and negative signs. Their half-angle
parameters belong to J = [1162941/3200000,20711/50000].

Put w(m) = (1-m^2+2m)/(1+m^2) and f(w) = w-gamma(w^2-1).
The derivative of w is -2(m^2+2m-1)/(1+m^2)^2, so its minimum on J is at
an endpoint. Direct rational comparison gives w(m1) >= w(m0). Its maximum
is at most sqrt(2), strictly below 141421357/100000000. The derivative of
f is negative throughout this range. Exact rational evaluation therefore gives

    1477/2000 < f(w(m)) < 93/125.

The SI4 x-component ends at e = 172481/64000. The e11 label and containment
of the central section in that component give

    s + f/2 <= x <= e - f/2.

The e12 label in the y-component gives

    2s + d - f/2 <= y <= 2s + f/2.

Consequently both centres lie in the same rectangle with width less than
e-s-1477/2000 < 39/40 and height less than 93/125-d < 1/100. Their squared
distance is less than

    (39/40)^2 + (1/100)^2 = 38029/40000 < 1.

Each unit square contains the open disk of radius 1/2 about its centre.
Centres at distance less than one imply overlapping disk interiors, hence
overlapping square interiors, a contradiction. All endpoint contacts are
included because the displayed rational upper bounds remain strict on the
closed parameter interval.

The tiny checker verifies the rational comparisons, both exact kernel
centre enclosures, and all eight separating-axis leaves. This elementary
argument explains the certificate rather than inferring a theorem from a
floating margin. It does not prove the partial single exclusions outside J,
other signed residual domains, any complete SI4 exclusion, or optimality.
