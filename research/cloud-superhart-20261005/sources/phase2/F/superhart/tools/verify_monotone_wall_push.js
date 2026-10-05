// Unabhängiger rationaler Replay der Wandverschiebung.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,ONE,HALF,add,scale,C,V,mul,shift,interval,Jet,pairRows}=require('./poly_math.js');
function assert(b,s){if(!b)throw Error(s)}
const sub=(a,b)=>a.add(b.neg()),div=(a,b)=>a.mul(new R(b.d,b.n));
const min=(a,b)=>a.cmp(b)<=0?a:b,max=(a,b)=>a.cmp(b)>=0?a:b;
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}
function boxes(d){return d.labels.map((_,i)=>[0,1,2].map(k=>{let c=new R(d.center[3*i+k]),r=new R(d.radii[3*i+k]);assert(r.cmp(Z)>=0,'radius');return [sub(c,r),c.add(r)]}))}
function height(b){return min(HALF.add(max(b[2][0].abs(),b[2][1].abs())),new R(71,100))}
function derivativeLower(b,p,axis,sign){
 let t=V(0),q=V(1),tt=mul(t,t),qq=mul(q,q),num;
 if(axis===0)num=scale(mul(add(q,scale(t,-1)),add(C(1),mul(t,q))),2);
 else num=scale(add(mul(add(C(1),scale(tt,-1)),add(C(1),scale(qq,-1))),scale(mul(t,q),4)),-1);
 let center=[b[0].add(b[1]).mul(HALF),p[0].add(p[1]).mul(HALF)],r=[sub(b[1],b[0]).mul(HALF),sub(p[1],p[0]).mul(HALF)];
 return interval(shift(scale(num,sign),center),r)[0];
}
function construct(d,A,Buddy,T){
 let n=d.labels.length;assert(JSON.stringify(d.labels)===JSON.stringify(Array.from({length:n},(_,i)=>i))&&!(d.wall_contacts||[]).length&&!(d.orders||[]).length,'free source');
 assert(Number.isInteger(A)&&Number.isInteger(Buddy)&&A>=0&&A<n&&Buddy>=0&&Buddy<n&&A!==Buddy,'moving/companion square');
 let b=boxes(d);assert(b.every(v=>v[2][0].cmp(HALF.neg())>=0&&v[2][1].cmp(HALF)<=0),'angle domains');
 for(let i of [A,Buddy])assert(b[i][2][0].cmp(new R(-1,100))>=0&&b[i][2][1].cmp(new R(1,100))<=0,'low angles');
 let e=[...b[A][2],...b[Buddy][2]].map(v=>v.abs()).reduce(max),upper=HALF.add(b[A][2].map(v=>v.abs()).reduce(max));assert(upper.cmp(T.mul(HALF))<0,'top wall');
 let phi=[max(b[A][2][0],b[Buddy][2][0]),max(b[A][2][1],b[Buddy][2][1])];
 let shiftBound=div(max(Z,sub(b[A][1][1],HALF)).mul(2).mul(e),sub(ONE,e.pow(2))),tube=b[A].map(v=>v.slice());
 tube[0]=[sub(b[A][0][0],shiftBound),b[A][0][1].add(shiftBound)];tube[1]=[HALF,b[A][1][1]];
 assert(tube[1][0].cmp(tube[1][1])<=0&&tube[0][0].cmp(upper)>=0&&tube[0][1].cmp(sub(T,upper))<=0,'walls after movement');
 let c=d.center.map(x=>new R(x)),r=d.radii.map(x=>new R(x)),records=[];
 for(let B=0;B<n;B++){
  if(B===A)continue;let gaps=[],hsum=height(tube).add(height(b[B]));
  for(let axis of [0,1]){gaps.push([sub(sub(b[B][axis][0],tube[axis][1]),hsum),axis,1]);gaps.push([sub(sub(tube[axis][0],b[B][axis][1]),hsum),axis,-1])}
  gaps.sort((x,y)=>x[0].cmp(y[0])||x[1]-y[1]||x[2]-y[2]);let [gap,axis,direction]=gaps[gaps.length-1];
  if(gap.cmp(Z)>=0){records.push({square:B,kind:'universal_axis_separation',axis,direction,gap:gap.str()});continue}
  let i=Math.min(A,B),j=Math.max(A,B),allowed=[],excluded=[],monotone=[];
  for(let option=0;option<8;option++){
   let js=pairRows(i,j,option).map(p=>new Jet(p,c,r)),v=js.findIndex(row=>row.upper(r).cmp(Z)<0);
   if(v>=0){excluded.push({option,vertex:v,upper:js[v].upper(r).str()});continue}
   allowed.push(option);let owner=option<4?i:j,edge=option%4,axis=edge<2?0:1,sign=edge%2?-1:1,movingSign=owner===A?-sign:sign;
   if(B===Buddy){assert(axis===0&&movingSign===1,'companion horizontal separating axes');monotone.push({option,kind:'max_angle_sine_nonnegative'})}
   else{let low=derivativeLower(b[owner][2],phi,axis,movingSign);assert(low.cmp(Z)>=0,'nonmonotone possible axis');monotone.push({option,kind:'derivative_numerator_nonnegative',lower:low.str()})}
  }
  assert(allowed.length,'empty original pair');records.push({square:B,kind:'all_possible_axes_monotone',pair:[i,j],allowed,excluded,monotone});
 }
 let inner=b.map(v=>v.map(axis=>axis.slice()));inner[A][0]=tube[0];inner[A][1]=[HALF,upper];
 return {shift_bound:shiftBound.str(),phi_bounds:phi.map(v=>v.str()),tube:tube.map(axis=>axis.map(v=>v.str())),pairs:records,inner_center:inner.flatMap(v=>v.map(a=>a[0].add(a[1]).mul(HALF).str())),inner_radii:inner.flatMap(v=>v.map(a=>sub(a[1],a[0]).mul(HALF).str()))};
}
let path=process.argv[2],d=JSON.parse(fs.readFileSync(path)),T=new R('4675530093604551/1000000000000000');
assert(d.type==='monotone_wall_push_v1'&&new R(d.T).cmp(T)===0&&sha(d.input)===d.input_sha256,'wall push binding');
let src=JSON.parse(fs.readFileSync(d.input));assert(src.type==='geometric_local_poly_input_v1'&&JSON.stringify(src.labels)===JSON.stringify(d.labels)&&JSON.stringify(src.center)===JSON.stringify(d.center)&&JSON.stringify(src.radii)===JSON.stringify(d.radii),'physical source');
let proof=construct(src,d.target,d.companion,T);assert(JSON.stringify(proof)===JSON.stringify(d.proof),'full movement proof reconstruction');
let out={status:'PASS_EXACT_NECESSARY_WALL_PUSH',certificate_sha256:sha(path),n:d.labels.length,target:d.target,companion:d.companion,chart_closed:false,full_test_node_closed:false};
fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out));
