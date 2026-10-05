// Unabhängige BigInt-Obergrenze; erhält nur frisch rekonstruierte Polynome.
const {R,Z,ONE}=require('./poly_math.js');
function assert(x,m){if(!x)throw Error(m)}
const div=(a,b)=>a.mul(new R(b.d,b.n)),min=(a,b)=>a.cmp(b)<=0?a:b,max=(a,b)=>a.cmp(b)>=0?a:b;
const terms=k=>k===''?[]:k.split(',').map(x=>x.split(':').map(Number));
function axisMax(a,b,r){if(b.cmp(Z)<0){let x=div(a.neg(),b.mul(2));if(x.cmp(r.neg())>=0&&x.cmp(r)<=0)return div(a.pow(2).neg(),b.mul(4))}return b.mul(r.pow(2)).add(a.abs().mul(r))}
function upper(polynomials,weights,radii){
 assert(polynomials.length===weights.length,'multiplier count');
 let r=radii.map(x=>new R(x)),p=new Map();assert(r.every(x=>x.cmp(Z)>=0),'negative radius');
 for(let j=0;j<polynomials.length;j++){let w=new R(weights[j]);assert(w.cmp(Z)>=0,'negative multiplier');for(let [k,value] of polynomials[j])p.set(k,(p.get(k)||Z).add(new R(value).mul(w)))}
 let constant=p.get('')||Z,a=new Map(),b=new Map(),rest=[],cross=[];
 for(let [key,value] of p){if(!key||value.cmp(Z)===0)continue;let t=terms(key);assert(t.every(([i,n])=>Number.isInteger(i)&&i>=0&&i<r.length&&Number.isInteger(n)&&n>0),'monomial');
  if(t.length===1&&t[0][1]===1)a.set(t[0][0],value);
  else if(t.length===1&&t[0][1]===2)b.set(t[0][0],value);
  else if(t.length===2&&t.every(([i,n])=>n===1))cross.push([t[0][0],t[1][0],value]);
  else rest.push([t,value]);
 }
 for(let [i,j,v] of cross){if(r[i].cmp(Z)===0||r[j].cmp(Z)===0)continue;b.set(i,(b.get(i)||Z).add(div(v.abs().mul(r[j]),r[i].mul(2))));b.set(j,(b.get(j)||Z).add(div(v.abs().mul(r[i]),r[j].mul(2))))}
 let bound=constant;for(let i of new Set([...a.keys(),...b.keys()]))bound=bound.add(axisMax(a.get(i)||Z,b.get(i)||Z,r[i]));
 for(let [t,value] of rest){let low=ONE,high=ONE;for(let [i,n] of t){let v=r[i].pow(n),lo=n%2?v.neg():Z,ends=[low.mul(lo),low.mul(v),high.mul(lo),high.mul(v)];low=ends.reduce(min);high=ends.reduce(max)}bound=bound.add(max(value.mul(low),value.mul(high)))}
 return bound;
}
module.exports={upper,axisMax};
