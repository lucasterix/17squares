// Unabhängiger BigInt/Fraction-Prüfer für rationale lokale Quadratkarten.
// Keine Python-Polynome, Ableitungen oder Suchentscheidungen werden eingelesen.
const fs=require('fs'),crypto=require('crypto');
function assert(ok,m){if(!ok)throw Error(m)}
function gcd(a,b){a=a<0n?-a:a;b=b<0n?-b:b;while(b){let c=a%b;a=b;b=c}return a}
class R{
 constructor(a,b=1n){if(a instanceof R){this.n=a.n;this.d=a.d;return}if(typeof a==='string'&&a.includes('/')){let x=a.split('/');a=x[0];b=BigInt(x[1])}a=BigInt(a);b=BigInt(b);assert(b!==0n,'zero denominator');if(b<0n){a=-a;b=-b}let g=gcd(a,b);this.n=a/g;this.d=b/g}
 add(x){x=new R(x);return new R(this.n*x.d+x.n*this.d,this.d*x.d)}
 mul(x){x=new R(x);return new R(this.n*x.n,this.d*x.d)}
 neg(){return new R(-this.n,this.d)}
 abs(){return new R(this.n<0n?-this.n:this.n,this.d)}
 cmp(x){x=new R(x);let a=this.n*x.d-x.n*this.d;return a<0n?-1:a>0n?1:0}
 pow(k){return new R(this.n**BigInt(k),this.d**BigInt(k))}
 str(){return this.d===1n?String(this.n):`${this.n}/${this.d}`}
}
const Z=new R(0),ONE=new R(1),HALF=new R(1,2),NEG_HALF=new R(-1,2);
function min(a,b){return a.cmp(b)<=0?a:b}function max(a,b){return a.cmp(b)>=0?a:b}
function terms(k){return k===''?[]:k.split(',').map(t=>t.split(':').map(Number))}
function key(terms){return terms.sort((a,b)=>a[0]-b[0]).map(a=>a.join(':')).join(',')}
function clean(p){for(const [k,v] of p)if(v.n===0n)p.delete(k);return p}
function add(...ps){let p=new Map();for(const q of ps)for(const [k,v]of q)p.set(k,(p.get(k)||Z).add(v));return clean(p)}
function scale(p,s){return clean(new Map(Array.from(p,([k,v])=>[k,v.mul(s)])))}
function C(v){v=new R(v);return v.n?new Map([['',v]]):new Map()}
function V(i){return new Map([[`${i}:1`,ONE]])}
function mul(p,q){let out=new Map();for(const [ka,a]of p)for(const [kb,b]of q){let m=new Map(terms(ka));for(const [i,n]of terms(kb))m.set(i,(m.get(i)||0)+n);let k=key(Array.from(m));out.set(k,(out.get(k)||Z).add(a.mul(b)))}return clean(out)}
function derivative(p,i){let out=new Map();for(const [k,v]of p){let m=new Map(terms(k)),n=m.get(i)||0;if(!n)continue;if(n===1)m.delete(i);else m.set(i,n-1);let q=key(Array.from(m));out.set(q,(out.get(q)||Z).add(v.mul(n)))}return clean(out)}
function choose(n,k){let r=1;for(let i=1;i<=k;i++)r=r*(n-i+1)/i;return r}
function shift(p,c){let out=new Map();for(const [k,v]of p){let part=C(v);for(const [i,n]of terms(k)){let factor=new Map();for(let j=0;j<=n;j++)factor.set(j?`${i}:${j}`:'',c[i].pow(n-j).mul(choose(n,j)));part=mul(part,factor)}out=add(out,part)}return out}
function interval(p,r){let low=Z,high=Z;for(const [k,v]of p){let a=ONE,b=ONE;for(const [i,n]of terms(k)){let rb=r[i].pow(n),rl=n%2?rb.neg():Z;let x=[a.mul(rl),a.mul(rb),b.mul(rl),b.mul(rb)];a=x.reduce(min);b=x.reduce(max)}let x=v.mul(a),y=v.mul(b);low=low.add(min(x,y));high=high.add(max(x,y))}return [low,high]}
function vectors(i){let t=V(3*i+2),tt=mul(t,t),d=add(C(1),tt),u=[add(C(1),scale(tt,-1)),scale(t,2)],v=[scale(t,-2),add(C(1),scale(tt,-1))];return [d,u,v]}
function wallRows(i,T){let [d,u,v]=vectors(i),out=[];for(const sigma of [-1,1])for(const tau of [-1,1])for(const axis of [0,1]){let corner=scale(add(scale(u[axis],sigma),scale(v[axis],tau)),HALF),x=V(3*i+axis);out.push(add(mul(x,d),corner));out.push(add(mul(add(C(T),scale(x,-1)),d),scale(corner,-1)));}return out}
function pairRows(i,j,option){let owner=option<4?i:j,other=option<4?j:i,edge=option%4;let [di,ui,vi]=vectors(owner),[dj,uj,vj]=vectors(other),n=edge<2?ui:vi;n=n.map(p=>scale(p,edge%2?-1:1));let base=scale(mul(di,dj),NEG_HALF);for(let k=0;k<2;k++)base=add(base,mul(mul(n[k],add(V(3*other+k),scale(V(3*owner+k),-1))),dj));let out=[];for(const s of [-1,1])for(const t of [-1,1]){let offset=C(0);for(let k=0;k<2;k++)offset=add(offset,scale(mul(n[k],add(scale(uj[k],s),scale(vj[k],t))),HALF));out.push(add(base,offset))}return out}
class Jet{
 constructor(p,c,r){this.p=shift(p,c);this.c=this.p.get('')||Z;let ids=Array.from(new Set(Array.from(this.p.keys()).flatMap(k=>terms(k).map(a=>a[0])))).sort((a,b)=>a-b);this.a=new Map();for(const i of ids){let a=this.p.get(`${i}:1`)||Z;if(a.n)this.a.set(i,a)}this.h=[];for(let q=0;q<ids.length;q++){let i=ids[q],dp=derivative(this.p,i);for(const j of ids.slice(q)){let dd=derivative(dp,j);if(!dd.size)continue;let [lo,hi]=interval(dd,r),h=i===j?max(Z,hi):max(lo.abs(),hi.abs());if(h.n)this.h.push([i,j,h])}}}
 error(r){let e=Z;for(const [i,j,h]of this.h)e=e.add(h.mul(r[i]).mul(r[j]).mul(i===j?HALF:ONE));return e}
 upper(r){let a=this.c.add(this.error(r));for(const [i,x]of this.a)a=a.add(x.abs().mul(r[i]));return a}
}
function combo(jets,weights,r,target=null){assert(weights.length===jets.length,'weight count');let c=Z,a=new Map();for(let j=0;j<jets.length;j++){let w=new R(weights[j]);assert(w.cmp(Z)>=0,'negative multiplier');if(!w.n)continue;let row=jets[j];c=c.add(w.mul(row.c.add(row.error(r))));for(const [i,x]of row.a)a.set(i,(a.get(i)||Z).add(w.mul(x)))}if(target){let extra=target instanceof Map?target:new Map([target]);for(const [i,s]of extra)a.set(i,(a.get(i)||Z).add(s))}for(const [i,x]of a)c=c.add(x.abs().mul(r[i]));return c}

module.exports={R,Z,ONE,HALF,add,scale,C,V,mul,terms,choose,shift,interval,derivative,Jet,combo,vectors,pairRows};
