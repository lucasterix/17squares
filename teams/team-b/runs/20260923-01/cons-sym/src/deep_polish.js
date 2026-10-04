'use strict';
// cons-sym deep polish (post-processing). FLOAT DISCOVERY ONLY; nothing here is a
// certificate. Purpose: settle a near-optimal ACTUAL configuration at its local
// optimum more accurately than the nonsmooth penalty polish of symcore.js.
// Formulation (smooth, fixed structure, re-selected between outer iterations):
//   minimise L over z = (X[17], Y[17], T[17], L), centred container [-L/2, L/2]^2,
//   s.t. every vertex of every square is inside the container (16 smooth
//   constraints per square: +-vx <= L/2, +-vy <= L/2), and for every pair with
//   centre distance < 2.2 one chosen separating edge line e of square k in {i,j}
//   keeps all 4 vertices of the other square o on its outer side:
//   n_e(theta_k) . (V_o,v - C_k) - 1/2 >= 0  (v = 1..4).
//   For a fixed edge choice the pair constraint is EXACTLY "edge line of k
//   separates the two closed squares" (sufficient for disjoint interiors); the
//   choice (the edge with the largest current gap) is re-made between outer
//   iterations. Solved by an augmented Lagrangian (C^1 inner objective) with
//   L-BFGS. The result is re-validated with the independent SAT residuals of
//   symcore.js and repaired by centre scaling before any L is reported.
// CLI: node deep_polish.js --in FILE.json [--list mc] [--k 0,1,2] --out OUT.json [--outer 60]
//   FILE.json is a top.json of any cons-sym runner or a pool file ({entries:[{id,config}]}).
const fs = require('fs');
const C = require('./symcore.js');
const N = C.N;
const SIGNS = [[-1, -1], [1, -1], [1, 1], [-1, 1]];

function vertsOf(X, Y, T) {
  const V = [];
  for (let i = 0; i < N; i++) {
    const c = Math.cos(T[i]), s = Math.sin(T[i]);
    V.push(SIGNS.map(([a, b]) => [X[i] + (a * c - b * s) / 2, Y[i] + (a * s + b * c) / 2]));
  }
  return V;
}
// choose, for every close pair, the separating edge (k, axis a, side sg) of maximal gap
function chooseStructure(X, Y, T, rad) {
  const V = vertsOf(X, Y, T);
  const pairs = [];
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const dx = X[j] - X[i], dy = Y[j] - Y[i];
    if (dx * dx + dy * dy > rad * rad) continue;
    let best = -Infinity, choice = null;
    for (const [k, o] of [[i, j], [j, i]]) {
      const c = Math.cos(T[k]), s = Math.sin(T[k]);
      for (let a = 0; a < 2; a++) {
        const nx0 = a === 0 ? c : -s, ny0 = a === 0 ? s : c;
        for (const sg of [1, -1]) {
          const nx = sg * nx0, ny = sg * ny0;
          let m = Infinity;
          for (const [vx, vy] of V[o]) m = Math.min(m, nx * (vx - X[k]) + ny * (vy - Y[k]) - 0.5);
          if (m > best) { best = m; choice = { k, o, a, sg }; }
        }
      }
    }
    pairs.push(choice);
  }
  return pairs;
}
// constraint list: {type:'wall', i, v, coord(0/1), side(+1/-1)} or {type:'sep', k, o, a, sg, v}
function buildConstraints(pairs) {
  const cons = [];
  for (let i = 0; i < N; i++) for (let v = 0; v < 4; v++) for (const coord of [0, 1]) for (const side of [1, -1]) cons.push({ type: 'wall', i, v, coord, side });
  for (const p of pairs) for (let v = 0; v < 4; v++) cons.push({ type: 'sep', k: p.k, o: p.o, a: p.a, sg: p.sg, v });
  return cons;
}
// evaluate all constraints g (>= 0 feasible) and, if G given, accumulate sum w_c * grad g_c into G
function evalCons(z, cons, gOut, W, G) {
  const L = z[3 * N];
  const cs = new Float64Array(N), sn = new Float64Array(N);
  for (let i = 0; i < N; i++) { cs[i] = Math.cos(z[2 * N + i]); sn[i] = Math.sin(z[2 * N + i]); }
  for (let q = 0; q < cons.length; q++) {
    const K = cons[q];
    let g;
    if (K.type === 'wall') {
      const i = K.i, [a, b] = SIGNS[K.v], c = cs[i], s = sn[i];
      const vx = z[i] + (a * c - b * s) / 2, vy = z[N + i] + (a * s + b * c) / 2;
      const coordv = K.coord === 0 ? vx : vy;
      g = L / 2 - K.side * coordv;
      if (G && W[q] !== 0) {
        const w = W[q];
        // d coordv / d theta
        const dth = K.coord === 0 ? (-a * s - b * c) / 2 : (a * c - b * s) / 2;
        if (K.coord === 0) G[i] += w * (-K.side); else G[N + i] += w * (-K.side);
        G[2 * N + i] += w * (-K.side * dth);
        G[3 * N] += w * 0.5;
      }
    } else {
      const k = K.k, o = K.o, [a, b] = SIGNS[K.v];
      const ck = cs[k], sk = sn[k], co = cs[o], so = sn[o];
      const nx = K.sg * (K.a === 0 ? ck : -sk), ny = K.sg * (K.a === 0 ? sk : ck);
      const dnx = K.sg * (K.a === 0 ? -sk : -ck), dny = K.sg * (K.a === 0 ? ck : -sk); // d n / d theta_k
      const vx = z[o] + (a * co - b * so) / 2, vy = z[N + o] + (a * so + b * co) / 2;
      const dx = vx - z[k], dy = vy - z[N + k];
      g = nx * dx + ny * dy - 0.5;
      if (G && W[q] !== 0) {
        const w = W[q];
        G[o] += w * nx; G[N + o] += w * ny;
        G[2 * N + o] += w * (nx * (-a * so - b * co) / 2 + ny * (a * co - b * so) / 2);
        G[k] -= w * nx; G[N + k] -= w * ny;
        G[2 * N + k] += w * (dnx * dx + dny * dy);
      }
    }
    gOut[q] = g;
  }
}

function deepPolish(X0, Y0, T0, L0, opts) {
  opts = opts || {};
  const outerMax = opts.outer || 60;
  const z = new Float64Array(3 * N + 1);
  z.set(X0, 0); z.set(Y0, N); z.set(T0, 2 * N); z[3 * N] = L0;
  let mu = opts.mu0 || 1e3;
  let pairs = chooseStructure(z.subarray(0, N), z.subarray(N, 2 * N), z.subarray(2 * N, 3 * N), 2.2);
  let cons = buildConstraints(pairs);
  let lam = new Float64Array(cons.length);
  let key = (K) => (K.type === 'wall' ? `w${K.i}.${K.v}.${K.coord}.${K.side}` : `s${K.k}.${K.o}.${K.a}.${K.sg}.${K.v}`);
  const hist = [];
  let prevViol = Infinity, evals = 0, restructures = 0;
  for (let outer = 0; outer < outerMax; outer++) {
    const nc = cons.length, gv = new Float64Array(nc), W = new Float64Array(nc);
    const f = (zz, grad) => {
      // pass 1: values
      evalCons(zz, cons, gv, W, null);
      let val = zz[3 * N];
      for (let q = 0; q < nc; q++) {
        const t = lam[q] - mu * gv[q];
        if (t > 0) { val += (t * t - lam[q] * lam[q]) / (2 * mu); W[q] = -t; } else { val -= lam[q] * lam[q] / (2 * mu); W[q] = 0; }
      }
      grad.fill(0); grad[3 * N] = 1;
      evalCons(zz, cons, gv, W, grad);
      return val;
    };
    const r = C.lbfgs(f, z, { maxIter: opts.inner || 3000, m: 20, gtol: 1e-15, ftolRel: 1e-17 });
    evals += r.evals;
    evalCons(z, cons, gv, W, null);
    let viol = 0, nact = 0;
    for (let q = 0; q < nc; q++) { viol = Math.max(viol, -gv[q]); lam[q] = Math.max(0, lam[q] - mu * gv[q]); if (lam[q] > 0) nact++; }
    hist.push({ outer, L: z[3 * N], viol, mu, nact, inner_it: r.it });
    if (viol > 0.25 * prevViol) mu = Math.min(mu * 10, 1e12);
    prevViol = viol;
    // re-select separating edges; keep multipliers of unchanged constraints
    const npairs = chooseStructure(z.subarray(0, N), z.subarray(N, 2 * N), z.subarray(2 * N, 3 * N), 2.2);
    const ncons = buildConstraints(npairs);
    const old = new Map(cons.map((K, q) => [key(K), lam[q]]));
    const nl = new Float64Array(ncons.length);
    let changed = ncons.length !== cons.length;
    ncons.forEach((K, q) => { const v = old.get(key(K)); if (v === undefined) changed = true; nl[q] = v === undefined ? 0 : v; });
    if (changed) restructures++;
    cons = ncons; lam = nl;
    if (!changed && viol < 1e-14 && outer > 3 && Math.abs(hist[hist.length - 2].L - z[3 * N]) < 1e-15) break;
  }
  const X = z.slice(0, N), Y = z.slice(N, 2 * N), T = z.slice(2 * N, 3 * N);
  const rep = C.repair(X, Y, T, z[3 * N]);
  return { X: rep.X, Y: rep.Y, T: rep.T, L: rep.L, Lpolish: z[3 * N], res: rep.res, scale: rep.scale, evals, restructures, hist, nactive: hist.length ? hist[hist.length - 1].nact : null };
}

function loadCfg(cfg) {
  const L = parseFloat(cfg.L);
  const X = new Float64Array(N), Y = new Float64Array(N), T = new Float64Array(N);
  cfg.squares.forEach((q, i) => { X[i] = parseFloat(q.x) - L / 2; Y[i] = parseFloat(q.y) - L / 2; T[i] = parseFloat(q.theta); });
  return { X, Y, T, L };
}

module.exports = { deepPolish, loadCfg, chooseStructure, buildConstraints, evalCons };

if (require.main === module) {
  const args = {};
  for (let i = 2; i < process.argv.length; i += 2) args[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
  const d = JSON.parse(fs.readFileSync(args.in, 'utf8'));
  let items;
  if (d.entries) items = d.entries.map((e) => ({ tag: e.id, Lf: parseFloat(e.L), config: e.config }));
  else { const lst = d[args.list || Object.keys(d)[0]]; items = lst.map((r, k) => ({ tag: `${args.list || Object.keys(d)[0]}#${k}`, Lf: r.Lf, config: r.config })); }
  const ks = args.k ? args.k.split(',').map((x) => (isNaN(+x) ? items.findIndex((it) => it.tag === x) : +x)) : items.map((_, k) => k);
  const out = [];
  for (const k of ks) {
    const it = items[k]; const st = loadCfg(it.config);
    const t0 = Date.now();
    const r = deepPolish(st.X, st.Y, st.T, st.L, { outer: parseInt(args.outer || '60', 10) });
    const rec = { tag: it.tag, L_in: it.Lf, L_out: r.L, L_polish: r.Lpolish, drop: it.Lf - r.L, wall: r.res.wall, pair: r.res.pair, scale_minus_1: r.scale - 1, restructures: r.restructures,
      nactive: r.nactive, evals: r.evals, ms: Date.now() - t0, last: r.hist.slice(-3), config: C.exportConfig(r.X, r.Y, r.T, r.L) };
    out.push(rec);
    console.log(JSON.stringify({ tag: rec.tag, L_in: rec.L_in, L_out: rec.L_out, drop: rec.drop, pair: rec.pair, wall: rec.wall, nactive: rec.nactive, restructures: rec.restructures, ms: rec.ms }));
  }
  if (args.out) fs.writeFileSync(args.out, JSON.stringify({ tool: 'src/deep_polish.js', input: args.in, results: out }, null, 1));
}
