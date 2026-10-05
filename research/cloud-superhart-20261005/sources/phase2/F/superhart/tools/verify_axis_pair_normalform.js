// Unabhängiger rationaler Prüfer der gemeinsamen Achsen-Paarersetzung.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,HALF,Jet,pairRows}=require('./poly_math.js'),constants=require('./verify_axis_pair_constants.js');
function assert(b,s){if(!b)throw Error(s)}
const sub=(a,b)=>a.add(b.neg()),max=(a,b)=>a.cmp(b)>=0?a:b,min=(a,b)=>a.cmp(b)<=0?a:b;
const T=new R('4675530093604551/1000000000000000');
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}
function boxes(d){return d.labels.map((_,i)=>[0,1,2].map(k=>{let c=new R(d.center[3*i+k]),r=new R(d.radii[3*i+k]);assert(r.cmp(Z)>=0,'radius');return [sub(c,r),c.add(r)]}))}
function height(b){return min(HALF.add(max(b[2][0].abs(),b[2][1].abs())),new R(71,100))}
function possible(d,i,j){
 const c=d.center.map(x=>new R(x)),r=d.radii.map(x=>new R(x)),allowed=[],excluded=[];
 for(let option=0;option<8;option++){let jets=pairRows(i,j,option).map(p=>new Jet(p,c,r)),vertex=jets.findIndex(j=>j.upper(r).cmp(Z)<0);if(vertex<0)allowed.push(option);else excluded.push({option,vertex,upper:jets[vertex].upper(r).str()})}
 return {pair:[i,j],allowed,excluded};
}
function universal(b,point){
 const h=height(b).add(HALF),gaps=[];for(let axis of [0,1]){gaps.push([sub(sub(b[axis][0],point[axis]),h),axis,1]);gaps.push([sub(sub(point[axis],b[axis][1]),h),axis,-1])}
 gaps.sort((x,y)=>x[0].cmp(y[0])||x[1]-y[1]||x[2]-y[2]);const [gap,axis,direction]=gaps[gaps.length-1];if(gap.cmp(Z)>=0)return {kind:'universal_axis_separation',axis,direction,gap:gap.str()};
}
function construct(d,A,C,positiveBlock=false,signed=false,wide=false){
 const e=wide?new R(17,100):new R(1,100),cymax=wide?new R(4,5):new R(3,5);assert(!wide||signed,'wide signed version');
 const n=d.labels.length;assert(d.type==='geometric_local_poly_input_v1'&&JSON.stringify(d.labels)===JSON.stringify(Array.from({length:n},(_,i)=>i)),'free input labels');
 assert(!(d.orders||[]).length&&!(d.wall_contacts||[]).length&&!(d.class_angle_caps||[]).length,'free input hypotheses');
 assert(d.center.length===3*n&&d.radii.length===3*n&&Number.isInteger(A)&&Number.isInteger(C)&&0<=C&&C<A&&A<n,'input dimensions');
 const b=boxes(d);assert(b.every(v=>v[2][0].cmp(HALF.neg())>=0&&v[2][1].cmp(HALF)<=0),'angle domains');
 for(const i of [A,C])assert(b[i][2][0].cmp(signed?e.neg():Z)>=0&&b[i][2][1].cmp(e)<=0,'small angles');if(signed)assert(b[C][1][1].cmp(cymax)<=0,'corner height');
 const ac=possible(d,C,A);assert(ac.allowed.length&&ac.allowed.every(o=>o===0||o===5),'horizontal pair order');
 const records=[];for(let B=0;B<n;B++){
  if(B===A||B===C)continue;const rc=universal(b[B],[HALF,HALF]);assert(rc,'corner replacement universal gap');let ra=universal(b[B],[new R(3,2),HALF]);
  if(!ra){let normal='v';if(positiveBlock&&b[B][2][0].cmp(new R(1,4))>=0&&b[B][2][1].cmp(HALF)<=0)normal='u';else assert(b[B][2][0].cmp(HALF.neg())>=0&&b[B][2][1].cmp(signed?new R(-1,4):Z)<=0,'block normal cone');const i=Math.min(A,B),j=Math.max(A,B),ab=possible(d,i,j),opt=normal==='v'?(B>A?7:3):(B>A?5:1);assert(ab.allowed.length===1&&ab.allowed[0]===opt,'only -normal_B separating axis');ra={kind:'support_dominance',normal_square:B,normal,cone:signed?'wx>0,wx/2<=wy<=2wx':'wx>=0,wy>=wx/2',pair_proof:ab}}
  records.push({square:B,corner:rc,wall_neighbor:ra});
 }
 const inner=b.map(v=>v.map(a=>a.slice()));inner[C]=[[HALF,HALF],[HALF,HALF],[Z,Z]];inner[A]=[[new R(3,2),new R(3,2)],[HALF,HALF],[Z,Z]];
 return {pair_proof:ac,replacement_corner:['1/2','1/2','0'],replacement_neighbor:['3/2','1/2','0'],pairs:records,inner_center:inner.flatMap(v=>v.map(a=>a[0].add(a[1]).mul(HALF).str())),inner_radii:inner.flatMap(v=>v.map(a=>sub(a[1],a[0]).mul(HALF).str()))};
}
function verify(path){
 const d=JSON.parse(fs.readFileSync(path));assert(['axis_pair_normalform_v1','axis_pair_normalform_v2','axis_pair_normalform_v3','axis_pair_normalform_v4'].includes(d.type)&&new R(d.T).cmp(T)===0&&T.cmp(new R(2))>=0,'normalform type/container');
 assert(sha(d.input)===d.input_sha256,'source SHA');const src=JSON.parse(fs.readFileSync(d.input));for(const k of ['labels','center','radii'])assert(JSON.stringify(src[k])===JSON.stringify(d[k]),'physical source binding');
 const checker=['axis_pair_normalform_v3','axis_pair_normalform_v4'].includes(d.type)?require('./verify_signed_axis_pair_constants.js'):constants;assert(checker.verify(d.constants).certificate_sha256===d.constants_sha256,'constant SHA');if(['axis_pair_normalform_v3','axis_pair_normalform_v4'].includes(d.type))assert(JSON.parse(fs.readFileSync(d.constants)).type===(d.type==='axis_pair_normalform_v4'?'signed_axis_pair_dominance_constants_v2':'signed_axis_pair_dominance_constants_v1'),'matching constant version');assert(JSON.stringify(construct(src,d.neighbor,d.corner,d.type!=='axis_pair_normalform_v1',['axis_pair_normalform_v3','axis_pair_normalform_v4'].includes(d.type),d.type==='axis_pair_normalform_v4'))===JSON.stringify(d.proof),'whole normalform reconstruction');
 return {status:'PASS_EXACT_NECESSARY_AXIS_PAIR_NORMALFORM',certificate_sha256:sha(path),n:d.labels.length,chart_closed:false,full_test_node_closed:false};
}
module.exports={verify,boxes,possible,universal};
if(require.main===module){const path=process.argv[2],out=verify(path);fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out));}
