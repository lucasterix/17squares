// DISCOVERY tooling: finite-difference gradient check of box mode
const h = require('./h16search.js');
h.setMode('box');
let worst = 0, bad = 0, tot = 0;
for (let trial = 0; trial < 30; trial++) {
  const z = new Float64Array(50);
  for (let k = 0; k < 50; k++) z[k] = (k % 3 === 2 && k < 48) ? (Math.random()*3-1.5) : 0.3 + Math.random() * 3.2;
  const g = new Float64Array(50); h.energy(z, 3.5, g);
  for (let k = 0; k < 50; k++) {
    const e = 1e-7, zp = Float64Array.from(z), zm = Float64Array.from(z); zp[k] += e; zm[k] -= e;
    const fd = (h.energy(zp, 3.5) - h.energy(zm, 3.5)) / (2 * e);
    const re = Math.abs(fd - g[k]) / (1e-6 + Math.abs(fd)); worst = Math.max(worst, re); if (re > 1e-5) bad++; tot++;
  }
}
console.log('box worst rel grad error', worst.toExponential(3), 'components >1e-5:', bad, 'of', tot);
