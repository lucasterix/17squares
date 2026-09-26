//! Own fixed-point dyadic interval arithmetic on num-bigint (pure Rust big integers).
//! A value is an interval [lo, hi] * 2^-PREC with integer end points; every operation rounds OUTWARD
//! (lower end towards -infinity, upper end towards +infinity) by exact floor/ceil integer division.
//! No floating point is used for any bound.

use num_bigint::BigInt;
use num_integer::Integer;
use num_traits::{One, Signed, ToPrimitive, Zero};
use std::sync::OnceLock;

pub const PREC: usize = 320;

pub fn pow2(k: usize) -> BigInt {
    BigInt::one() << k
}

static SCALE: OnceLock<BigInt> = OnceLock::new();
pub fn scale() -> &'static BigInt {
    SCALE.get_or_init(|| pow2(PREC))
}

/// floor(a / b), b > 0
pub fn fdiv(a: &BigInt, b: &BigInt) -> BigInt {
    assert!(b.is_positive());
    a.div_floor(b)
}
/// ceil(a / b), b > 0
pub fn cdiv(a: &BigInt, b: &BigInt) -> BigInt {
    assert!(b.is_positive());
    -((-a).div_floor(b))
}

#[derive(Clone, Debug, PartialEq)]
pub struct Iv {
    pub lo: BigInt,
    pub hi: BigInt,
}

impl Iv {
    pub fn zero() -> Iv {
        Iv { lo: BigInt::zero(), hi: BigInt::zero() }
    }
    pub fn from_int(n: &BigInt) -> Iv {
        let m = n << PREC;
        Iv { lo: m.clone(), hi: m }
    }
    pub fn from_i64(n: i64) -> Iv {
        Iv::from_int(&BigInt::from(n))
    }
    /// enclosure of num/den (den != 0)
    pub fn from_ratio(num: &BigInt, den: &BigInt) -> Iv {
        assert!(!den.is_zero());
        let (n, d) = if den.is_negative() { (-num, -den) } else { (num.clone(), den.clone()) };
        let s = n << PREC;
        Iv { lo: fdiv(&s, &d), hi: cdiv(&s, &d) }
    }
    pub fn from_ratio_i64(num: i64, den: i64) -> Iv {
        Iv::from_ratio(&BigInt::from(num), &BigInt::from(den))
    }
    /// the interval [a, b] (a <= b rationals given as enclosures): hull of two intervals
    pub fn hull(&self, o: &Iv) -> Iv {
        Iv {
            lo: if self.lo < o.lo { self.lo.clone() } else { o.lo.clone() },
            hi: if self.hi > o.hi { self.hi.clone() } else { o.hi.clone() },
        }
    }
    /// intersection (panics if empty: two valid enclosures of the same quantity always intersect)
    pub fn meet(&self, o: &Iv) -> Iv {
        let lo = if self.lo > o.lo { self.lo.clone() } else { o.lo.clone() };
        let hi = if self.hi < o.hi { self.hi.clone() } else { o.hi.clone() };
        assert!(lo <= hi, "empty intersection of two enclosures");
        Iv { lo, hi }
    }
    pub fn add(&self, o: &Iv) -> Iv {
        Iv { lo: &self.lo + &o.lo, hi: &self.hi + &o.hi }
    }
    pub fn sub(&self, o: &Iv) -> Iv {
        Iv { lo: &self.lo - &o.hi, hi: &self.hi - &o.lo }
    }
    pub fn neg(&self) -> Iv {
        Iv { lo: -&self.hi, hi: -&self.lo }
    }
    pub fn mul(&self, o: &Iv) -> Iv {
        let p = [&self.lo * &o.lo, &self.lo * &o.hi, &self.hi * &o.lo, &self.hi * &o.hi];
        let mut mn = p[0].clone();
        let mut mx = p[0].clone();
        for x in p.iter().skip(1) {
            if *x < mn {
                mn = x.clone();
            }
            if *x > mx {
                mx = x.clone();
            }
        }
        Iv { lo: fdiv(&mn, scale()), hi: cdiv(&mx, scale()) }
    }
    /// multiply by the exact rational num/den (den > 0)
    pub fn mul_ratio(&self, num: &BigInt, den: &BigInt) -> Iv {
        assert!(den.is_positive());
        let a = &self.lo * num;
        let b = &self.hi * num;
        let (mn, mx) = if a <= b { (a, b) } else { (b, a) };
        Iv { lo: fdiv(&mn, den), hi: cdiv(&mx, den) }
    }
    /// divide by a positive integer
    pub fn div_pos_int(&self, d: &BigInt) -> Iv {
        assert!(d.is_positive());
        Iv { lo: fdiv(&self.lo, d), hi: cdiv(&self.hi, d) }
    }
    /// [-r, r] for r >= 0 (upper end of self used)
    pub fn sym(&self) -> Iv {
        let m = self.mag();
        Iv { lo: -m.clone(), hi: m }
    }
    /// max(|lo|, |hi|) (upper bound of |x|)
    pub fn mag(&self) -> BigInt {
        let a = self.lo.abs();
        let b = self.hi.abs();
        if a > b { a } else { b }
    }
    pub fn contains_zero(&self) -> bool {
        !self.lo.is_positive() && !self.hi.is_negative()
    }
    pub fn is_pos(&self) -> bool {
        self.lo.is_positive()
    }
    pub fn is_neg(&self) -> bool {
        self.hi.is_negative()
    }
    pub fn width_f64(&self) -> f64 {
        big_to_f64_scaled(&(&self.hi - &self.lo), PREC)
    }
    pub fn mid_f64(&self) -> f64 {
        big_to_f64_scaled(&(&self.hi + &self.lo), PREC + 1)
    }
    pub fn lo_f64(&self) -> f64 {
        big_to_f64_scaled(&self.lo, PREC)
    }
    pub fn hi_f64(&self) -> f64 {
        big_to_f64_scaled(&self.hi, PREC)
    }
    /// outward rounding of the end points to the grid 2^-bits: returns integer (lo, hi) with lo*2^-bits <= x <= hi*2^-bits
    pub fn to_grid(&self, bits: usize) -> (BigInt, BigInt) {
        assert!(bits <= PREC);
        let d = pow2(PREC - bits);
        (fdiv(&self.lo, &d), cdiv(&self.hi, &d))
    }
    pub fn square(&self) -> Iv {
        // tighter than mul(self,self) when the interval contains 0
        let m = self.mul(self);
        if self.contains_zero() {
            Iv { lo: BigInt::zero(), hi: m.hi }
        } else {
            let lo = if m.lo.is_negative() { BigInt::zero() } else { m.lo };
            Iv { lo, hi: m.hi }
        }
    }
}

/// value of an integer m * 2^-shift as f64 (display only)
pub fn big_to_f64_scaled(m: &BigInt, shift: usize) -> f64 {
    // keep ~60 significant bits
    let bits = m.bits() as i64;
    if bits == 0 {
        return 0.0;
    }
    let drop = if bits > 60 { bits - 60 } else { 0 };
    let top = (m >> (drop as usize)).to_f64().unwrap();
    top * 2f64.powi((drop - shift as i64) as i32)
}

/// sin and cos enclosures of a (small) interval argument phi with |phi| <= 1/2, by the Taylor series with
/// explicit remainder: for |x| <= 1 the series of sin/cos are alternating with decreasing terms, so the
/// truncation error is bounded by the first omitted term.
pub fn sin_cos(phi: &Iv) -> (Iv, Iv) {
    let half = Iv::from_ratio_i64(1, 2);
    let m = phi.mag();
    assert!(m <= half.hi, "sin_cos: |phi| must be <= 1/2");
    // number of terms: smallest nterms with |phi|^(2 nterms + 2)/(2 nterms + 2)! < 2^-(PREC+24) (FLOAT choice of the
    // truncation order only; the remainder actually used below is bounded rigorously for that order)
    let mf = big_to_f64_scaled(&m, PREC).max(1e-30);
    let mut nterms = 2usize;
    loop {
        let kk = (2 * nterms + 2) as f64;
        let mut lf = 0.0f64; // log2(kk!)
        for i in 2..=(2 * nterms + 2) {
            lf += (i as f64).log2();
        }
        if kk * (-mf.log2()) + lf > (PREC + 24) as f64 || nterms >= 40 {
            break;
        }
        nterms += 1;
    }
    // powers
    let mut s = Iv::zero();
    let mut c = Iv::zero();
    let mut pw = Iv::from_i64(1); // phi^k
    let mut fact = BigInt::one(); // k!
    for k in 0..(2 * nterms + 2) {
        if k > 0 {
            pw = pw.mul(phi);
            fact *= BigInt::from(k as u64);
        }
        let term = pw.div_pos_int(&fact);
        match k % 4 {
            0 => c = c.add(&term),
            1 => s = s.add(&term),
            2 => c = c.sub(&term),
            3 => s = s.sub(&term),
            _ => unreachable!(),
        }
    }
    // remainder bound: |phi|^(K)/K! with K = 2*nterms+2
    let kk = 2 * nterms + 2;
    let rb = Iv { lo: m.clone(), hi: m.clone() }; // |phi| upper bound (point)
    let mut pwr = Iv::from_i64(1);
    for _ in 0..kk {
        pwr = pwr.mul(&rb);
    }
    let mut f = BigInt::one();
    for k in 1..=kk {
        f *= BigInt::from(k as u64);
    }
    let rem = pwr.div_pos_int(&f);
    let r = Iv { lo: -rem.hi.clone(), hi: rem.hi.clone() };
    (s.add(&r), c.add(&r))
}
