//! Own exact arithmetic in K = Q[t]/(P_t), P_t monic of degree 18 with integer coefficients.
//! An element is (num[0..18], den) meaning (sum num_i t^i)/den, den > 0, gcd(num, den) = 1.

use crate::dy::{Iv};
use num_bigint::BigInt;
use num_integer::Integer;
use num_traits::{One, Signed, Zero};

pub const DEG: usize = 18;

/// P_t ascending coefficients, transcribed from the manuscript (eq. src:Pt, verbatim copy of the source):
/// P_t = t^18+8t^17+26t^16+44t^15+92t^14+236t^13+268t^12+60t^11+190t^10-116t^9-360t^8-380t^7-20t^6
///       +132t^5+68t^4+20t^3-7t^2-4t-2
pub const PT_ASC: [i64; 19] = [
    -2, -4, -7, 20, 68, 132, -20, -380, -360, -116, 190, 60, 268, 236, 92, 44, 26, 8, 1,
];

#[derive(Clone, Debug)]
pub struct KE {
    pub num: Vec<BigInt>,
    pub den: BigInt,
}

pub fn parse_rat(s: &str) -> (BigInt, BigInt) {
    let s = s.trim();
    if let Some(pos) = s.find('/') {
        let n: BigInt = s[..pos].parse().expect("rat num");
        let d: BigInt = s[pos + 1..].parse().expect("rat den");
        assert!(!d.is_zero());
        if d.is_negative() { (-n, -d) } else { (n, d) }
    } else {
        (s.parse().expect("int"), BigInt::one())
    }
}

impl KE {
    pub fn zero() -> KE {
        KE { num: vec![BigInt::zero(); DEG], den: BigInt::one() }
    }
    pub fn from_int(n: i64) -> KE {
        let mut k = KE::zero();
        k.num[0] = BigInt::from(n);
        k
    }
    pub fn from_rat(n: &BigInt, d: &BigInt) -> KE {
        let mut k = KE::zero();
        k.num[0] = n.clone();
        k.den = d.clone();
        k.normalize();
        k
    }
    /// the generator t
    pub fn t() -> KE {
        let mut k = KE::zero();
        k.num[1] = BigInt::one();
        k
    }
    /// from a JSON list of ascending rational coefficient strings
    pub fn from_strs(v: &[String]) -> KE {
        assert!(v.len() <= DEG, "K element of degree >= 18");
        let rats: Vec<(BigInt, BigInt)> = v.iter().map(|s| parse_rat(s)).collect();
        let mut l = BigInt::one();
        for (_, d) in &rats {
            l = l.lcm(d);
        }
        let mut k = KE::zero();
        for (i, (n, d)) in rats.iter().enumerate() {
            k.num[i] = n * (&l / d);
        }
        k.den = l;
        k.normalize();
        k
    }
    pub fn normalize(&mut self) {
        if self.den.is_negative() {
            self.den = -self.den.clone();
            for x in self.num.iter_mut() {
                *x = -x.clone();
            }
        }
        let mut g = self.den.clone();
        for x in &self.num {
            if !x.is_zero() {
                g = g.gcd(x);
            }
        }
        if self.num.iter().all(|x| x.is_zero()) {
            self.den = BigInt::one();
            return;
        }
        if !g.is_one() {
            self.den = &self.den / &g;
            for x in self.num.iter_mut() {
                *x = &*x / &g;
            }
        }
    }
    pub fn is_zero(&self) -> bool {
        self.num.iter().all(|x| x.is_zero())
    }
    pub fn eq(&self, o: &KE) -> bool {
        // both normalized
        self.sub(o).is_zero()
    }
    pub fn add(&self, o: &KE) -> KE {
        let l = self.den.lcm(&o.den);
        let a = &l / &self.den;
        let b = &l / &o.den;
        let num = (0..DEG).map(|i| &self.num[i] * &a + &o.num[i] * &b).collect();
        let mut k = KE { num, den: l };
        k.normalize();
        k
    }
    pub fn neg(&self) -> KE {
        KE { num: self.num.iter().map(|x| -x).collect(), den: self.den.clone() }
    }
    pub fn sub(&self, o: &KE) -> KE {
        self.add(&o.neg())
    }
    pub fn mul(&self, o: &KE) -> KE {
        let mut c = vec![BigInt::zero(); 2 * DEG - 1];
        for i in 0..DEG {
            if self.num[i].is_zero() {
                continue;
            }
            for j in 0..DEG {
                if o.num[j].is_zero() {
                    continue;
                }
                c[i + j] += &self.num[i] * &o.num[j];
            }
        }
        // reduce modulo the monic P_t: t^18 = -sum_{i<18} PT_ASC[i] t^i
        for k in (DEG..(2 * DEG - 1)).rev() {
            if c[k].is_zero() {
                continue;
            }
            let a = c[k].clone();
            c[k] = BigInt::zero();
            for i in 0..DEG {
                if PT_ASC[i] != 0 {
                    c[k - DEG + i] -= &a * BigInt::from(PT_ASC[i]);
                }
            }
        }
        c.truncate(DEG);
        let mut k = KE { num: c, den: &self.den * &o.den };
        k.normalize();
        k
    }
    pub fn mul_rat(&self, n: &BigInt, d: &BigInt) -> KE {
        let mut k = KE { num: self.num.iter().map(|x| x * n).collect(), den: &self.den * d };
        k.normalize();
        k
    }
    pub fn half(&self) -> KE {
        self.mul_rat(&BigInt::one(), &BigInt::from(2))
    }
    /// canonical string (for exact signatures)
    pub fn key(&self) -> String {
        let mut s = String::new();
        for x in &self.num {
            s.push_str(&x.to_string());
            s.push(',');
        }
        s.push('/');
        s.push_str(&self.den.to_string());
        s
    }
    /// enclosure of the value at t0 (t0 in the interval tt)
    pub fn eval(&self, tt: &Iv) -> Iv {
        // Horner on the integer numerator, then divide by den
        let mut acc = Iv::from_int(&self.num[DEG - 1]);
        for i in (0..DEG - 1).rev() {
            acc = acc.mul(tt).add(&Iv::from_int(&self.num[i]));
        }
        acc.div_pos_int(&self.den)
    }
}

/// exact sign of P(t) at t = m / 2^e (integer polynomial, ascending coefficients)
pub fn sign_poly_at_dyadic(coef: &[BigInt], m: &BigInt, e: usize) -> i32 {
    // sum c_i m^i 2^{e (n-i)}, n = deg
    let n = coef.len() - 1;
    let mut acc = BigInt::zero();
    let mut mp = BigInt::one();
    for i in 0..=n {
        acc += &coef[i] * &mp << (e * (n - i));
        mp *= m;
    }
    if acc.is_positive() {
        1
    } else if acc.is_negative() {
        -1
    } else {
        0
    }
}
