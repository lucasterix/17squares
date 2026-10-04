# MECHANISM — interface stress certificate (ISC), B-20260924-011 stage 1

Worker `iface` (Team B, run 20260924-07). Written before any NOTCH or
centre-stars material was read. Status: author candidate, no audit yet.

**Proposed inequality (one paragraph).** Closed unit squares
S_i = c_i + R(theta_i)[-1/2,1/2]^2 lie in the closed container C=[0,L]^2;
boundary contact is allowed; only the listed pairs are assumed to have
disjoint interiors. An *interface stress certificate* at reference frames
u* = (u_i*) consists of a set E of pairs (i,j), for each a designated side
normal n_k = R(q_k pi/2) u_{o(k)} of one endpoint o(k) (oriented from S_i to
S_j), stresses lambda_k >= 0 and wall multipliers alpha_i, beta_i, gamma_i,
delta_i >= 0 (left/right/bottom/top) in exact force balance at u*: for every
square i, sum_{k=(.,i)} lambda_k n_k* - sum_{k=(i,.)} lambda_k n_k*
+ (alpha_i - beta_i, gamma_i - delta_i) = 0, normalised by
sum_i (beta_i + delta_i) = 1. With sigma_k = n_k.(c_j - c_i) - h_i(n_k) -
h_j(n_k) (h = half-support (|n.u|+|n.Ju|)/2) and wall slacks, **for all
centres and all L** the identity L - Phi(u*) = sum_k lambda_k sigma_k +
sum (wall multiplier)(wall slack) holds, where Phi(u*) = sum_k lambda_k
(1/2 + h_{other}(n_k)) + sum_i (alpha_i+beta_i+gamma_i+delta_i) h_i(e).
**Theorem A (fixed frames):** if the frames equal u*, the stressed pairs have
disjoint interiors, the wall-stressed squares lie in C, and the centres lie in
the open polyhedron D(u*) on which every non-designated side normal of every
stressed pair has strictly negative gap (branch forcing), then the
separating-axis theorem gives sigma_k >= 0 and hence **L >= Phi(u*)**.
**Theorem B (boxes):** if every frame is within angle eta of u* and every centre
within sup-distance rho of reference centres c^0, and uniform branch forcing
holds (verified by a rational bound), then **L >= Phi(u*) - Delta(eta,rho)** with an
explicit rational Delta (linear torque term, second-order Taylor terms,
rho*eta term, and a twin-normal term for same-frame pairs). **Instance
ISC-E1V-10:** at the common exact frames of E1V and the joint witness, ten
stressed pairs on ten squares {1,3,4,7,8,11,12,13,15,16} (four short-neighbour
components) with five **cross-component** stressed pairs (1,7),(7,15),(3,15),
(4,16),(12,13) and seven wall multipliers give Phi* ~= 4.6755300936047
(exact rational in CHECKS.json). The joint witness lies in D(u*) at
L = 2337/500 < Phi*, so it and every centre placement in D(u*) at these frames are
excluded; E1V lies in D(u*) with V >= Phi* (retained). With eta = 1/1000 and
rho = 1/200 around the witness centres, L >= 4.67456 > 2337/500. The other
seven squares are unrestricted. **Dependencies:** only the separating-axis
theorem for closed convex polygons (proved in INTERFACE.tex), elementary
Taylor bounds, exact rational arithmetic. No ATC, SHORT-NEIGHBOUR (used only
to name components in the control), NOTCH, RP3/RP4 or conjectural input.
**Domain limits:** local (E1/witness basin, explicit boxes); not available
from any accepted theorem in the k=7 class; not a global lower bound.
