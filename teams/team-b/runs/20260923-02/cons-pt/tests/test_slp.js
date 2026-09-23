'use strict';
const C = require('../ptcore_v1.js'); const S = require('../slp_v1.js');
const fs = require('fs'), path = require('path'); const N = C.N;
const e1 = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'refs', 'E1_float.json'), 'utf8'));
const zE1 = new Float64Array(3 * N); e1.squares.forEach((s, i) => { zE1[3*i]=s.x; zE1[3*i+1]=s.y; zE1[3*i+2]=s.theta; });
// LP sanity: max x+y s.t. x+2y<=4, 3x+y<=6, 0<=x,y<=10 -> (1.6,1.2)
const lp = S.lpBounded([[1,2],[3,1]],[4,6],Float64Array.from([1,1]),Float64Array.from([10,10]),100);
console.log('LP test', Array.from(lp.x), lp.status);
const lp2 = S.lpBounded([[1,2],[3,1]],[4,6],Float64Array.from([1,1]),Float64Array.from([1,10]),100);
console.log('LP test2 (x<=1) -> x=1,y=1.5', Array.from(lp2.x), lp2.status);
const rng = new C.RNG(99); const out = [];
for (const [label, k, noise] of [['E1x1.002',1.002,0],['E1x1.01+noise0.02',1.01,0.02],['E1x1.005+noise0.05',1.005,0.05],['E1x1.02+noise0.1',1.02,0.1]]) {
  const z = Float64Array.from(zE1);
  for (let i=0;i<N;i++){ z[3*i]*=k; z[3*i+1]*=k; z[3*i]+=noise*rng.normal(); z[3*i+1]+=noise*rng.normal(); z[3*i+2]+=noise*rng.normal(); }
  let L = e1.L*k; C.quench(z, L, 3000, null);
  const t0 = Date.now(); const r = S.slp(z, L, {}); const t1 = Date.now();
  out.push({label, L: r.L, LminusU: r.L - C.U_FLOAT, iters: r.iters, accepted: r.accepted, lpFail: r.lpFail, pivots: r.pivots, ms: t1-t0, minW: r.res.minWall, minP: r.res.minPair,
    dE1: C.trimDist(C.normForm(r.z, r.L), C.normForm(zE1, e1.L), Infinity)});
}
console.log(JSON.stringify(out, null, 1));
