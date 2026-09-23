'use strict';
// smoke test: SLP angle refinement from the E1V branch cell must converge to E1 (L -> U ~ 4.67553009360455)
const X = require('./lpx.js');
const fs = require('fs');
const cell = JSON.parse(fs.readFileSync('gate_a/e1v_cell.json', 'utf8'));
const keys = []; const cls = cell.cos.map((c, i) => { const k = c + '|' + cell.sin[i]; let q = keys.indexOf(k); if (q < 0) { keys.push(k); q = keys.length - 1; } return q; });
// make class 0 the narrow one
const c0 = cls[cell.cos.indexOf('1')];
const map = [c0, ...[0, 1, 2].filter(v => v !== c0)]; const cls2 = cls.map(v => map.indexOf(v));
const angs = [0, 0, 0];
for (let i = 0; i < 17; i++) angs[cls2[i]] = Math.atan2(X.ratToFloat(cell.sin[i]), X.ratToFloat(cell.cos[i]));
console.log('start angles deg', angs.map(a => a * 180 / Math.PI));
const g = X.geomFromClassAngles(cls2, angs);
const st = X.solveBeta(g, Int8Array.from(cell.beta), Int32Array.from(cell.basis));
console.log('L at E1V angles', st.L);
const pert = [0, angs[1] + 0.01, angs[2] - 0.015];
const g2 = X.geomFromClassAngles(cls2, pert);
let st2 = X.solveBeta(g2, Int8Array.from(cell.beta), null);
console.log('L at perturbed angles', st2 && st2.L);
const r = X.slpRefine(cls2, 3, pert, st2, {});
console.log('refined L', r.st.L, 'U', 4.67553009360455095, 'diff', r.st.L - 4.67553009360455095, 'iters', r.iters, 'angles deg', Array.from(r.angs).map(a => a * 180 / Math.PI));
console.log('grad at end', Array.from(X.envelopeGrad(r.g, Int32Array.from(cls2), 3, r.st)));
