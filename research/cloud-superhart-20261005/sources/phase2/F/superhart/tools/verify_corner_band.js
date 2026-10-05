// Unabhängige Rekonstruktion der Winkelpolynome und rationalen Bernstein-Koeffizienten.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,ONE,HALF,add,scale,C,V,mul,terms,choose}=require('./poly_math.js');
function assert(ok,m){if(!ok)throw Error(m)}
const TMAX=new R('20711/50000'),D=new R('4/5');
function polynomials(sa,sb,r){
 let a=V(0),b=V(1),aa=mul(a,a),bb=mul(b,b),da=add(C(1),aa),db=add(C(1),bb),ca=add(C(1),scale(aa,-1)),cb=add(C(1),scale(bb,-1)),xa=scale(a,2),xb=scale(b,2),absa=scale(xa,sa),absb=scale(xb,sb),oa=add(ca,absa),ob=add(cb,absb),dot=add(mul(ca,cb),mul(xa,xb)),cross=add(mul(xa,cb),scale(mul(ca,xb),-1)),dadb=mul(da,db),rb=add(scale(da,r),scale(oa,new R('-1/2'))),gaps=[add(scale(da,D),scale(oa,new R('-1/2'))),add(scale(db,D),scale(ob,new R('-1/2')))];
 let result=[];
 for(const [owner,sgn,cos,sin]of [[0,sa,ca,absa],[1,sb,cb,absb]])for(let typ=0;typ<2;typ++){
  let nx=typ?sin:cos,ny=typ?cos:sin,nypositive=typ?sgn<0:sgn>0,gindex=nypositive?0:1,fx=owner===0?mul(db,db):dadb,fy=owner===0&&gindex===0?mul(db,db):owner===1&&gindex===1?mul(da,da):dadb;
  let proj=add(mul(mul(nx,rb),fx),mul(mul(ny,gaps[gindex]),fy));result.push([-1,1].map(s=>add(proj,scale(mul(add(dadb,dot,scale(cross,s)),dadb),new R('-1/2')))));
 }return result;
}
function bernUpper(p,box){
 let degrees=[0,0];for(const k of p.keys())for(const [i,n]of terms(k)){assert(i===0||i===1,'unknown polynomial coordinate');degrees[i]=Math.max(degrees[i],n)}
 let coeff=new Map(),[a,b]=box.map(x=>x[0]),[wa,wb]=box.map(x=>x[1].add(x[0].neg()));
 for(const [key,v]of p){let mm=new Map(terms(key)),n=mm.get(0)||0,m=mm.get(1)||0;for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){let k=`${i},${j}`,x=v.mul(choose(n,i)).mul(a.pow(n-i)).mul(wa.pow(i)).mul(choose(m,j)).mul(b.pow(m-j)).mul(wb.pow(j));coeff.set(k,(coeff.get(k)||Z).add(x))}}
 let upper=null;for(let i=0;i<=degrees[0];i++)for(let j=0;j<=degrees[1];j++){let value=Z;for(const [key,v]of coeff){let [k,l]=key.split(',').map(Number);if(k<=i&&l<=j)value=value.add(v.mul(new R(choose(i,k),choose(degrees[0],k))).mul(new R(choose(j,l),choose(degrees[1],l))))}if(upper===null||value.cmp(upper)>0)upper=value}return upper;
}
const path=process.argv[2],raw=fs.readFileSync(path),d=JSON.parse(raw),lo=new R(d.lo),hi=new R(d.hi),radius=new R(d.radius);
assert(d.type==='occupied_corner_band_exclusion_v1'&&new R(d.D).cmp(D)===0&&new R(d.corner_half_angle_bound).cmp(TMAX)===0,'constants');assert(lo.cmp(Z)>=0&&lo.cmp(hi)<0&&hi.cmp(TMAX)<=0&&radius.cmp(D)>=0,'domain');assert(d.roots.length===4,'missing quadrants');
let visited=new Set(),closed=0,open=0,k=0;
for(const sa of [-1,1])for(const sb of [-1,1]){
 let root=d.roots[k],expect=[sa<0?[TMAX.neg(),Z]:[Z,TMAX],sb<0?[hi.neg(),lo.neg()]:[lo,hi]];
 assert(root.id===`q${k}`&&root.sa===sa&&root.sb===sb,'quadrant');assert(JSON.stringify(root.bounds)===JSON.stringify(expect.map(b=>b.map(r=>r.str()))),'quadrant bounds');let polys=polynomials(sa,sb,radius);
 function walk(name,box){assert(!visited.has(name),'cycle');visited.add(name);let n=d.nodes[name];assert(n,'missing node');
  if(n.kind==='split'){let dim=n.dim;assert(dim===0||dim===1,'split dimension');let cut=new R(n.cut);assert(cut.cmp(box[dim][0])>0&&cut.cmp(box[dim][1])<0&&n.children.length===2&&n.children[0]!==n.children[1],'split cover');let left=box.map(b=>b.slice()),right=box.map(b=>b.slice());left[dim][1]=cut;right[dim][0]=cut;walk(n.children[0],left);walk(n.children[1],right);return}
  if(n.kind==='open'){open++;return}assert(n.kind==='closed'&&n.upper.length===4,'leaf');
  for(let i=0;i<4;i++){let s=n.upper[i].sign;assert(s===-1||s===1,'trigonometric lower sign');let u=bernUpper(polys[i][s===-1?0:1],box);assert(u.cmp(Z)<0&&u.cmp(new R(n.upper[i].upper))===0,'Bernstein exclusion')};closed++;
 }walk(root.id,expect);k++;
}
assert(visited.size===Object.keys(d.nodes).length&&closed===d.closed_leaves&&open===d.open_leaves&&d.full_band_excluded===(open===0),'coverage/counts');
let out={status:open?'PASS_EXACT_PARTIAL_CORNER_BAND':'PASS_EXACT_FULL_CORNER_BAND',sha256:crypto.createHash('sha256').update(raw).digest('hex'),radius:d.radius,lo:d.lo,hi:d.hi,closed_leaves:closed,open_leaves:open};fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
