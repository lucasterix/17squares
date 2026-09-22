// bnb.rs -- sound interval branch-and-bound for "no packing of n unit squares in [0,L]^2".
//
// Variables per square i: centre (x_i, y_i) and t_i = tan(theta_i/2), t_i in [0,1]
// (theta_i in [0, pi/2], legitimate by Lemma R3: theta mod pi/2).
//
// Exact algebraic form of the separation criterion (Lemma SEP, see REPORT.md):
//   squares o,j (unit, angles theta_o, theta_j, centres a_o, a_j) have disjoint
//   interiors  iff  one of the 8 inequalities holds:
//     eps * ( C_o*dx + S_o*dy ) * D_j >= (1+t_o t_j) * (1+t_o t_j + |t_j - t_o|)      (owner o, axis u)
//     eps * (-S_o*dx + C_o*dy ) * D_j >= same rhs                                     (owner o, axis v)
//   and the two with o,j swapped (dx,dy negated, D_j replaced by D_o),
//   where C_k = 1-t_k^2, S_k = 2 t_k, D_k = 1+t_k^2, (dx,dy) = a_j - a_o, eps = +-1.
//   Everything is a POLYNOMIAL with integer coefficients in (dx,dy,t_o,t_j)
//   (apart from one absolute value, whose interval extension is exact).
//
// Soundness: every interval operation rounds outward by one ulp on each side;
// a box is declared infeasible only when a rigorous UPPER bound of every one of
// the 8 separation slacks is < 0 (strictly), so weak/touching contacts (slack = 0)
// are never pruned.
//
// Build: rustc -O -o bnb bnb.rs

use std::env;
use std::time::Instant;

// ---------------------------------------------------------------- intervals

#[inline(always)]
fn nx_dn(x: f64) -> f64 {
    if x.is_nan() { return x; }
    if x == f64::NEG_INFINITY { return x; }
    if x == 0.0 { return -f64::from_bits(1); }
    let b = x.to_bits();
    if x > 0.0 { f64::from_bits(b - 1) } else { f64::from_bits(b + 1) }
}
#[inline(always)]
fn nx_up(x: f64) -> f64 {
    if x.is_nan() { return x; }
    if x == f64::INFINITY { return x; }
    if x == 0.0 { return f64::from_bits(1); }
    let b = x.to_bits();
    if x > 0.0 { f64::from_bits(b + 1) } else { f64::from_bits(b - 1) }
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Iv { pub lo: f64, pub hi: f64 }

impl Iv {
    #[inline(always)] pub fn new(lo: f64, hi: f64) -> Iv { Iv { lo, hi } }
    #[inline(always)] pub fn pt(v: f64) -> Iv { Iv { lo: v, hi: v } }
    #[inline(always)] pub fn is_empty(&self) -> bool { !(self.lo <= self.hi) }
    #[inline(always)] pub fn wid(&self) -> f64 { self.hi - self.lo }
    #[inline(always)]
    pub fn add(self, o: Iv) -> Iv { Iv { lo: nx_dn(self.lo + o.lo), hi: nx_up(self.hi + o.hi) } }
    #[inline(always)]
    pub fn sub(self, o: Iv) -> Iv { Iv { lo: nx_dn(self.lo - o.hi), hi: nx_up(self.hi - o.lo) } }
    #[inline(always)]
    pub fn mul(self, o: Iv) -> Iv {
        let a = self.lo * o.lo; let b = self.lo * o.hi;
        let c = self.hi * o.lo; let d = self.hi * o.hi;
        let lo = a.min(b).min(c).min(d);
        let hi = a.max(b).max(c).max(d);
        Iv { lo: nx_dn(lo), hi: nx_up(hi) }
    }
    #[inline(always)]
    pub fn addc(self, c: f64) -> Iv { Iv { lo: nx_dn(self.lo + c), hi: nx_up(self.hi + c) } }
    #[inline(always)]
    pub fn mulc(self, c: f64) -> Iv {
        let a = self.lo * c; let b = self.hi * c;
        Iv { lo: nx_dn(a.min(b)), hi: nx_up(a.max(b)) }
    }
    #[inline(always)]
    pub fn neg(self) -> Iv { Iv { lo: -self.hi, hi: -self.lo } }
    #[inline(always)]
    pub fn sqr(self) -> Iv {
        let (a, b) = (self.lo, self.hi);
        if a >= 0.0 { Iv { lo: nx_dn(a * a), hi: nx_up(b * b) } }
        else if b <= 0.0 { Iv { lo: nx_dn(b * b), hi: nx_up(a * a) } }
        else { Iv { lo: 0.0, hi: nx_up((a * a).max(b * b)) } }
    }
    #[inline(always)]
    pub fn abs(self) -> Iv {
        if self.lo >= 0.0 { self }
        else if self.hi <= 0.0 { self.neg() }
        else { Iv { lo: 0.0, hi: (-self.lo).max(self.hi) } }
    }
}

// ---------------------------------------------------------------- geometry

// w(t) = (1 + 2t - t^2)/(1 + t^2)  = |cos theta| + |sin theta| for t = tan(theta/2), theta in [0,pi/2]
// w is unimodal on [0,1]: increasing on [0, sqrt2-1], decreasing after. w(0)=w(1)=1, max = sqrt(2).
const TSTAR: f64 = 0.41421356237309515; // slightly BELOW sqrt(2)-1 = 0.414213562373095145..
const TSTAR_HI: f64 = 0.4142135623730951;

#[inline]
fn w_at(t: f64) -> Iv {
    // rigorous enclosure of w(t) for a point t
    let ti = Iv::pt(t);
    let num = ti.mulc(2.0).addc(1.0).sub(ti.sqr());
    let den = ti.sqr().addc(1.0);
    // num/den with outward rounding
    let lo = nx_dn(num.lo / den.hi);
    let hi = nx_up(num.hi / den.lo);
    Iv { lo, hi }
}

// lower bound for min_{t in T} w(t)
#[inline]
fn w_min(t: Iv) -> f64 {
    let a = w_at(t.lo); let b = w_at(t.hi);
    a.lo.min(b.lo)
}
// upper bound for max_{t in T} w(t)
#[inline]
fn w_max(t: Iv) -> f64 {
    if t.lo <= TSTAR_HI && t.hi >= TSTAR {
        return 1.4142135623730951 + 1e-15; // > sqrt(2)
    }
    let a = w_at(t.lo); let b = w_at(t.hi);
    a.hi.max(b.hi)
}

// interval quotient num/den, None if den contains 0 (outward rounded)
#[inline]
fn idiv(num: Iv, den: Iv) -> Option<Iv> {
    if den.lo <= 0.0 && den.hi >= 0.0 { return None; }
    let a = num.lo / den.lo; let b = num.lo / den.hi;
    let c = num.hi / den.lo; let d = num.hi / den.hi;
    Some(Iv { lo: nx_dn(a.min(b).min(c).min(d)), hi: nx_up(a.max(b).max(c).max(d)) })
}

// ---------------------------------------------------------------- problem

pub struct Prob {
    pub n: usize,
    pub l: f64,        // container side, used as an UPPER bound of the true L (sound for infeasibility)
    pub sym_relabel: bool,
    pub sym_dihedral: bool,
}

#[derive(Clone)]
pub struct Node {
    pub v: Vec<Iv>,   // 3n intervals: x_0..x_{n-1}, y_0..y_{n-1}, t_0..t_{n-1}
    pub depth: u32,
    pub logvol: f64,  // log2 of relative volume (= -depth for pure bisection, but kept explicit)
}

impl Prob {
    #[inline(always)] fn xi(&self, i: usize) -> usize { i }
    #[inline(always)] fn yi(&self, i: usize) -> usize { self.n + i }
    #[inline(always)] fn ti(&self, i: usize) -> usize { 2 * self.n + i }

    pub fn root(&self) -> Node {
        let n = self.n;
        let mut v = Vec::with_capacity(3 * n);
        for _ in 0..n { v.push(Iv::new(0.0, self.l)); }
        for _ in 0..n { v.push(Iv::new(0.0, self.l)); }
        for _ in 0..n { v.push(Iv::new(0.0, 1.0)); }
        Node { v, depth: 0, logvol: 0.0 }
    }

    // The 8 separation slacks for the pair (i,j).  Returns max over the 8 of a
    // rigorous UPPER bound.  If that maximum is < 0 the pair MUST overlap
    // everywhere on the box.
    #[inline]
    fn pair_slack_max(&self, v: &[Iv], i: usize, j: usize) -> f64 {
        let xi = v[self.xi(i)]; let yi = v[self.yi(i)]; let ti = v[self.ti(i)];
        let xj = v[self.xi(j)]; let yj = v[self.yi(j)]; let tj = v[self.ti(j)];
        let dx = xj.sub(xi); let dy = yj.sub(yi);
        let p = ti.mul(tj).addc(1.0);                 // 1 + t_i t_j  (>0)
        let q = tj.sub(ti).abs();                     // |t_j - t_i|
        let rhs = p.mul(p.add(q));                    // (1+titj)(1+titj+|tj-ti|)
        let ci = Iv::pt(1.0).sub(ti.sqr()); let si = ti.mulc(2.0);
        let cj = Iv::pt(1.0).sub(tj.sqr()); let sj = tj.mulc(2.0);
        let di = ti.sqr().addc(1.0); let dj = tj.sqr().addc(1.0);
        let mut best = f64::NEG_INFINITY;
        // owner i, normals +-u_i, +-v_i ; "other" = j ; displacement dx,dy
        let a = ci.mul(dx).add(si.mul(dy)).mul(dj);
        let b = si.mul(dx).neg().add(ci.mul(dy)).mul(dj);
        // owner j, normals +-u_j, +-v_j ; "other" = i ; displacement -dx,-dy
        let c = cj.mul(dx).add(sj.mul(dy)).mul(di).neg();
        let d = sj.mul(dx).neg().add(cj.mul(dy)).mul(di).neg();
        for e in [a, b, c, d] {
            let s1 = e.sub(rhs).hi;         // eps = +1
            let s2 = e.neg().sub(rhs).hi;   // eps = -1
            if s1 > best { best = s1; }
            if s2 > best { best = s2; }
        }
        best
    }

    // Pairwise separation with propagation.  Returns true iff the pair is proved
    // to overlap everywhere on the box.  When exactly one of the 8 separating
    // half-plane conditions can hold anywhere on the box, that condition must hold
    // for every admissible configuration in the box, and is propagated to the
    // centre intervals (sound: it only removes configurations that violate it).
    fn pair_prop(&self, v: &mut Vec<Iv>, i: usize, j: usize, prop: bool) -> bool {
        let (ixi, iyi, iti) = (self.xi(i), self.yi(i), self.ti(i));
        let (ixj, iyj, itj) = (self.xi(j), self.yi(j), self.ti(j));
        let (xi, yi, ti) = (v[ixi], v[iyi], v[iti]);
        let (xj, yj, tj) = (v[ixj], v[iyj], v[itj]);
        let dx = xj.sub(xi); let dy = yj.sub(yi);
        let p = ti.mul(tj).addc(1.0);
        let q = tj.sub(ti).abs();
        let rhs = p.mul(p.add(q));
        let ci = Iv::pt(1.0).sub(ti.sqr()); let si = ti.mulc(2.0);
        let cj = Iv::pt(1.0).sub(tj.sqr()); let sj = tj.mulc(2.0);
        let di = ti.sqr().addc(1.0); let dj = tj.sqr().addc(1.0);
        // form k: eps*(A dx + B dy)*D >= rhs
        let forms = [(ci, si, dj), (si.neg(), ci, dj),
                     (cj.neg(), sj.neg(), di), (sj, cj.neg(), di)];
        let mut nalive = 0usize; let mut which = 0usize;
        for k in 0..4 {
            let (a, b, d) = forms[k];
            let lhs = a.mul(dx).add(b.mul(dy)).mul(d);
            for e in 0..2 {
                let s = if e == 0 { lhs.sub(rhs).hi } else { lhs.neg().sub(rhs).hi };
                if s >= 0.0 { nalive += 1; which = 2 * k + e; }
            }
        }
        if nalive == 0 { return true; }
        if !prop || nalive != 1 { return false; }
        // exactly one surviving disjunct: propagate it
        let k = which / 2; let eps = if which % 2 == 0 { 1.0 } else { -1.0 };
        let (a0, b0, d) = forms[k];
        let alpha = a0.mulc(eps); let beta = b0.mulc(eps);
        // r = rhs / D  (D >= 1 > 0)
        let r = Iv { lo: nx_dn(rhs.lo / d.hi), hi: nx_up(rhs.hi / d.lo) };
        // alpha*dx >= r - beta*dy
        let numx = r.sub(beta.mul(dy));
        if let Some(qq) = idiv(numx, alpha) {
            if alpha.lo > 0.0 {
                let lb = qq.lo;
                let nlo = nx_dn(xi.lo + lb); if v[ixj].lo < nlo { v[ixj].lo = nlo; }
                let nhi = nx_up(xj.hi - lb); if v[ixi].hi > nhi { v[ixi].hi = nhi; }
            } else if alpha.hi < 0.0 {
                let ub = qq.hi;
                let nhi = nx_up(xi.hi + ub); if v[ixj].hi > nhi { v[ixj].hi = nhi; }
                let nlo = nx_dn(xj.lo - ub); if v[ixi].lo < nlo { v[ixi].lo = nlo; }
            }
            if v[ixi].is_empty() || v[ixj].is_empty() { return true; }
        }
        let numy = r.sub(alpha.mul(dx));
        if let Some(qq) = idiv(numy, beta) {
            if beta.lo > 0.0 {
                let lb = qq.lo;
                let nlo = nx_dn(yi.lo + lb); if v[iyj].lo < nlo { v[iyj].lo = nlo; }
                let nhi = nx_up(yj.hi - lb); if v[iyi].hi > nhi { v[iyi].hi = nhi; }
            } else if beta.hi < 0.0 {
                let ub = qq.hi;
                let nhi = nx_up(yi.hi + ub); if v[iyj].hi > nhi { v[iyj].hi = nhi; }
                let nlo = nx_dn(yj.lo - ub); if v[iyi].lo < nlo { v[iyi].lo = nlo; }
            }
            if v[iyi].is_empty() || v[iyj].is_empty() { return true; }
        }
        false
    }

    // Constraint propagation + infeasibility test.
    // Returns true if the box is PROVED to contain no admissible configuration
    // (in `prove` mode: no admissible configuration in normalized form).
    pub fn propagate(&self, v: &mut Vec<Iv>) -> bool {
        let n = self.n;
        for _round in 0..2 {
            // (1) containment of square i in [0,L]^2 (narrowing; the part cut away
            //     violates containment, so it is a genuine geometric exclusion)
            for i in 0..n {
                let t = v[self.ti(i)];
                let wl = w_min(t);
                let half = wl * 0.5;
                let lo = nx_dn(half);
                let hi = nx_up(self.l - half);
                let xi = self.xi(i); let yi = self.yi(i);
                if v[xi].lo < lo { v[xi].lo = lo; }
                if v[xi].hi > hi { v[xi].hi = hi; }
                if v[yi].lo < lo { v[yi].lo = lo; }
                if v[yi].hi > hi { v[yi].hi = hi; }
                if v[xi].is_empty() || v[yi].is_empty() { return true; }
                // cut on t: need w(t) <= 2*min(x, L-x, y, L-y) somewhere in the box
                let cap = 2.0 * nx_up(v[xi].hi.min(self.l - v[xi].lo).min(v[yi].hi).min(self.l - v[yi].lo));
                if w_min(t) > cap { return true; }
            }
            // (2) relabelling normalization x_0 <= x_1 <= ... (prove mode only)
            if self.sym_relabel {
                for i in 1..n {
                    let a = v[self.xi(i - 1)].lo;
                    if v[self.xi(i)].lo < a { v[self.xi(i)].lo = a; }
                }
                for i in (0..n - 1).rev() {
                    let b = v[self.xi(i + 1)].hi;
                    if v[self.xi(i)].hi > b { v[self.xi(i)].hi = b; }
                }
                for i in 0..n { if v[self.xi(i)].is_empty() { return true; } }
            }
            // (3) dihedral normalization: sum y <= sum x <= n L / 2
            if self.sym_dihedral {
                let mut sxlo = 0.0f64; let mut sxhi = 0.0f64; let mut sylo = 0.0f64;
                for i in 0..n {
                    sxlo = nx_dn(sxlo + v[self.xi(i)].lo);
                    sxhi = nx_up(sxhi + v[self.xi(i)].hi);
                    sylo = nx_dn(sylo + v[self.yi(i)].lo);
                }
                if sxlo > nx_up(self.l * 0.5 * (n as f64)) { return true; }
                if sylo > sxhi { return true; }
            }
            // (4) pairwise separation, with half-plane propagation
            for i in 0..n {
                for j in (i + 1)..n {
                    if self.pair_prop(v, i, j, true) { return true; }
                }
            }
        }
        false
    }

    // Branch variable selection: pair with the smallest (most nearly infeasible)
    // slack maximum; then the widest of its six variables (x,y scaled by L).
    fn choose_var(&self, v: &[Iv]) -> usize {
        let n = self.n;
        if n < 2 { return self.choose_var_widest(v); }
        let mut bi = 0usize; let mut bj = 1usize; let mut bs = f64::INFINITY;
        for i in 0..n {
            for j in (i + 1)..n {
                let s = self.pair_slack_max(v, i, j);
                if s < bs { bs = s; bi = i; bj = j; }
            }
        }
        let cands = [self.xi(bi), self.yi(bi), self.ti(bi), self.xi(bj), self.yi(bj), self.ti(bj)];
        let mut best = cands[0]; let mut bw = -1.0;
        for (k, &c) in cands.iter().enumerate() {
            let scale = if k == 2 || k == 5 { 1.0 } else { 1.0 / self.l };
            let wdt = v[c].wid() * scale;
            if wdt > bw { bw = wdt; best = c; }
        }
        // Anti-livelock: if the critical pair's variables are already much finer
        // than the widest variable of the box, that pair will never be resolved by
        // splitting it further (it is a near-contact with small positive slack).
        // Fall back to the globally widest variable, which guarantees that every
        // variable is eventually refined.
        let gw = self.choose_var_widest(v);
        let gscale = if gw >= 2 * self.n { 1.0 } else { 1.0 / self.l };
        if v[gw].wid() * gscale > 4.0 * bw { return gw; }
        best
    }

    fn choose_var_widest(&self, v: &[Iv]) -> usize {
        let n = self.n;
        let mut best = 0usize; let mut bw = -1.0;
        for k in 0..3 * n {
            let scale = if k >= 2 * n { 1.0 } else { 1.0 / self.l };
            let wdt = v[k].wid() * scale;
            if wdt > bw { bw = wdt; best = k; }
        }
        best
    }
}

// ---------------------------------------------------------------- witness

// A witness is an explicit configuration; in witness mode the engine aborts if
// any box it declares infeasible contains the witness.
fn witness_in(v: &[Iv], wt: &[f64]) -> bool {
    for k in 0..v.len() {
        if wt[k] < v[k].lo || wt[k] > v[k].hi { return false; }
    }
    true
}

// ---------------------------------------------------------------- B&B

pub static mut TRUEVOL: f64 = 0.0;

pub struct Stats {
    pub nodes: u64,
    pub pruned: u64,
    pub killed: f64,      // measure (fraction of root box) proved to contain no admissible config
    pub open: f64,        // measure left unresolved
    pub complete: bool,   // whole root box resolved
    pub secs: f64,
    pub maxdepth: u32,
}

fn bnb(p: &Prob, budget: u64, maxdepth: u32, timelimit: f64, widest: bool,
       witness: Option<&Vec<f64>>, track: bool) -> Stats {
    let t0 = Instant::now();
    // optional dump of pruned boxes for independent exact verification:
    //   BNB_DUMP=<file>,<count>,<stride>
    let mut dumpf: Option<std::fs::File> = None;
    let mut dump_left: u64 = 0; let mut dump_stride: u64 = 1; let mut dump_ctr: u64 = 0;
    if let Ok(spec) = env::var("BNB_DUMP") {
        let parts: Vec<&str> = spec.split(',').collect();
        dumpf = Some(std::fs::File::create(parts[0]).unwrap());
        dump_left = parts[1].parse().unwrap();
        dump_stride = if parts.len() > 2 { parts[2].parse().unwrap() } else { 1 };
    }
    let mut stack: Vec<Node> = Vec::new();
    let mut root = p.root();
    let mut killed = 0.0f64;
    let mut open = 0.0f64;
    let mut nodes = 0u64; let mut pruned = 0u64; let mut maxd = 0u32;
    // root propagation
    let rv = root.v.clone();
    if p.propagate(&mut root.v) {
        if let Some(w) = witness { if witness_in(&rv, w) {
            eprintln!("SOUNDNESS FAILURE: root pruned but contains witness"); std::process::exit(2); } }
        return Stats { nodes: 1, pruned: 1, killed: 1.0, open: 0.0, complete: true,
                       secs: t0.elapsed().as_secs_f64(), maxdepth: 0 };
    }
    stack.push(root);
    while let Some(nd) = stack.pop() {
        nodes += 1;
        if nd.depth > maxd { maxd = nd.depth; }
        if nodes % 4096 == 0 && t0.elapsed().as_secs_f64() > timelimit {
            open += 2f64.powf(nd.logvol);
            for m in &stack { open += 2f64.powf(m.logvol); }
            return Stats { nodes, pruned, killed, open, complete: false,
                           secs: t0.elapsed().as_secs_f64(), maxdepth: maxd };
        }
        if nodes > budget {
            open += 2f64.powf(nd.logvol);
            for m in &stack { open += 2f64.powf(m.logvol); }
            return Stats { nodes, pruned, killed, open, complete: false,
                           secs: t0.elapsed().as_secs_f64(), maxdepth: maxd };
        }
        if nd.depth >= maxdepth { open += 2f64.powf(nd.logvol); continue; }
        let k = if widest { p.choose_var_widest(&nd.v) } else { p.choose_var(&nd.v) };
        let mid = 0.5 * (nd.v[k].lo + nd.v[k].hi);
        if !(mid > nd.v[k].lo && mid < nd.v[k].hi) {
            // interval at f64 resolution: cannot split further
            open += 2f64.powf(nd.logvol); continue;
        }
        for half in 0..2 {
            let mut child = nd.clone();
            child.depth = nd.depth + 1;
            if half == 0 { child.v[k].hi = mid; } else { child.v[k].lo = mid; }
            // witness-tracking mode: descend ONLY into the child containing the
            // witness, so that the box hugs the witness ever more tightly; any
            // prune of such a box is a soundness failure.
            if let Some(w) = witness {
                if track && !witness_in(&child.v, w) { continue; }
            }
            let frac = child.v[k].wid() / nd.v[k].wid();
            child.logvol = nd.logvol + if frac > 0.0 { frac.log2() } else { -1074.0 };
            let before = child.v.clone();
            if p.propagate(&mut child.v) {
                if let Some(w) = witness {
                    if witness_in(&before, w) {
                        eprintln!("SOUNDNESS FAILURE at depth {}: pruned box contains witness", child.depth);
                        for (idx, iv) in before.iter().enumerate() {
                            eprintln!("  v[{}] = [{:.17e},{:.17e}]  wit={:.17e}", idx, iv.lo, iv.hi, w[idx]);
                        }
                        std::process::exit(2);
                    }
                }
                pruned += 1;
                killed += 2f64.powf(child.logvol);
                // AUDIT: the TRUE relative volume of the box actually emitted
                // (its pre-propagation box `before`), measured against the
                // NOMINAL root box ([0,L]^2 x [0,1])^n, i.e. against the mu of
                // REPORT.md section 6.2.
                unsafe {
                    let n = p.n;
                    let mut lv = 0.0f64;
                    for kk in 0..3 * n {
                        let nomw = if kk >= 2 * n { 1.0 } else { p.l };
                        let ww = before[kk].wid().max(0.0);
                        lv += (ww / nomw).log2();
                    }
                    TRUEVOL += 2f64.powf(lv);
                }
                if dump_left > 0 {
                    dump_ctr += 1;
                    if dump_ctr % dump_stride == 0 {
                        use std::io::Write;
                        let f = dumpf.as_mut().unwrap();
                        let mut s = String::new();
                        for iv in before.iter() {
                            s.push_str(&format!("{:.17e} {:.17e} ", iv.lo, iv.hi));
                        }
                        s.push('\n');
                        f.write_all(s.as_bytes()).unwrap();
                        dump_left -= 1;
                    }
                }
            } else {
                // narrowing must never cut away an admissible configuration
                if let Some(w) = witness {
                    if witness_in(&before, w) && !witness_in(&child.v, w) {
                        eprintln!("SOUNDNESS FAILURE at depth {}: propagation narrowed a box away from the witness", child.depth);
                        for (idx, iv) in child.v.iter().enumerate() {
                            if w[idx] < iv.lo || w[idx] > iv.hi {
                                eprintln!("  v[{}] = [{:.17e},{:.17e}]  wit={:.17e}  (was [{:.17e},{:.17e}])",
                                          idx, iv.lo, iv.hi, w[idx], before[idx].lo, before[idx].hi);
                            }
                        }
                        std::process::exit(2);
                    }
                }
                stack.push(child);
            }
        }
    }
    Stats { nodes, pruned, killed: killed, open, complete: true,
            secs: t0.elapsed().as_secs_f64(), maxdepth: maxd }
}

// ---------------------------------------------------------------- self tests

fn iv_contains(a: Iv, x: f64) -> bool { a.lo <= x && x <= a.hi }

fn selftest() {
    // (T1) interval arithmetic must enclose exact results, tested on hostile inputs
    let mut rng = 0x243F6A8885A308D3u64;
    let mut next = || { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; rng };
    let mut bad = 0u64;
    for _ in 0..2_000_000 {
        let a = (next() as f64 / u64::MAX as f64) * 10.0 - 5.0;
        let b = a + (next() as f64 / u64::MAX as f64) * 2.0;
        let c = (next() as f64 / u64::MAX as f64) * 10.0 - 5.0;
        let d = c + (next() as f64 / u64::MAX as f64) * 2.0;
        let (x, y) = (Iv::new(a, b), Iv::new(c, d));
        // sample points and check enclosure
        for _ in 0..3 {
            let u = a + (b - a) * (next() as f64 / u64::MAX as f64);
            let v = c + (d - c) * (next() as f64 / u64::MAX as f64);
            if !iv_contains(x.add(y), u + v) { bad += 1; }
            if !iv_contains(x.sub(y), u - v) { bad += 1; }
            if !iv_contains(x.mul(y), u * v) { bad += 1; }
            if !iv_contains(x.sqr(), u * u) { bad += 1; }
            if !iv_contains(x.abs(), u.abs()) { bad += 1; }
        }
    }
    println!("T1 interval enclosure violations: {}", bad);
    // (T2) w_min / w_max bracket the true w on the interval
    let mut bad2 = 0u64;
    for _ in 0..200_000 {
        let a = (next() as f64 / u64::MAX as f64);
        let b = a + (next() as f64 / u64::MAX as f64) * (1.0 - a);
        let t = Iv::new(a, b);
        let (lo, hi) = (w_min(t), w_max(t));
        for _ in 0..8 {
            let u = a + (b - a) * (next() as f64 / u64::MAX as f64);
            let th = 2.0 * u.atan();
            let wv = th.cos().abs() + th.sin().abs();
            if wv < lo - 1e-12 || wv > hi + 1e-12 { bad2 += 1; }
        }
    }
    println!("T2 w bracket violations: {}", bad2);
}

// --------------------------------------------------- depth-D exclusion probe
//
// X_D := the union of the nominal cells that the (conceptual) complete
// bisection tree of depth <= D prunes.  X_D is an explicit union of boxes, each
// of which is rigorously proved to contain no admissible packing.  For a given
// configuration p, the path of p through the tree is deterministic, so
//   p in X_D  <=>  some box on p's root-path (down to depth D) is pruned.
// This probe reports, for each sample point, the depth at which it is excluded
// (or -1 if it survives to depth D).
fn probe(p: &Prob, pts: &[Vec<f64>], maxdepth: u32) -> Vec<i32> {
    let mut out = Vec::with_capacity(pts.len());
    for pt in pts {
        let mut nd = p.root();
        if p.propagate(&mut nd.v) { out.push(0); continue; }
        let mut res: i32 = -1;
        for d in 0..maxdepth {
            let k = p.choose_var(&nd.v);
            let mid = 0.5 * (nd.v[k].lo + nd.v[k].hi);
            if !(mid > nd.v[k].lo && mid < nd.v[k].hi) { break; }
            let mut child = nd.clone();
            child.depth = d + 1;
            if pt[k] <= mid { child.v[k].hi = mid; } else { child.v[k].lo = mid; }
            if p.propagate(&mut child.v) { res = (d + 1) as i32; break; }
            nd = child;
        }
        out.push(res);
    }
    out
}

// ---------------------------------------------------------------- main

// ---------------------------------------------------------------- AUDIT probes
//
// probe2: same descent as probe(), but ALSO tracks whether the sample point is
// actually inside the current box.  Reports, per point:
//   in_root   : 1 if pt lies in the root box AFTER root propagation
//   d_leave   : depth at which pt first left the current box (-1 = never)
//   d_prune   : depth at which the engine's box was pruned (-1 = survived)
// If d_leave >= 0 and d_leave < d_prune, the pruned box does NOT contain pt, so
// the claim "pt in X_D" is not established by this path.
fn probe2(p: &Prob, pts: &[Vec<f64>], maxdepth: u32) -> Vec<(i32, i32, i32)> {
    let mut out = Vec::with_capacity(pts.len());
    for pt in pts {
        let mut nd = p.root();
        let rootpruned = p.propagate(&mut nd.v);
        let in_root = if witness_in(&nd.v, pt) { 1 } else { 0 };
        if rootpruned { out.push((in_root, -1, 0)); continue; }
        let mut d_leave: i32 = if in_root == 1 { -1 } else { 0 };
        let mut d_prune: i32 = -1;
        for d in 0..maxdepth {
            let k = p.choose_var(&nd.v);
            let mid = 0.5 * (nd.v[k].lo + nd.v[k].hi);
            if !(mid > nd.v[k].lo && mid < nd.v[k].hi) { break; }
            let mut child = nd.clone();
            child.depth = d + 1;
            if pt[k] <= mid { child.v[k].hi = mid; } else { child.v[k].lo = mid; }
            if d_leave < 0 && !witness_in(&child.v, pt) { d_leave = (d + 1) as i32; }
            if p.propagate(&mut child.v) { d_prune = (d + 1) as i32; break; }
            if d_leave < 0 && !witness_in(&child.v, pt) { d_leave = (d + 1) as i32; }
            nd = child;
        }
        out.push((in_root, d_leave, d_prune));
    }
    out
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() >= 2 && args[1] == "selftest" { selftest(); return; }
    if args.len() >= 4 && args[1] == "rootbox" {
        // print the root box AFTER propagation and its volume ratio to the nominal
        // root box ([0,L]^2 x [0,1])^n, which is the measure mu of REPORT.md §6.2.
        let n: usize = args[2].parse().unwrap();
        let l: f64 = nx_up(args[3].parse::<f64>().unwrap());
        let symm = args.len() > 4 && args[4] == "prove";
        let p = Prob { n, l, sym_relabel: symm, sym_dihedral: symm };
        let mut r = p.root();
        let pruned = p.propagate(&mut r.v);
        let mut logratio = 0.0f64;
        for k in 0..3 * n {
            let nomw = if k >= 2 * n { 1.0 } else { l };
            let w = r.v[k].wid().max(0.0);
            logratio += (w / nomw).log2();
        }
        println!("rootbox n={} L={:.17} symm={} pruned={}", n, l, symm, pruned);
        for k in 0..3 * n {
            println!("  v[{}] = [{:.17},{:.17}]", k, r.v[k].lo, r.v[k].hi);
        }
        println!("ROOTVOL_RATIO = 2^{:.6} = {:.6e}", logratio, 2f64.powf(logratio));
        return;
    }
    if args.len() >= 7 && args[1] == "ptest2" {
        let n: usize = args[2].parse().unwrap();
        let l: f64 = nx_up(args[3].parse::<f64>().unwrap());
        let maxdepth: u32 = args[4].parse().unwrap();
        let file = args[5].clone();
        let symm = args[6] == "prove";
        let p = Prob { n, l, sym_relabel: symm, sym_dihedral: symm };
        let s = std::fs::read_to_string(&file).unwrap();
        let mut pts: Vec<Vec<f64>> = Vec::new();
        for line in s.lines() {
            let vv: Vec<f64> = line.split_whitespace().map(|z| z.parse::<f64>().unwrap()).collect();
            if vv.len() == 3 * n { pts.push(vv); }
        }
        let res = probe2(&p, &pts, maxdepth);
        let tot = res.len();
        let mut in_root = 0; let mut left = 0; let mut pruned_ok = 0;
        let mut fictitious = 0; let mut survived = 0;
        for (ir, dl, dp) in &res {
            if *ir == 1 { in_root += 1; }
            if *dl >= 0 { left += 1; }
            if *dp >= 0 {
                if *dl >= 0 && *dl <= *dp { fictitious += 1; } else { pruned_ok += 1; }
            } else { survived += 1; }
        }
        println!("ptest2 n={} L={:.17} maxdepth={} file={} symm={}", n, l, maxdepth, file, symm);
        println!("  samples                              : {}", tot);
        println!("  in root box after root propagation   : {}", in_root);
        println!("  left the box at some depth           : {}", left);
        println!("  PRUNED with point still inside box   : {}   <-- genuine 'p in X_D'", pruned_ok);
        println!("  PRUNED but point already outside box : {}   <-- FICTITIOUS path", fictitious);
        println!("  survived to maxdepth                 : {}", survived);
        for (i, (ir, dl, dp)) in res.iter().enumerate() {
            println!("#p {} in_root={} d_leave={} d_prune={}", i, ir, dl, dp);
        }
        return;
    }
    // usage: bnb n L mode budget maxdepth timelimit [witnessfile]
    let n: usize = args[1].parse().unwrap();
    let l: f64 = args[2].parse().unwrap();
    let l = nx_up(l); // use an upper bound of L: infeasibility at L' >= L implies it at L
    let mode = args[3].clone();          // prove | scope | scope-widest
    let budget: u64 = args[4].parse().unwrap();
    let maxdepth: u32 = args[5].parse().unwrap();
    let timelimit: f64 = args[6].parse().unwrap();
    let wit: Option<Vec<f64>> = if args.len() > 7 {
        let s = std::fs::read_to_string(&args[7]).unwrap();
        Some(s.split_whitespace().map(|x| x.parse::<f64>().unwrap()).collect())
    } else { None };
    let p = Prob {
        n, l,
        sym_relabel: mode == "prove",
        sym_dihedral: mode == "prove",
    };
    let widest = mode == "scope-widest" || mode == "wittrack";
    if mode == "ptest" {
        let s = std::fs::read_to_string(&args[7]).unwrap();
        let mut pts: Vec<Vec<f64>> = Vec::new();
        for line in s.lines() {
            let vv: Vec<f64> = line.split_whitespace().map(|z| z.parse::<f64>().unwrap()).collect();
            if vv.len() == 3 * n { pts.push(vv); }
        }
        let t0 = Instant::now();
        let res = probe(&p, &pts, maxdepth);
        let tot = res.len();
        let mut cum = vec![0usize; (maxdepth as usize) + 2];
        let mut surv = 0usize;
        for r in &res {
            if *r < 0 { surv += 1; } else { cum[*r as usize] += 1; }
        }
        let mut acc = 0usize;
        println!("# depth-D exclusion probe: {} samples, maxdepth {}, {:.1}s", tot, maxdepth, t0.elapsed().as_secs_f64());
        for d in 0..=(maxdepth as usize) {
            acc += cum[d];
            if cum[d] > 0 || d == maxdepth as usize {
                println!("D={:4}  excluded {:7} / {:7}  = {:.6}", d, acc, tot, acc as f64 / tot as f64);
            }
        }
        println!("survived to depth {}: {} / {} = {:.6}", maxdepth, surv, tot, surv as f64 / tot as f64);
        for (i, r) in res.iter().enumerate() { println!("#d {} {}", i, r); }
        return;
    }
    let track = mode == "wittrack";
    let st = bnb(&p, budget, maxdepth, timelimit, widest, wit.as_ref(), track);
    println!("n={} L={:.17} mode={} nodes={} pruned={} killed={:.12e} open={:.12e} complete={} maxdepth={} secs={:.2}",
             n, l, mode, st.nodes, st.pruned, st.killed, st.open, st.complete, st.maxdepth, st.secs);
    unsafe {
        println!("AUDIT: killed(engine, relative to POST-ROOT-PROPAGATION box) = {:.12e}", st.killed);
        println!("AUDIT: mu(union of emitted pruned boxes), relative to NOMINAL ([0,L]^2 x [0,1])^n = {:.12e}", TRUEVOL);
    }
    if st.complete && st.open == 0.0 {
        println!("RESULT: INFEASIBLE (no admissible packing of {} unit squares in [0,{}]^2)", n, l);
    } else if st.complete {
        println!("RESULT: COMPLETE-BUT-NOT-ALL-KILLED killed={:.6}", st.killed);
    } else {
        println!("RESULT: BUDGET-EXHAUSTED  excluded measure fraction >= {:.12e}", st.killed);
    }
}
