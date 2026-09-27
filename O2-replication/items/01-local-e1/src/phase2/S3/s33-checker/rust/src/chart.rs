//! Chart B' rows (own definitions from the manuscript, Definition 7.1 and Tables 2-3), exact values/gradients/
//! Hessians at E1 in K, interval Hessian box enclosures (mean-value form with interval first-order AD),
//! and interval row values at explicit configurations.

use crate::dy::{self, sin_cos, Iv};
use crate::e1::E1;
use crate::kf::KE;
use num_bigint::BigInt;
use num_traits::{One, Signed, Zero};
use std::collections::BTreeMap;

pub const R13: [usize; 13] = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16];
pub const NV: usize = 39;

pub fn pos13(i: usize) -> usize {
    R13.iter().position(|&x| x == i).unwrap_or_else(|| panic!("square {} not in the chart", i))
}
/// variable index: 3*pos(i) + {x:0, y:1, t:2}  (the order of a1b/a2: for i in R13, for c in "xyt")
pub fn var(i: usize, c: usize) -> usize {
    3 * pos13(i) + c
}
pub fn var_name(v: usize) -> String {
    format!("{}:{}", R13[v / 3], ["x", "y", "t"][v % 3])
}
pub fn var_of_name(s: &str) -> usize {
    let mut it = s.split(':');
    let i: usize = it.next().unwrap().parse().unwrap();
    let c = match it.next().unwrap() {
        "x" => 0,
        "y" => 1,
        "t" => 2,
        _ => panic!("var name"),
    };
    var(i, c)
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum WallK {
    XGe0,
    YGe0,
    XLeL,
    YLeL,
}

#[derive(Clone, Debug, PartialEq)]
pub enum Row {
    Wall { i: usize, k: usize, w: WallK },
    ShelfMid,               // y(M_6) - 1, M_6 = a_6 - v_6/2
    ShelfVertex { k: usize }, // y(P_{6,k}) - 1 (refuted vertex rows; controls only)
    Pair { o: usize, m: usize, q: usize, k: usize, strut: bool },
}

pub fn parse_row(id: &str) -> Row {
    let p: Vec<&str> = id.split(':').collect();
    match p[0] {
        "wall" => {
            let w = match p[3] {
                "x>=0" => WallK::XGe0,
                "y>=0" => WallK::YGe0,
                "x<=L" => WallK::XLeL,
                "y<=L" => WallK::YLeL,
                _ => panic!("wall kind {}", id),
            };
            Row::Wall { i: p[1].parse().unwrap(), k: p[2].parse().unwrap(), w }
        }
        "shelfmid" => {
            assert_eq!(p[1], "6");
            Row::ShelfMid
        }
        "shelf" => {
            assert_eq!(p[1], "6");
            Row::ShelfVertex { k: p[2].parse().unwrap() }
        }
        "pair" | "strut" => Row::Pair {
            o: p[1].parse().unwrap(),
            m: p[2].parse().unwrap(),
            q: p[3].parse().unwrap(),
            k: p[4].parse().unwrap(),
            strut: p[0] == "strut",
        },
        _ => panic!("unknown row {}", id),
    }
}

/// vertex body offsets (e1, e2) for k = 0..3: (+,+), (-,+), (-,-), (+,-)
pub const EK: [(i64, i64); 4] = [(1, 1), (-1, 1), (-1, -1), (1, -1)];

/// the 35 rows common to all branches (manuscript Table 2, verbatim ids)
pub const FIXED: [&str; 35] = [
    "wall:1:0:y<=L", "wall:1:1:x>=0", "wall:1:1:y<=L", "wall:1:2:x>=0", "wall:5:3:x<=L", "wall:6:1:x>=0",
    "wall:6:2:x>=0", "wall:10:0:y<=L", "wall:10:1:y<=L", "wall:11:0:x<=L", "wall:11:2:y>=0", "wall:11:3:y>=0",
    "wall:11:3:x<=L", "wall:12:2:y>=0", "wall:12:3:y>=0", "wall:14:0:x<=L", "wall:14:0:y<=L", "wall:14:1:y<=L",
    "wall:14:3:x<=L", "wall:15:1:x>=0", "wall:15:2:x>=0", "wall:16:0:x<=L", "wall:16:3:x<=L", "strut:8:3:16:1",
    "strut:3:3:12:1", "shelfmid:6", "pair:0:1:10:3", "pair:0:0:14:2", "pair:7:1:1:3", "pair:3:2:6:0",
    "pair:3:1:15:3", "pair:16:1:5:2", "pair:8:1:7:3", "pair:7:0:10:2", "pair:7:2:15:0",
];

/// the six multi-line pairs and their options (manuscript Table 3, verbatim ids)
pub fn multi() -> Vec<(&'static str, Vec<[&'static str; 2]>)> {
    vec![
        ("(0,5)", vec![["pair:0:3:5:0", "pair:0:3:5:1"], ["pair:5:1:0:2", "pair:5:1:0:3"]]),
        ("(0,8)", vec![["pair:0:2:8:0", "pair:0:2:8:3"], ["pair:8:0:0:1", "pair:8:0:0:2"]]),
        ("(3,8)", vec![["pair:3:0:8:1", "pair:3:0:8:2"], ["pair:8:2:3:0", "pair:8:2:3:3"]]),
        ("(11,12)", vec![["pair:11:2:12:0", "pair:11:2:12:3"], ["pair:12:0:11:1", "pair:12:0:11:2"]]),
        ("(11,16)", vec![["pair:11:1:16:2", "pair:11:1:16:3"], ["pair:16:3:11:0", "pair:16:3:11:1"]]),
        (
            "(12,16)",
            vec![
                ["pair:12:0:16:1", "pair:12:0:16:2"],
                ["pair:12:1:16:2", "pair:12:1:16:3"],
                ["pair:16:2:12:0", "pair:16:2:12:3"],
                ["pair:16:3:12:0", "pair:16:3:12:1"],
            ],
        ),
    ]
}

/// all 128 raw branches (47 row ids each): fixed rows then the chosen options in the order of multi()
pub fn raw_branches() -> Vec<Vec<String>> {
    let mu = multi();
    let mut out = Vec::new();
    let counts: Vec<usize> = mu.iter().map(|(_, o)| o.len()).collect();
    let total: usize = counts.iter().product();
    for idx in 0..total {
        let mut rows: Vec<String> = FIXED.iter().map(|s| s.to_string()).collect();
        let mut r = idx;
        let mut choice = vec![0; mu.len()];
        for (pi, c) in counts.iter().enumerate().rev() {
            choice[pi] = r % c;
            r /= c;
        }
        for (pi, (_, opts)) in mu.iter().enumerate() {
            for s in opts[choice[pi]].iter() {
                rows.push(s.to_string());
            }
        }
        out.push(rows);
    }
    out
}

/// exact row data at E1
pub struct RowExact {
    pub value: KE,
    pub grad: BTreeMap<usize, KE>, // var -> exact derivative (nonzero or structurally present)
    pub al: i64,                   // coefficient of dL
    pub hess: BTreeMap<(usize, usize), KE>, // (a<=b) -> exact second derivative at E1
}

fn two() -> BigInt {
    BigInt::from(2)
}

/// rho = R(theta) r0 for r0 = (e1/2, e2/2) : (e1 c - e2 s, e1 s + e2 c)/2
fn vert_off_k(c: &KE, s: &KE, k: usize) -> (KE, KE) {
    let (e1, e2) = EK[k];
    let e1k = KE::from_int(e1);
    let e2k = KE::from_int(e2);
    let x = e1k.mul(c).sub(&e2k.mul(s)).half();
    let y = e1k.mul(s).add(&e2k.mul(c)).half();
    (x, y)
}

/// n_{m}(theta): m=0: u=(c,s); 1: v=(-s,c); 2: -u; 3: -v
fn normal_k(c: &KE, s: &KE, m: usize) -> (KE, KE) {
    match m {
        0 => (c.clone(), s.clone()),
        1 => (s.neg(), c.clone()),
        2 => (c.neg(), s.neg()),
        3 => (s.clone(), c.neg()),
        _ => panic!("edge"),
    }
}

fn hkey(a: usize, b: usize) -> (usize, usize) {
    if a <= b { (a, b) } else { (b, a) }
}

pub fn row_exact(row: &Row, e: &E1) -> RowExact {
    let mut grad = BTreeMap::new();
    let mut hess = BTreeMap::new();
    let u = &e.u;
    match row {
        Row::Wall { i, k, w } => {
            let s = &e.sq[*i];
            let (rx, ry) = vert_off_k(&s.c, &s.s, *k);
            // J rho = (-ry, rx)
            let (value, gx, gy, gt, h, al) = match w {
                WallK::XGe0 => (s.x.add(&rx), Some(KE::from_int(1)), None, ry.neg(), rx.neg(), 0),
                WallK::YGe0 => (s.y.add(&ry), None, Some(KE::from_int(1)), rx.clone(), ry.neg(), 0),
                WallK::XLeL => (u.sub(&s.x).sub(&rx), Some(KE::from_int(-1)), None, ry.clone(), rx.clone(), 1),
                WallK::YLeL => (u.sub(&s.y).sub(&ry), None, Some(KE::from_int(-1)), rx.neg(), ry.clone(), 1),
            };
            if let Some(g) = gx {
                grad.insert(var(*i, 0), g);
            }
            if let Some(g) = gy {
                grad.insert(var(*i, 1), g);
            }
            grad.insert(var(*i, 2), gt);
            hess.insert(hkey(var(*i, 2), var(*i, 2)), h);
            RowExact { value, grad, al, hess }
        }
        Row::ShelfMid | Row::ShelfVertex { .. } => {
            let s = &e.sq[6];
            // body point: midpoint of edge 3, r0 = (0, -1/2); or vertex k
            let (rx, ry) = match row {
                Row::ShelfMid => {
                    // R(theta)(0,-1/2) = (s/2, -c/2)
                    (s.s.half(), s.c.half().neg())
                }
                Row::ShelfVertex { k } => vert_off_k(&s.c, &s.s, *k),
                _ => unreachable!(),
            };
            let value = s.y.add(&ry).sub(&KE::from_int(1));
            grad.insert(var(6, 1), KE::from_int(1));
            grad.insert(var(6, 2), rx.clone()); // (J rho)_y = rho_x
            hess.insert(hkey(var(6, 2), var(6, 2)), ry.neg()); // (J J rho)_y = -rho_y
            RowExact { value, grad, al: 0, hess }
        }
        Row::Pair { o, m, q, k, strut } => {
            let so = &e.sq[*o];
            let sq = &e.sq[*q];
            let (nx, ny) = normal_k(&so.c, &so.s, *m);
            let (rx, ry) = vert_off_k(&sq.c, &sq.s, *k);
            let dx = sq.x.sub(&so.x).add(&rx);
            let dy = sq.y.sub(&so.y).add(&ry);
            let off = if *strut { KE::from_rat(&BigInt::from(3), &two()) } else { KE::from_rat(&BigInt::one(), &two()) };
            let value = nx.mul(&dx).add(&ny.mul(&dy)).sub(&off);
            grad.insert(var(*o, 0), nx.neg());
            grad.insert(var(*o, 1), ny.neg());
            grad.insert(var(*q, 0), nx.clone());
            grad.insert(var(*q, 1), ny.clone());
            // d/dphi_o: (J n).d = -ny dx + nx dy
            grad.insert(var(*o, 2), ny.neg().mul(&dx).add(&nx.mul(&dy)));
            // d/dphi_q: n.(J rho) = -nx ry + ny rx
            grad.insert(var(*q, 2), nx.neg().mul(&ry).add(&ny.mul(&rx)));
            let nrho = nx.mul(&rx).add(&ny.mul(&ry));
            let nd = nx.mul(&dx).add(&ny.mul(&dy));
            let (to, tq, xo, yo, xq, yq) = (var(*o, 2), var(*q, 2), var(*o, 0), var(*o, 1), var(*q, 0), var(*q, 1));
            hess.insert(hkey(to, to), nd.neg());
            hess.insert(hkey(to, xo), ny.clone());
            hess.insert(hkey(to, yo), nx.neg());
            hess.insert(hkey(to, xq), ny.neg());
            hess.insert(hkey(to, yq), nx.clone());
            hess.insert(hkey(to, tq), nrho.clone());
            hess.insert(hkey(tq, tq), nrho.neg());
            RowExact { value, grad, al: 0, hess }
        }
    }
}

// ------------------------------------------------------------------------------------------------------------
// interval first-order AD over the local variables of a row (<= 6)
#[derive(Clone, Debug)]
pub struct Ad {
    pub v: Iv,
    pub d: Vec<Iv>,
}
pub const NL: usize = 6;
impl Ad {
    pub fn cst(v: Iv) -> Ad {
        Ad { v, d: vec![Iv::zero(); NL] }
    }
    pub fn add(&self, o: &Ad) -> Ad {
        Ad { v: self.v.add(&o.v), d: (0..NL).map(|i| self.d[i].add(&o.d[i])).collect() }
    }
    pub fn sub(&self, o: &Ad) -> Ad {
        Ad { v: self.v.sub(&o.v), d: (0..NL).map(|i| self.d[i].sub(&o.d[i])).collect() }
    }
    pub fn neg(&self) -> Ad {
        Ad { v: self.v.neg(), d: self.d.iter().map(|x| x.neg()).collect() }
    }
    pub fn mul(&self, o: &Ad) -> Ad {
        Ad {
            v: self.v.mul(&o.v),
            d: (0..NL).map(|i| self.d[i].mul(&o.v).add(&self.v.mul(&o.d[i]))).collect(),
        }
    }
    pub fn half(&self) -> Ad {
        let h = Iv::from_ratio_i64(1, 2);
        Ad { v: self.v.mul(&h), d: self.d.iter().map(|x| x.mul(&h)).collect() }
    }
}

/// clamp an enclosure of a cosine or sine to [-1, 1] (valid: |cos|, |sin| <= 1)
fn clamp1(v: Iv) -> Iv {
    let one = Iv::from_i64(1);
    let lo = if v.lo < -one.hi.clone() { -one.hi.clone() } else { v.lo };
    let hi = if v.hi > one.hi { one.hi.clone() } else { v.hi };
    Iv { lo, hi }
}

/// local pose of a square as AD numbers: (X, Y, C, S) with slots (bx, bx+1, bx+2) = (x, y, phi);
/// pos: enclosure of the position displacement (point 0 or [-r, r]); sc = (sin Phi, cos Phi) enclosures of the
/// angle displacement Phi (a point or a sub-interval)
fn pose_ad(e: &E1, i: usize, bx: usize, pos: &Iv, sc: &(Iv, Iv)) -> (Ad, Ad, Ad, Ad) {
    let s = &e.sq[i];
    let (sphi, cphi) = sc;
    let mut x = Ad::cst(s.xi.add(pos));
    x.d[bx] = Iv::from_i64(1);
    let mut y = Ad::cst(s.yi.add(pos));
    y.d[bx + 1] = Iv::from_i64(1);
    let cv = clamp1(s.ci.mul(cphi).sub(&s.si.mul(sphi)));
    let sv = clamp1(s.si.mul(cphi).add(&s.ci.mul(sphi)));
    let mut c = Ad::cst(cv.clone());
    c.d[bx + 2] = sv.neg();
    let mut sn = Ad::cst(sv);
    sn.d[bx + 2] = cv;
    (x, y, c, sn)
}

fn vert_off_ad(c: &Ad, s: &Ad, k: usize) -> (Ad, Ad) {
    let (e1, e2) = EK[k];
    let e1a = Ad::cst(Iv::from_i64(e1));
    let e2a = Ad::cst(Iv::from_i64(e2));
    (e1a.mul(c).sub(&e2a.mul(s)).half(), e1a.mul(s).add(&e2a.mul(c)).half())
}
fn normal_ad(c: &Ad, s: &Ad, m: usize) -> (Ad, Ad) {
    match m {
        0 => (c.clone(), s.clone()),
        1 => (s.neg(), c.clone()),
        2 => (c.neg(), s.neg()),
        3 => (s.clone(), c.neg()),
        _ => panic!(),
    }
}

/// Hessian entries of a row as AD numbers in local slots; returns list of (global a, global b, Ad) with a<=b.
/// (po, sco): displacement / angle data of the first square (owner o, or the wall/shelf square),
/// (pq, scq): of the second square q (pair and strut rows only)
fn hess_ad(row: &Row, e: &E1, po: &Iv, sco: &(Iv, Iv), pq: &Iv, scq: &(Iv, Iv)) -> Vec<(usize, usize, Ad)> {
    match row {
        Row::Wall { i, k, w } => {
            let (_, _, c, s) = pose_ad(e, *i, 0, po, sco);
            let (rx, ry) = vert_off_ad(&c, &s, *k);
            let h = match w {
                WallK::XGe0 => rx.neg(),
                WallK::YGe0 => ry.neg(),
                WallK::XLeL => rx,
                WallK::YLeL => ry,
            };
            vec![(var(*i, 2), var(*i, 2), h)]
        }
        Row::ShelfMid | Row::ShelfVertex { .. } => {
            let (_, _, c, s) = pose_ad(e, 6, 0, po, sco);
            let (_, ry) = match row {
                Row::ShelfMid => (s.half(), c.half().neg()),
                Row::ShelfVertex { k } => vert_off_ad(&c, &s, *k),
                _ => unreachable!(),
            };
            vec![(var(6, 2), var(6, 2), ry.neg())]
        }
        Row::Pair { o, m, q, k, .. } => {
            let (xo, yo, co, so) = pose_ad(e, *o, 0, po, sco);
            let (xq, yq, cq, sq) = pose_ad(e, *q, 3, pq, scq);
            let (nx, ny) = normal_ad(&co, &so, *m);
            let (rx, ry) = vert_off_ad(&cq, &sq, *k);
            let dx = xq.sub(&xo).add(&rx);
            let dy = yq.sub(&yo).add(&ry);
            let nrho = nx.mul(&rx).add(&ny.mul(&ry));
            let nd = nx.mul(&dx).add(&ny.mul(&dy));
            let (to, tq, vxo, vyo, vxq, vyq) = (var(*o, 2), var(*q, 2), var(*o, 0), var(*o, 1), var(*q, 0), var(*q, 1));
            let mut out = vec![
                (to, to, nd.neg()),
                (to, vxo, ny.clone()),
                (to, vyo, nx.neg()),
                (to, vxq, ny.neg()),
                (to, vyq, nx.clone()),
                (to, tq, nrho.clone()),
                (tq, tq, nrho.neg()),
            ];
            for t in out.iter_mut() {
                if t.0 > t.1 {
                    let a = t.0;
                    t.0 = t.1;
                    t.1 = a;
                }
            }
            out
        }
    }
}

/// number of local slots used by a row
fn nslots(row: &Row) -> usize {
    match row {
        Row::Pair { .. } => 6,
        _ => 3,
    }
}

/// number of angle sub-intervals per angle variable in the Hessian box enclosures
pub const HSUB: i64 = 8;

/// rigorous enclosures [lo, hi] of every Hessian entry over the box |z|_inf <= r (r = rn/rd rational):
/// every angle variable of the row is split into n sub-intervals [c - h, c + h] (h = r/n); on each sub-box
/// (positions in [-r, r], angles in their sub-intervals) the mean-value form
///     h(Sub) in h(centre) + sum_pos dh/dz(Sub) [-r, r] + sum_angle dh/dphi(Sub) [-h, h]
/// is intersected with the natural interval extension h(Sub); the union over the sub-boxes is returned
/// (third component), together with the enclosure of the value at E1 (fourth component).
pub fn hess_box_n(row: &Row, e: &E1, r: &Iv, n: i64) -> Vec<(usize, usize, Iv, Iv)> {
    let zero = Iv::zero();
    let pt0 = (Iv::zero(), Iv::from_i64(1));
    let at_e1 = hess_ad(row, e, &zero, &pt0, &zero, &pt0);
    let rs = r.sym();
    let ns = nslots(row);
    let two_angles = matches!(row, Row::Pair { .. });
    // sub-intervals of [-r, r]: centre c_k = -r + (2k+1) r/n, half width r/n
    let h = Iv { lo: dy::fdiv(&r.lo, &BigInt::from(n)), hi: dy::cdiv(&r.hi, &BigInt::from(n)) };
    let hs = h.sym();
    let subs: Vec<(Iv, Iv)> = (0..n)
        .map(|k| {
            // exact rational centre: r * (2k+1-n)/n  (r given as an enclosure of a rational; use its ends)
            let num = BigInt::from(2 * k + 1 - n);
            let c = r.mul_ratio(&num, &BigInt::from(n));
            // centre point enclosure c (tiny width); sub-interval = c + [-h, h]
            let sub = c.add(&hs);
            (c, sub)
        })
        .collect();
    let ang_o: Vec<(Iv, Iv)> = subs.clone();
    let ang_q: Vec<(Iv, Iv)> = if two_angles { subs.clone() } else { vec![(Iv::zero(), Iv::zero())] };
    let mut acc: Vec<Option<Iv>> = vec![None; at_e1.len()];
    for (co, so_) in &ang_o {
        for (cq, sq_) in &ang_q {
            let sc_co = sin_cos(co);
            let sc_so = sin_cos(so_);
            let sc_cq = sin_cos(cq);
            let sc_sq = sin_cos(sq_);
            let cen = hess_ad(row, e, &zero, &sc_co, &zero, &sc_cq);
            let bx = hess_ad(row, e, &rs, &sc_so, &rs, &sc_sq);
            for (idx, (hc, hb)) in cen.iter().zip(bx.iter()).enumerate() {
                assert_eq!((hc.0, hc.1), (hb.0, hb.1));
                let mut mv = hc.2.v.clone();
                for i in 0..ns {
                    let w = if i % 3 == 2 { &hs } else { &rs };
                    mv = mv.add(&hb.2.d[i].mul(w));
                }
                let mut enc = mv.meet(&hb.2.v);
                // monotone refinement: if every partial derivative has constant sign on the sub-box, the range is
                // [h(min corner), h(max corner)] (evaluated rigorously at the two corners)
                let mut sg = vec![0i32; ns];
                let mut mono = true;
                for i in 0..ns {
                    let d = &hb.2.d[i];
                    if d.lo.is_zero() && d.hi.is_zero() {
                        sg[i] = 0;
                    } else if !d.lo.is_negative() {
                        sg[i] = 1;
                    } else if !d.hi.is_positive() {
                        sg[i] = -1;
                    } else {
                        mono = false;
                    }
                }
                if mono {
                    let mut ends = Vec::new();
                    for dir in [1i32, -1] {
                        // corner values: positions +-r (or 0), angles c +- h (sub-interval ends) or c
                        let pick_pos = |i: usize| -> Iv {
                            match sg[i] * dir {
                                1 => r.clone(),
                                -1 => r.neg(),
                                _ => Iv::zero(),
                            }
                        };
                        let pick_ang = |i: usize, c: &Iv| -> Iv {
                            match sg[i] * dir {
                                1 => c.add(&h),
                                -1 => c.sub(&h),
                                _ => c.clone(),
                            }
                        };
                        // exact corner points: use the tight enclosures of r and of the centre, and the upper
                        // (lower) end of h as the half width; the resulting point enclosures lie inside the sub-box
                        // closure up to the outward rounding of r and h, which is covered by the hull below
                        let po = pick_pos(0);
                        let ao = pick_ang(2, co);
                        let pq = if ns == 6 { pick_pos(3) } else { Iv::zero() };
                        let aq = if ns == 6 { pick_ang(5, cq) } else { Iv::zero() };
                        // positions: slots 0,1 (o) share one displacement only if their signs agree; evaluate the
                        // entry with separate x/y displacements through a general evaluation
                        let mut dz = vec![Iv::zero(); 6];
                        dz[0] = pick_pos(0);
                        dz[1] = pick_pos(1);
                        dz[2] = ao.clone();
                        if ns == 6 {
                            dz[3] = pick_pos(3);
                            dz[4] = pick_pos(4);
                            dz[5] = aq.clone();
                        }
                        let _ = (&po, &pq);
                        let v = hess_at(row, e, &dz);
                        ends.push(v[idx].2.clone());
                    }
                    let mono_enc = Iv { lo: ends[1].lo.clone(), hi: ends[0].hi.clone() };
                    if mono_enc.lo <= mono_enc.hi {
                        // valid only if the corner enclosures are ordered; intersect (both are enclosures)
                        if mono_enc.lo <= enc.hi && enc.lo <= mono_enc.hi {
                            enc = enc.meet(&mono_enc);
                        }
                    }
                }
                acc[idx] = Some(match &acc[idx] {
                    None => enc,
                    Some(x) => x.hull(&enc),
                });
            }
        }
    }
    at_e1
        .iter()
        .zip(acc.into_iter())
        .map(|(c, a)| (c.0, c.1, a.unwrap(), c.2.v.clone()))
        .collect()
}

pub fn hess_box(row: &Row, e: &E1, r: &Iv) -> Vec<(usize, usize, Iv, Iv)> {
    hess_box_n(row, e, r, HSUB)
}

/// point evaluation of the Hessian entries at an explicit local configuration (for lower bounds of sup):
/// dz: per slot the displacement (x_o, y_o, phi_o, x_q, y_q, phi_q) as exact point intervals
pub fn hess_at(row: &Row, e: &E1, dzl: &[Iv]) -> Vec<(usize, usize, Iv)> {
    // pose with explicit displacements
    let pose = |i: usize, bx: usize| -> (Ad, Ad, Ad, Ad) {
        let s = &e.sq[i];
        let (sphi, cphi) = sin_cos(&dzl[bx + 2]);
        let x = Ad::cst(s.xi.add(&dzl[bx]));
        let y = Ad::cst(s.yi.add(&dzl[bx + 1]));
        let c = Ad::cst(s.ci.mul(&cphi).sub(&s.si.mul(&sphi)));
        let sn = Ad::cst(s.si.mul(&cphi).add(&s.ci.mul(&sphi)));
        (x, y, c, sn)
    };
    let v: Vec<(usize, usize, Ad)> = match row {
        Row::Wall { i, k, w } => {
            let (_, _, c, s) = pose(*i, 0);
            let (rx, ry) = vert_off_ad(&c, &s, *k);
            let h = match w {
                WallK::XGe0 => rx.neg(),
                WallK::YGe0 => ry.neg(),
                WallK::XLeL => rx,
                WallK::YLeL => ry,
            };
            vec![(var(*i, 2), var(*i, 2), h)]
        }
        Row::ShelfMid | Row::ShelfVertex { .. } => {
            let (_, _, c, s) = pose(6, 0);
            let (_, ry) = match row {
                Row::ShelfMid => (s.half(), c.half().neg()),
                Row::ShelfVertex { k } => vert_off_ad(&c, &s, *k),
                _ => unreachable!(),
            };
            vec![(var(6, 2), var(6, 2), ry.neg())]
        }
        Row::Pair { o, m, q, k, .. } => {
            let (xo, yo, co, so) = pose(*o, 0);
            let (xq, yq, cq, sq) = pose(*q, 3);
            let (nx, ny) = normal_ad(&co, &so, *m);
            let (rx, ry) = vert_off_ad(&cq, &sq, *k);
            let dx = xq.sub(&xo).add(&rx);
            let dy = yq.sub(&yo).add(&ry);
            let nrho = nx.mul(&rx).add(&ny.mul(&ry));
            let nd = nx.mul(&dx).add(&ny.mul(&dy));
            let (to, tq, vxo, vyo, vxq, vyq) = (var(*o, 2), var(*q, 2), var(*o, 0), var(*o, 1), var(*q, 0), var(*q, 1));
            let mut out = vec![
                (to, to, nd.neg()),
                (to, vxo, ny.clone()),
                (to, vyo, nx.neg()),
                (to, vxq, ny.neg()),
                (to, vyq, nx.clone()),
                (to, tq, nrho.clone()),
                (tq, tq, nrho.neg()),
            ];
            for t in out.iter_mut() {
                if t.0 > t.1 {
                    let a = t.0;
                    t.0 = t.1;
                    t.1 = a;
                }
            }
            out
        }
    };
    v.into_iter().map(|(a, b, h)| (a, b, h.v)).collect()
}

/// the local slot variables of a row (global var index per slot; usize::MAX = unused)
pub fn slot_vars(row: &Row) -> Vec<usize> {
    match row {
        Row::Wall { i, .. } => vec![var(*i, 0), var(*i, 1), var(*i, 2)],
        Row::ShelfMid | Row::ShelfVertex { .. } => vec![var(6, 0), var(6, 1), var(6, 2)],
        Row::Pair { o, q, .. } => vec![var(*o, 0), var(*o, 1), var(*o, 2), var(*q, 0), var(*q, 1), var(*q, 2)],
    }
}

/// interval value of a row g(z) + aL dL at an explicit chart point z (all 39 displacements, exact rationals as
/// point intervals) and side increment dL
pub fn row_value_at(row: &Row, e: &E1, z: &[Iv], dl: &Iv) -> Iv {
    let pose = |i: usize| -> (Iv, Iv, Iv, Iv) {
        let s = &e.sq[i];
        let (sphi, cphi) = sin_cos(&z[var(i, 2)]);
        (
            s.xi.add(&z[var(i, 0)]),
            s.yi.add(&z[var(i, 1)]),
            s.ci.mul(&cphi).sub(&s.si.mul(&sphi)),
            s.si.mul(&cphi).add(&s.ci.mul(&sphi)),
        )
    };
    let half = Iv::from_ratio_i64(1, 2);
    let voff = |c: &Iv, s: &Iv, k: usize| -> (Iv, Iv) {
        let (e1, e2) = EK[k];
        let (a, b) = (Iv::from_i64(e1), Iv::from_i64(e2));
        (a.mul(c).sub(&b.mul(s)).mul(&half), a.mul(s).add(&b.mul(c)).mul(&half))
    };
    let lv = e.ui.add(dl);
    match row {
        Row::Wall { i, k, w } => {
            let (x, y, c, s) = pose(*i);
            let (rx, ry) = voff(&c, &s, *k);
            match w {
                WallK::XGe0 => x.add(&rx),
                WallK::YGe0 => y.add(&ry),
                WallK::XLeL => lv.sub(&x).sub(&rx),
                WallK::YLeL => lv.sub(&y).sub(&ry),
            }
        }
        Row::ShelfMid => {
            let (_, y, c, _) = pose(6);
            y.sub(&c.mul(&half)).sub(&Iv::from_i64(1))
        }
        Row::ShelfVertex { k } => {
            let (_, y, c, s) = pose(6);
            let (_, ry) = voff(&c, &s, *k);
            y.add(&ry).sub(&Iv::from_i64(1))
        }
        Row::Pair { o, m, q, k, strut } => {
            let (xo, yo, co, so) = pose(*o);
            let (xq, yq, cq, sq) = pose(*q);
            let (nx, ny) = match m {
                0 => (co.clone(), so.clone()),
                1 => (so.neg(), co.clone()),
                2 => (co.neg(), so.neg()),
                3 => (so.clone(), co.neg()),
                _ => panic!(),
            };
            let (rx, ry) = voff(&cq, &sq, *k);
            let off = if *strut { Iv::from_ratio_i64(3, 2) } else { half.clone() };
            nx.mul(&xq.sub(&xo).add(&rx)).add(&ny.mul(&yq.sub(&yo).add(&ry))).sub(&off)
        }
    }
}

/// f64 evaluation of a row at a displacement z (FLOAT; only for the finite-difference sanity check of the
/// closed-form Hessians)
pub fn row_value_f64(row: &Row, e: &E1, z: &[f64]) -> f64 {
    let pose = |i: usize| -> (f64, f64, f64, f64) {
        let s = &e.sq[i];
        let th0 = s.si.mid_f64().atan2(s.ci.mid_f64());
        let th = th0 + z[var(i, 2)];
        (s.xi.mid_f64() + z[var(i, 0)], s.yi.mid_f64() + z[var(i, 1)], th.cos(), th.sin())
    };
    let voff = |c: f64, s: f64, k: usize| -> (f64, f64) {
        let (e1, e2) = EK[k];
        (((e1 as f64) * c - (e2 as f64) * s) / 2.0, ((e1 as f64) * s + (e2 as f64) * c) / 2.0)
    };
    let u = e.ui.mid_f64();
    match row {
        Row::Wall { i, k, w } => {
            let (x, y, c, s) = pose(*i);
            let (rx, ry) = voff(c, s, *k);
            match w {
                WallK::XGe0 => x + rx,
                WallK::YGe0 => y + ry,
                WallK::XLeL => u - x - rx,
                WallK::YLeL => u - y - ry,
            }
        }
        Row::ShelfMid => {
            let (_, y, c, _) = pose(6);
            y - c / 2.0 - 1.0
        }
        Row::ShelfVertex { k } => {
            let (_, y, c, s) = pose(6);
            y + voff(c, s, *k).1 - 1.0
        }
        Row::Pair { o, m, q, k, strut } => {
            let (xo, yo, co, so) = pose(*o);
            let (xq, yq, cq, sq) = pose(*q);
            let (nx, ny) = match m {
                0 => (co, so),
                1 => (-so, co),
                2 => (-co, -so),
                3 => (so, -co),
                _ => panic!(),
            };
            let (rx, ry) = voff(cq, sq, *k);
            nx * (xq - xo + rx) + ny * (yq - yo + ry) - if *strut { 1.5 } else { 0.5 }
        }
    }
}

pub fn _unused() {
    let _ = dy::PREC;
}
