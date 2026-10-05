// Unabhängige rationale Rekonstruktion der gedrehten Geometrie.
module.exports.make=function(api){
 const {R,Z,ONE,HALF,add,scale,C,V,mul,vectors}=api;
 function assert(b,s){if(!b)throw Error(s)}
 const sub=(a,b)=>a.add(b.neg()),div=(a,b)=>a.mul(new R(b.d,b.n));
 const min=(a,b)=>a.cmp(b)<=0?a:b,max=(a,b)=>a.cmp(b)>=0?a:b;
 function parameters(rec,n){
  assert(Object.keys(rec).sort().join(',')==='p,physical_center,physical_radii,quarterturns,type'&&rec.type==='rational_coordinate_rotation_v1','rotation schema');
  let p=new R(rec.p);assert(p.cmp(Z)>0&&p.cmp(HALF)<0,'rotation angle');
  let c=rec.physical_center.map(x=>new R(x)),r=rec.physical_radii.map(x=>new R(x));
  assert(c.length===3*n&&r.length===3*n&&r.every(x=>x.cmp(Z)>=0)&&rec.quarterturns.length===n,'physical dimensions');
  let den=ONE.add(p.pow(2)),cp=div(sub(ONE,p.pow(2)),den),sp=div(p.mul(2),den);
  return {p,c,r,cp,sp};
 }
 function reconstruct(rec,n,T){
  let {p,c,r,cp,sp}=parameters(rec,n),center=[],radii=[];
  for(let i=0;i<n;i++){
   let q=rec.quarterturns[i];assert(Number.isInteger(q)&&(q===0||q===1),'representation quarterturn');
   let b=[0,1,2].map(k=>[sub(c[3*i+k],r[3*i+k]),c[3*i+k].add(r[3*i+k])]);
   assert(b[2][0].cmp(HALF.neg())>=0&&b[2][1].cmp(HALF)<=0,'physical angle domain');
   let pts=[];for(let xx of b[0])for(let yy of b[1]){let x=sub(xx,T.mul(HALF)),y=sub(yy,T.mul(HALF));pts.push([cp.mul(x).add(sp.mul(y)),sp.neg().mul(x).add(cp.mul(y))])}
   function tilt(t){let a=q?t.add(ONE):t,b=q?sub(ONE,t):ONE,den=b.add(p.mul(a));assert(b.cmp(Z)>0&&den.cmp(Z)>0,'positive Mobius denominator');return div(sub(a,p.mul(b)),den)}
   let a=tilt(b[2][0]),z=tilt(b[2][1]);assert(a.cmp(HALF.neg())>=0&&a.cmp(z)<=0&&z.cmp(HALF)<=0,'local angle domain');
   let out=[0,1].map(k=>[pts.map(v=>v[k]).reduce(min),pts.map(v=>v[k]).reduce(max)]).concat([[a,z]]);
   for(let [lo,hi]of out){center.push(lo.add(hi).mul(HALF));radii.push(sub(hi,lo).mul(HALF))}
  }
  return {center,radii};
 }
 function context(i,rec,T){
  let n=rec.quarterturns.length,{cp,sp,c,r}=parameters(rec,n),X=V(3*i),Y=V(3*i+1);
  let coords=[add(C(T.mul(HALF)),scale(X,cp),scale(Y,sp.neg())),add(C(T.mul(HALF)),scale(X,sp),scale(Y,cp))];
  let [d,u,v]=vectors(i),U=[add(scale(u[0],cp),scale(u[1],sp.neg())),add(scale(u[0],sp),scale(u[1],cp))],W=[add(scale(v[0],cp),scale(v[1],sp.neg())),add(scale(v[0],sp),scale(v[1],cp))],out=[];
  for(let s of [-1,1])for(let t of [-1,1])for(let axis of [0,1]){let corner=scale(add(scale(U[axis],s),scale(W[axis],t)),HALF);out.push(add(mul(coords[axis],d),corner),add(mul(add(C(T),scale(coords[axis],-1)),d),scale(corner,-1)))}
  for(let axis of [0,1]){let j=3*i+axis;out.push(add(coords[axis],C(sub(r[j],c[j]))),add(C(c[j].add(r[j])),scale(coords[axis],-1)))}
  return out;
 }
 return {reconstruct,context};
};
