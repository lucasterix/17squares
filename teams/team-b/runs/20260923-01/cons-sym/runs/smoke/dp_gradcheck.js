// finite-difference check of the deep-polish constraint gradients (dev check)
const C = require('../../src/symcore.js');
const DP = require('../../src/deep_polish.js');
const fs = require('fs');
const t = JSON.parse(fs.readFileSync(__dirname + '/mc/top.json', 'utf8')).mc;
const st = DP.loadCfg(t[0].config);
const N = 17;
// perturb and build structure
const R = C.rng(7);
for (let i = 0; i < N; i++) { st.X[i] += 0.01 * C.gauss(R); st.Y[i] += 0.01 * C.gauss(R); st.T[i] += 0.01 * C.gauss(R); }
const r = DP.deepPolish(st.X, st.Y, st.T, st.L, { outer: 40 });
console.log('in', t[0].Lf, 'out', r.L, 'polish', r.Lpolish, 'res', r.res, 'restr', r.restructures, 'nact', r.nactive);
console.log(r.hist.slice(-5));
