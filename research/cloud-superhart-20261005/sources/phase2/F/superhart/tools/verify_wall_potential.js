// Unabhängige BigInt-Rekonstruktion, ohne symbolischen Python-Ausdruck.
const fs=require('fs'),crypto=require('crypto'),{R,Z,ONE,add,mul,scale,C,V,terms,choose}=require('./poly_math.js');
function assert(x,m){if(!x)throw Error(m)}
function power(p,n){let q=C(1);while(n--)q=mul(q,p);return q}
function equal(a,b){assert(a.size===b.size&&[...a].every(([k,v])=>b.has(k)&&v.cmp(b.get(k))===0),'polynomial identity')}
function bernsteinLower(p,H){let m=0,n=0;for(const k of p.keys())for(const [i,e]of terms(k)){if(i===0)m=Math.max(m,e);else if(i===1)n=Math.max(n,e);else throw Error('variables')}
 let vals=[];for(let i=0;i<=m;i++)for(let j=0;j<=n;j++){let v=Z;for(const [key,c]of p){let ex=new Map(terms(key)),k=ex.get(0)||0,l=ex.get(1)||0;if(k<=i&&l<=j)v=v.add(c.mul(H.pow(k+l)).mul(new R(choose(i,k),choose(m,k))).mul(new R(choose(j,l),choose(n,l))))}vals.push(v)}return vals.reduce((a,b)=>a.cmp(b)<0?a:b)}
const path=process.argv[2],raw=fs.readFileSync(path),d=JSON.parse(raw),H=new R(d.half_angle_padding);
assert(d.type==='global_wall_interval_potential_v1'&&d.D==='4/5'&&H.str()==='20711/50000'&&d.whole_test_node_closed===false,'semantics');assert(H.pow(2).add(H.mul(2)).cmp(1)>0&&H.cmp(new R('6/13'))<0,'padding');
assert(JSON.stringify(d.potential_numerator_coefficients)===JSON.stringify(['5','-3','20','-13','5'])&&d.potential_denominator==='10*(1-t^4)'&&d.q_lower==='2/5','potential');
const a=V(0),b=V(1),da=add(C(1),power(a,2)),db=add(C(1),power(b,2)),Da=add(C(1),scale(power(a,4),-1)),Db=add(C(1),scale(power(b,4),-1)),ca=add(C(1),scale(power(a,2),-1)),cb=add(C(1),scale(power(b,2),-1)),sa=scale(a,2),sb=scale(b,2);
function N(t){return add(C(5),scale(t,-3),scale(power(t,2),20),scale(power(t,3),-13),scale(power(t,4),5))}
const hs=add(mul(da,db),mul(ca,cb),mul(sa,sb),mul(sa,cb),scale(mul(ca,sb),-1)),ns=add(mul(N(a),Db),mul(N(b),Da)),Y=add(scale(db,8),scale(cb,-5),scale(sb,-5));
assert(d.records.length===2,'records');
for(let owner=0;owner<2;owner++){
 let r=d.records[owner];assert(r.owner===owner,'owner');let P=new Map();for(const [i,j,k]of r.quotient_terms){assert(Number.isInteger(i)&&i>=0&&i<=3&&Number.isInteger(j)&&j>=0&&j<=3&&Number.isInteger(k),'terms');let key=[[0,i],[1,j]].filter(t=>t[1]).map(t=>t.join(':')).join(',');assert(!P.has(key),'duplicate');P.set(key,new R(k))}
 let [cx,sx]=owner===0?[ca,sa]:[cb,sb],rx=owner===0?mul(da,power(db,2)):mul(power(da,2),db),ry=owner===0?mul(da,db):power(da,2);
 let lhs=add(scale(mul(mul(mul(hs,da),db),mul(Da,Db)),5),scale(mul(mul(cx,ns),rx),-1),scale(mul(mul(mul(sx,Y),ry),mul(Da,Db)),-1)),rhs=mul(mul(add(a,scale(b,-1)),P),owner===0?mul(Da,power(db,2)):mul(power(da,2),Db));equal(lhs,rhs);
 let lo=bernsteinLower(P,H);assert(lo.cmp(0)>0&&lo.str()===r.bernstein_lower,'Bernstein positive');
}
let delta=add(C(13),scale(a,-30),scale(power(a,2),3)),dl=bernsteinLower(delta,H);assert(dl.cmp(0)>0&&dl.str()===d.delta_factor_lower,'q<=h');
const out={status:'PASS_EXACT_GLOBAL_WALL_POTENTIAL_ALGEBRA',sha256:crypto.createHash('sha256').update(raw).digest('hex'),whole_test_node_closed:false};fs.writeFileSync(path.replace('.json','_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
