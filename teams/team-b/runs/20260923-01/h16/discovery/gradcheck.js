// DISCOVERY tooling: finite-difference gradient check of h16search.energy
const h = require('./h16search.js');
for (const mode of ['disk', 'sq17']) {
  h.setMode(mode);
  let worst = 0, bad = 0, tot = 0;
  for (let trial = 0; trial < 20; trial++) {
    const nv = mode === 'disk' ? 50 : 51;
    const z = new Float64Array(nv);
    for (let k = 0; k < nv; k++) z[k] = (k % 3 === 2 && k < 48 + (mode==='sq17'?3:0)) ? (Math.random()*3-1.5) : 0.3 + Math.random() * 3.2;
    const L = 3.5;
    const g = new Float64Array(nv);
    const E = h.energy(z, L, g);
    for (let k = 0; k < nv; k++) {
      const e = 1e-7; const zp = Float64Array.from(z), zm = Float64Array.from(z);
      zp[k] += e; zm[k] -= e;
      const fd = (h.energy(zp, L) - h.energy(zm, L)) / (2 * e);
      const re = Math.abs(fd - g[k]) / (1e-6 + Math.abs(fd)); worst = Math.max(worst, re); if (re > 1e-5) bad++; tot++;
    }
  }
  console.log(mode, "worst rel grad error", worst.toExponential(3), "components >1e-5:", bad, "of", tot);
}
