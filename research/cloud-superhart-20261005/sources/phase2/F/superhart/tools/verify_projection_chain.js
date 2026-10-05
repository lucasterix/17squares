// Unabhängige rationale Prüfung: rohe Trennpolynome, Tensor-Bernstein,
// vollständige acht Richtungen und negative Kreis-Summe.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,ONE,HALF,add,scale,C,V,mul,terms,choose}=require('./poly_math.js');
function assert(x,m){if(!x)throw Error(m)}
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}
const ZV=[[1,0],[0,1],[1,1],[1,-1],[2,1],[2,-1],[1,2],[1,-2],[3,1],[3,-1],[1,3],[1,-3],[3,2],[3,-2],[2,3],[2,-3],[5,6],[5,-6],[6,5],[6,-5],[64,77],[64,-77],[77,64],[77,-64]],WV=[[0,1],[1,0],[1,-1],[1,1],...ZV.slice(4).map(([p,q])=>[-q,p])];
function linearProject(b,v){return [v.reduce((a,c,k)=>a.add(b[k][c<0?1:0].mul(c)),Z),v.reduce((a,c,k)=>a.add(b[k][c>=0?1:0].mul(c)),Z)];}
function wproject(b,k){return linearProject(b,WV[k]);}
function project(b,k){if(k>=4)return linearProject(b,ZV[k]);if(k<2)return b[k];if(k===2)return [b[0][0].add(b[1][0]),b[0][1].add(b[1][1])];return [b[0][0].add(b[1][1].neg()),b[0][1].add(b[1][0].neg())]}
function vec(i){let t=V(i),tt=mul(t,t);return {D:add(C(1),tt),U:[add(C(1),scale(tt,-1)),scale(t,2)],W:[scale(t,-2),add(C(1),scale(tt,-1))]}}
function basis(lo,hi,k,power,degree){let out=Z,delta=hi.add(lo.neg());for(let j=0;j<=Math.min(k,power);j++)out=out.add(lo.pow(power-j).mul(delta.pow(j)).mul(choose(power,j)).mul(new R(choose(k,j),choose(degree,j))));return out}
function extremes(p,axes,degrees=[2,2]){let lo=null,hi=null;for(let k=0;k<=degrees[0];k++)for(let l=0;l<=degrees[1];l++){let value=Z;for(let [key,c] of p){let v=c;for(let [i,n]of terms(key)){assert((i===0||i===1)&&n<=degrees[i],'polynomial degree');v=v.mul(basis(...axes[i],i===0?k:l,n,degrees[i]));}value=value.add(v);}lo=lo===null||value.cmp(lo)<0?value:lo;hi=hi===null||value.cmp(hi)>0?value:hi;}return [lo,hi]}
function checkPair(I,J,k,q,proof){
 let zi=project(I,k),zj=project(J,k);if(proof.kind==='box'){let b=zj[0].add(zi[1].neg());assert(q.cmp(b)<=0&&proof.lower===b.str(),'box lower');return;}
 assert(['eight_direction_projection','eight_direction_wall_projection','eight_direction_rational_wall_projection'].includes(proof.kind)&&proof.directions.length===8,'complete directions');if(['eight_direction_wall_projection','eight_direction_rational_wall_projection'].includes(proof.kind))assert(proof.T==='4675530093604551/1000000000000000','container');
 let wi=wproject(I,k),wj=wproject(J,k),end=[wj[0].add(wi[1].neg()),wj[1].add(wi[0].neg())];
 for(let option=0;option<8;option++){
  let rec=proof.directions[option];assert(rec.option===option&&Number.isInteger(rec.vertex)&&rec.vertex>=0&&rec.vertex<4,'direction/vertex');
  let owner=option<4?0:1,boxes=owner?[J,I]:[I,J],a=vec(0),b=vec(1),e=option%4,N=(e<2?a.U:a.W).map(p=>scale(p,e%2?-1:1)),sig=rec.vertex<2?-1:1,tau=rec.vertex%2?1:-1;
  let offset=C(0);for(let axis=0;axis<2;axis++)offset=add(offset,scale(mul(N[axis],add(scale(b.U[axis],sig),scale(b.W[axis],tau))),HALF));
  let H=add(scale(mul(a.D,b.D),HALF),scale(offset,-1)),axes=boxes.map(b=>b[2]);
  if(rec.kind==='rejected'){
   let t=boxes[0][2][0].add(boxes[0][2][1]).mul(HALF),normal=[ONE.add(t.pow(2).neg()),t.mul(2)];if(e>=2)normal=[normal[1].neg(),normal[0]];if(e%2)normal=normal.map(x=>x.neg());
   let P=scale(H,-1);for(let axis=0;axis<2;axis++){let pos=normal[axis].cmp(Z)>=0,delta=boxes[1][axis][pos?1:0].add(boxes[0][axis][pos?0:1].neg());P=add(P,scale(mul(N[axis],b.D),delta));}
   let upper=extremes(P,axes)[1];assert(upper.cmp(Z)<0&&upper.str()===rec.upper,'rejected direction');
  }else{
   assert(['projection','wall_projection'].includes(rec.kind),'direction kind');let eff=owner?-1:1,Nx=scale(N[0],eff),Ny=scale(N[1],eff),A,B;
   let [p,qv]=ZV[k],[r,sv]=WV[k],det=p*sv-qv*r;A=scale(add(scale(Nx,sv),scale(Ny,-r)),new R(1,det));B=scale(add(scale(Nx,-qv),scale(Ny,p)),new R(1,det));
   let minA=extremes(A,axes)[0];assert(minA.cmp(Z)>0&&minA.str()===rec.minimum_A,'positive projection coefficient');
   let residual=null;
   if(rec.kind==='wall_projection'){
    assert(['eight_direction_wall_projection','eight_direction_rational_wall_projection'].includes(proof.kind)&&typeof rec.positive_B==='boolean'&&rec.bound_modes.length===2&&rec.bound_modes.every(i=>i===0||i===1),'wall modes');let [minB,maxB]=extremes(B,axes);assert(minB.str()===rec.minimum_B&&maxB.str()===rec.maximum_B&&(rec.positive_B?minB.cmp(Z)>=0:maxB.cmp(Z)<=0),'B sign');
    let container=new R(proof.T);function wb(box,upper,mode){if(!mode)return [wproject(box,k)[upper?1:0],0];let [r,sv]=WV[k],weight=Math.abs(r)+Math.abs(sv);return upper?[container.mul(Math.max(r,0)+Math.max(sv,0)),-weight]:[container.mul(Math.min(r,0)+Math.min(sv,0)),weight];}
    let [mi,ki]=wb(I,!rec.positive_B,rec.bound_modes[0]),[mj,kj]=wb(J,rec.positive_B,rec.bound_modes[1]);let ho=scale(add(a.U[0],scale(a.U[1],boxes[0][2][0].cmp(Z)>=0?1:-1)),HALF),ha=scale(add(b.U[0],scale(b.U[1],boxes[1][2][0].cmp(Z)>=0?1:-1)),HALF);
    let dynamic=owner?add(scale(mul(b.D,ho),kj),scale(mul(a.D,ha),-ki)):add(scale(mul(a.D,ha),kj),scale(mul(b.D,ho),-ki));let W=add(scale(mul(a.D,b.D),mj.add(mi.neg())),dynamic);let P=add(mul(a.D,add(H,scale(mul(A,b.D),q.neg()))),scale(mul(B,W),-1));residual=extremes(P,axes,[4,2])[0];
   }else{for(let w of end){let P=add(H,scale(mul(A,b.D),q.neg()),scale(mul(B,b.D),w.neg())),v=extremes(P,axes)[0];residual=residual===null||v.cmp(residual)<0?v:residual;}}
   assert(residual.cmp(Z)>=0&&residual.str()===rec.minimum_residual,'projection residual');
  }
 }
}
function verify(source,rec){let boxes=source.pose_outer_bounds.map(b=>b.map(a=>a.map(v=>new R(v)))),k=rec.projection;assert(Number.isInteger(k)&&k>=0&&k<ZV.length&&rec.cycle.length>0,'projection/cycle');let seen=new Set(),total=Z;
 for(let index=0;index<rec.cycle.length;index++){let e=rec.cycle[index];assert([e.u,e.v].every(i=>Number.isInteger(i)&&i>=-1&&i<boxes.length)&&e.u!==e.v,'edge indices');assert(e.v===rec.cycle[(index+1)%rec.cycle.length].u,'cycle adjacency');for(let i of [e.u,e.v])if(i>=0){seen.add(i);let b=boxes[i];assert(b.length===3&&b.every(a=>a.length===2&&a[0].cmp(a[1])<=0)&&b[2].every(u=>u.abs().cmp(HALF)<0)&&(b[2][0].cmp(Z)>=0||b[2][1].cmp(Z)<=0),'pose bounds');}
  let cost=new R(e.cost);
  if(e.kind==='upper')assert(e.u===-1&&cost.cmp(project(boxes[e.v],k)[1])===0,'upper edge');
  else if(e.kind==='lower')assert(e.v===-1&&cost.cmp(project(boxes[e.u],k)[0].neg())===0,'lower edge');
  else{assert(e.kind==='pair'&&e.poses.length===2&&e.poses[0]===e.v&&e.poses[1]===e.u&&e.u>=0&&e.v>=0,'pair edge');let q=new R(e.scalar_lower);assert(cost.cmp(q.neg())===0,'edge cost');checkPair(boxes[e.v],boxes[e.u],k,q,e.proof);}
  total=total.add(cost);
 }
 assert([...seen].sort((a,b)=>a-b).join(',')===rec.poses.join(',')&&total.cmp(Z)<0&&total.str()===rec.total_cost,'negative exact cycle');
}
function verifyGroup(source,d){let seen=new Set(),outer=[];assert(d.groups.length>0,'groups');
 for(let g of d.groups){assert(g.poses.length>0&&new Set(g.poses).size===g.poses.length,'group members');let box=null;
  for(let i of g.poses){assert(Number.isInteger(i)&&i>=0&&i<source.pose_outer_bounds.length&&!seen.has(i),'disjoint groups');seen.add(i);let b=source.pose_outer_bounds[i].map(a=>a.map(v=>new R(v)));if(box===null)box=b;else box=box.map((a,k)=>[a[0].cmp(b[k][0])<=0?a[0]:b[k][0],a[1].cmp(b[k][1])>=0?a[1]:b[k][1]]);assert(source.pose_pieces[i].length>0,'nonempty pose');for(let part of source.pose_pieces[i])for(let k=0;k<3;k++){let lo=new R(part[k][0]),hi=new R(part[k][1]);assert(b[k][0].cmp(lo)<=0&&lo.cmp(hi)<=0&&hi.cmp(b[k][1])<=0,'whole pose pieces');}}
  assert(JSON.stringify(box.map(a=>a.map(v=>v.str())))===JSON.stringify(g.outer_bounds),'exact group hull');outer.push(g.outer_bounds);
 }
 verify({pose_outer_bounds:outer},d.chain);let combinations=1n;for(let i of d.chain.poses)combinations*=BigInt(d.groups[i].poses.length);assert(Number.isSafeInteger(d.forbidden_combinations)&&combinations===BigInt(d.forbidden_combinations),'group combinations');
}
if(require.main===module){let start=process.cpuUsage(),path=process.argv[2],d=JSON.parse(fs.readFileSync(path));assert(d.whole_test_node_closed===false&&sha(d.domains)===d.domains_sha256,'scope/domain binding');let source=JSON.parse(fs.readFileSync(d.domains)),status,chains;
 if(['rational_projection_chain_collection_v1','wall_height_projection_chain_collection_v1','rational_direction_projection_chain_collection_v1'].includes(d.type)){for(let rec of d.chains){let src=source;if(rec.source_input){assert(sha(rec.source_input)===rec.source_input_sha256,'input binding');let input=JSON.parse(fs.readFileSync(rec.source_input)),bounds=input.labels.map((v,i)=>[0,1,2].map(k=>{let c=new R(input.center[3*i+k]),r=new R(input.radii[3*i+k]);return [c.add(r.neg()).str(),c.add(r).str()]}));assert(JSON.stringify(bounds)===JSON.stringify(rec.input_outer_bounds),'outer input');src={pose_outer_bounds:bounds};}verify(src,rec);}status=d.type==='rational_projection_chain_collection_v1'?'PASS_EXACT_LOCAL_PROJECTION_CHAINS':d.type==='rational_direction_projection_chain_collection_v1'?'PASS_EXACT_LOCAL_RATIONAL_DIRECTION_CHAINS':'PASS_EXACT_LOCAL_WALL_HEIGHT_CHAINS';chains=d.chains.length;}
 else{assert(d.type==='grouped_projection_chain_v1','certificate type');verifyGroup(source,d);status='PASS_EXACT_GROUPED_PROJECTION_CHAIN';chains=1;}
 let cpu=process.cpuUsage(start),out={status,certificate_sha256:sha(path),chains,cpu_seconds:(cpu.user+cpu.system)/1e6,whole_test_node_closed:false};fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));}
module.exports={verify,verifyGroup,extremes,checkPair,ZV};
