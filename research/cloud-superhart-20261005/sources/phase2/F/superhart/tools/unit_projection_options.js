// Unabhängiger quadratischer Projektionsausschluss einer Quadratnormalen.
const {R,Z}=require('./poly_math.js'),old=require('./verify_axis_pair_normalform.js');
function maximum(coeff,lo,hi){const [c0,c1,c2]=coeff,xs=[lo,hi];if(c2.cmp(Z)<0){const x=new R(-c1.n*c2.d,2n*c1.d*c2.n);if(x.cmp(lo)>=0&&x.cmp(hi)<=0)xs.push(x)}let value=null,at=null;for(const x of xs){const v=c0.add(c1.mul(x)).add(c2.mul(x.mul(x)));if(value===null||v.cmp(value)>0||(v.cmp(value)===0&&x.cmp(at)>0)){value=v;at=x}}return {at:at.str(),upper:value.str()}}
function projectionProof(b,i,j,opt){const own=opt<4?i:j,other=opt<4?j:i,edge=opt%4,sigma=edge%2===0?1:-1,dx=[b[other][0][0].add(b[own][0][1].neg()),b[other][0][1].add(b[own][0][0].neg())],dy=[b[other][1][0].add(b[own][1][1].neg()),b[other][1][1].add(b[own][1][0].neg())],records=[];
 for(const x of dx)for(const y of dy){const coeff=edge<2?[x.mul(sigma).add(-1),y.mul(2*sigma),x.mul(-sigma).add(-1)]:[y.mul(sigma).add(-1),x.mul(-2*sigma),y.mul(-sigma).add(-1)];records.push({delta:[x.str(),y.str()],coefficients:coeff.map(c=>c.str()),...maximum(coeff,...b[own][2])})}
 if(records.every(r=>new R(r.upper).cmp(Z)<0))return {option:opt,kind:'unit_projection_quadratic',owner:own,parameter_interval:b[own][2].map(r=>r.str()),vertices:records};
}
function possible(d,i,j){const b=old.boxes(d),p=old.possible(d,i,j),oe=new Map(p.excluded.map(v=>[v.option,v])),allowed=[],excluded=[];for(let opt=0;opt<8;opt++){const r=projectionProof(b,i,j,opt);if(r)excluded.push(r);else if(oe.has(opt))excluded.push(oe.get(opt));else allowed.push(opt)}return {pair:[i,j],allowed,excluded}}
module.exports={possible,maximum};
