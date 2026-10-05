// Unabhängige Rekonstruktion aus Quadrat-Vertexbedingungen und Wandzeilen.
// Die reduzierte Dreieckformel des Python-Erzeugers wird nicht übernommen.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,ONE,HALF,add,scale,C,V,mul,terms,choose}=require('./poly_math.js');
function assert(x,m){if(!x)throw Error(m)}
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}
function max(a,b){return a.cmp(b)>=0?a:b}
const T=new R('4675530093604551/1000000000000000');
function transform(b,w,reflect){let [x,y,u]=b,z;
 if(w===0)z=[x,y,u];else if(w===1)z=[y,[T.add(x[1].neg()),T.add(x[0].neg())],u];else if(w===2)z=[[T.add(x[1].neg()),T.add(x[0].neg())],[T.add(y[1].neg()),T.add(y[0].neg())],u];else z=[[T.add(y[1].neg()),T.add(y[0].neg())],x,u];
 return reflect?[[T.add(z[0][1].neg()),T.add(z[0][0].neg())],z[1],[u[1].neg(),u[0].neg()]]:z;
}
function vec(i){let u=V(3*i+2),uu=mul(u,u),D=add(C(1),uu),U=[add(C(1),scale(uu,-1)),scale(u,2)],W=[scale(u,-2),add(C(1),scale(uu,-1))];return {D,U,W}}
function pair(i,j,o,vertex){let owner=o<4?i:j,other=o<4?j:i,e=o%4,a=vec(owner),b=vec(other),N=(e<2?a.U:a.W).map(p=>scale(p,e%2?-1:1)),p=scale(mul(a.D,b.D),new R(-1,2));let sig=vertex<2?-1:1,tau=vertex%2?1:-1;
 for(let k=0;k<2;k++)p=add(p,mul(mul(N[k],add(V(3*other+k),scale(V(3*owner+k),-1))),b.D),scale(mul(N[k],add(scale(b.U[k],sig),scale(b.W[k],tau))),HALF));return p;
}
function subst(p,values){let out=new Map();for(let [key,v]of p){let rest=[];for(let [i,n]of terms(key)){if(values.has(i))v=v.mul(values.get(i).pow(n));else rest.push([i,n]);}let k=rest.map(a=>a.join(':')).join(',');out.set(k,(out.get(k)||Z).add(v));}return out}
function matrix(lo,hi,d){let delta=hi.add(lo.neg());return Array.from({length:d+1},(_,k)=>Array.from({length:d+1},(_,power)=>{let v=Z;for(let j=0;j<=Math.min(k,power);j++)v=v.add(lo.pow(power-j).mul(delta.pow(j)).mul(choose(power,j)).mul(new R(choose(k,j),choose(d,j))));return v;}));}
function bernsteinUpper(p,axes){let matrices=axes.map(([i,lo,hi,d])=>matrix(lo,hi,d)),ids=new Map(axes.map(([i],a)=>[i,a])),coeffs=Array.from(p,([key,v])=>[terms(key),v]),upper=null;
 function visit(k,indices){if(k<axes.length){for(let z=0;z<=axes[k][3];z++)visit(k+1,[...indices,z]);return;}let v=Z;for(let [mon,c]of coeffs){let z=c;for(let [i,n]of mon){assert(ids.has(i),'unexpected variable');let a=ids.get(i);assert(n<=axes[a][3],'degree');z=z.mul(matrices[a][indices[a]][n]);}v=v.add(z);}upper=upper===null?v:max(upper,v);}
 visit(0,[]);return upper;
}
function forced(A,Q,option,records){let expected=Array.from({length:8},(_,i)=>i).filter(i=>i!==option);assert(records.length===7&&records.every((r,i)=>r.option===expected[i]),'complete rejected directions');
 for(let r of records){let o=r.option,owner=o<4?0:1,other=1-owner,e=o%4,boxes=[A,Q],angle=boxes[owner][2][0].add(boxes[owner][2][1]).mul(HALF),s=angle.mul(2),c=ONE.add(angle.pow(2).neg()),N=e<2?[c,s]:[s.neg(),c];if(e%2)N=N.map(x=>x.neg());let values=new Map();for(let k=0;k<2;k++){let pos=N[k].cmp(Z)>=0;values.set(3*owner+k,boxes[owner][k][pos?0:1]);values.set(3*other+k,boxes[other][k][pos?1:0]);}assert(Number.isInteger(r.vertex)&&r.vertex>=0&&r.vertex<4,'vertex');let p=subst(pair(0,1,o,r.vertex),values),up=bernsteinUpper(p,[[2,...A[2],2],[5,...Q[2],2]]);assert(up.cmp(Z)<0&&up.str()===r.upper,'direction bound');}
}
function triangle(A,B,Q,vertices,boxLower){let [va,vb]=vertices;assert(vertices.length===2&&vertices.every(v=>Number.isInteger(v)&&v>=0&&v<4),'vertices');assert(Q[2][0].cmp(Z)>=0&&Q[2][1].cmp(HALF)<0,'positive R angle');
 let a=vec(0),b=vec(1),r=vec(2),sr=r.U[1],cr=r.U[0],signA=A[2][1].cmp(Z)<=0?-1:1,signB=B[2][1].cmp(Z)<=0?-1:1;
 let HA=scale(add(a.U[0],scale(a.U[1],signA)),HALF),HB=scale(add(b.U[0],scale(b.U[1],signB)),HALF),WA=add(mul(V(1),a.D),scale(HA,-1)),WB=add(mul(V(4),b.D),scale(HB,-1));
 if(boxLower){WA=mul(add(V(1),C(A[1][0].neg())),a.D);WB=mul(add(V(4),C(B[1][0].neg())),b.D);}
 let K=add(mul(mul(sr,b.D),pair(0,2,5,3-va)),mul(mul(cr,a.D),pair(1,2,7,3-vb)),mul(mul(mul(sr,sr),b.D),WA),mul(mul(mul(cr,cr),a.D),WB));
 assert(Array.from(K.keys()).every(k=>terms(k).every(([i,n])=>[0,2,3,5,7,8].includes(i))),'position cancellation');
 let p=subst(K,new Map([[0,A[0][0]],[3,B[0][1]],[7,Q[1][1]]]));return bernsteinUpper(p,[[8,...Q[2],4],[2,...A[2],2],[5,...B[2],2]]);
}
const start=process.cpuUsage(),path=process.argv[2],d=JSON.parse(fs.readFileSync(path));assert(d.type==='wall_triangle_pose_conflicts_exact_v1'&&d.whole_test_node_closed===false&&sha(d.domains)===d.domains_sha256,'certificate scope/binding');let source=JSON.parse(fs.readFileSync(d.domains)),boxes=source.pose_outer_bounds.map(b=>b.map(a=>a.map(x=>new R(x)))),seen=new Set(),worst=null;
for(let rec of d.triples){assert(rec.poses.length===3&&new Set(rec.poses).size===3&&rec.poses.every(i=>Number.isInteger(i)&&i>=0&&i<boxes.length),'poses');let key=[...rec.poses].sort((a,b)=>a-b).join(',');assert(!seen.has(key),'duplicate triple');seen.add(key);assert(Number.isInteger(rec.wall)&&rec.wall>=0&&rec.wall<4&&typeof rec.reflect==='boolean'&&(rec.box_lower===undefined||typeof rec.box_lower==='boolean'),'transform');let [A,B,Q]=rec.poses.map(i=>transform(boxes[i],rec.wall,rec.reflect));assert([A,B,Q].every(b=>b.every(a=>a[0].cmp(a[1])<=0)&&b[2].every(x=>x.abs().cmp(ONE)<0)&&(b[2][0].cmp(Z)>=0||b[2][1].cmp(Z)<=0)),'box/angle');forced(A,Q,5,rec.forced_A);forced(B,Q,7,rec.forced_B);let upper=triangle(A,B,Q,rec.vertices,rec.box_lower===true);assert(upper.cmp(Z)<0&&upper.str()===rec.upper,'triangle bound');worst=worst===null?upper:max(worst,upper);}
let cpu=process.cpuUsage(start),out={status:'PASS_EXACT_WALL_TRIANGLE_CONFLICTS',certificate_sha256:sha(path),triples:seen.size,largest_upper:worst&&worst.str(),cpu_seconds:(cpu.user+cpu.system)/1e6,whole_test_node_closed:false};fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
