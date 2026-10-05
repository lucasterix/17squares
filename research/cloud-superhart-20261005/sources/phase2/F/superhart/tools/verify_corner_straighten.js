// Unabhängiger BigInt-Replay; alle Projektionspolynome werden hier rekonstruiert.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,ONE,HALF,add,scale,C,V,mul,terms,choose}=require('./poly_math.js');
function assert(x,m){if(!x)throw Error(m)}
const H=new R('20711/50000');
function pow(p,n){let q=C(1);for(let i=0;i<n;i++)q=mul(q,p);return q}
function sub(p,values){let q=C(0);for(const [k,v]of p){let t=C(v);for(const [i,n]of terms(k))t=mul(t,pow(values[i],n));q=add(q,t)}return q}
function rows(which){
 let u=V(0),r=V(1),uu=mul(u,u),rr=mul(r,r),du=add(C(1),uu),dr=add(C(1),rr);
 let cu=add(C(1),scale(uu,-1)),su=scale(u,2),cr=add(C(1),scale(rr,-1)),sr=scale(r,2);
 let A=mul(u,add(C(1),scale(u,-1))),P=add(C(1),r),X=add(C(1),scale(r,-1)),Y=mul(r,P),G=mul(r,X),den=mul(du,dr);
 let dot,cross,top;
 if(which==='negative'){dot=add(mul(cu,cr),scale(mul(su,sr),-1));cross=add(mul(su,cr),mul(cu,sr));top=[add(mul(cu,Y),mul(su,P)),add(mul(cu,P),mul(su,X))]}
 else{dot=add(mul(cu,cr),mul(su,sr));cross=add(mul(su,cr),scale(mul(cu,sr),-1));if(which==='positive_ge')cross=scale(cross,-1);else assert(which==='positive_le','case');top=[add(mul(cu,P),mul(su,Y)),add(mul(cu,X),mul(su,P))]}
 let h=scale(mul(add(den,dot,cross),den),HALF);
 let v=top.map(t=>mul(add(mul(t,du),scale(mul(mul(A,add(cu,su)),dr),-1)),dr));
 let hp=add(mul(P,du),scale(mul(A,dr),-1)),bp=add(scale(dr,new R('3/10')),scale(G,-1));
 v.push(mul(add(mul(cu,hp),mul(mul(su,bp),du)),dr),mul(add(mul(su,hp),mul(mul(cu,bp),du)),dr));
 v.push(mul(mul(add(mul(P,du),scale(mul(A,add(cr,sr)),-1)),du),dr));
 v.push(mul(add(mul(cr,hp),mul(mul(sr,bp),du)),du),mul(add(mul(sr,hp),mul(mul(cr,bp),du)),du));
 let values=which==='positive_le'?[u,mul(u,r)]:which==='positive_ge'?[u,add(u,mul(add(C(H),scale(u,-1)),r))]:[u,r];
 return v.map(p=>sub(add(h,scale(p,-1)),values));
}
function lower(p,box){
 let degrees=[0,0];for(const k of p.keys())for(const [i,n]of terms(k)){assert(i<2,'coordinate');degrees[i]=Math.max(degrees[i],n)}
 let power=new Map(),[a,b]=box.map(x=>x[0]),[wa,wb]=box.map(x=>x[1].add(x[0].neg()));
 for(const [k,v]of p){let m=new Map(terms(k)),n=m.get(0)||0,l=m.get(1)||0;for(let i=0;i<=n;i++)for(let j=0;j<=l;j++){let key=`${i},${j}`,x=v.mul(choose(n,i)).mul(a.pow(n-i)).mul(wa.pow(i)).mul(choose(l,j)).mul(b.pow(l-j)).mul(wb.pow(j));power.set(key,(power.get(key)||Z).add(x))}}
 let low=null;for(let i=0;i<=degrees[0];i++)for(let j=0;j<=degrees[1];j++){let x=Z;for(const [k,v]of power){let [n,l]=k.split(',').map(Number);if(n<=i&&l<=j)x=x.add(v.mul(new R(choose(i,n),choose(degrees[0],n))).mul(new R(choose(j,l),choose(degrees[1],l))))}if(low===null||x.cmp(low)<0)low=x}return low;
}
let path=process.argv[2],raw=fs.readFileSync(path),d=JSON.parse(raw),lo=new R(d.lo),seen=new Set(),closed=0,open=0;
assert(d.type==='high_angle_corner_straightening_v1'&&new R(d.hi).cmp(H)===0&&d.corner_center_upper==='4/5'&&JSON.stringify(d.new_center)==='["1/2","1/2"]'&&d.new_half_angle==='0','semantics');
assert(lo.cmp(Z)>0&&lo.cmp(H)<0&&d.roots.length===3,'range');
for(const [i,which]of ['positive_le','positive_ge','negative'].entries()){
 let box=[[lo,H],[Z,which==='negative'?H:ONE]],root=d.roots[i];assert(root.id===which&&root.case===which&&JSON.stringify(root.bounds)===JSON.stringify(box.map(b=>b.map(x=>x.str()))),'root');let ps=rows(which);
 function walk(name,box){assert(!seen.has(name),'cycle');seen.add(name);let n=d.nodes[name];assert(n,'node');
  if(n.kind==='split'){let k=n.dim,cut=new R(n.cut);assert((k===0||k===1)&&cut.cmp(box[k][0])>0&&cut.cmp(box[k][1])<0&&JSON.stringify(n.children)===JSON.stringify([name+'.0',name+'.1']),'cover');let a=box.map(b=>b.slice()),b=box.map(b=>b.slice());a[k][1]=cut;b[k][0]=cut;walk(n.children[0],a);walk(n.children[1],b);return}
  assert(n.lower.length===7,'projection count');let ls=ps.map(p=>lower(p,box));assert(JSON.stringify(ls.map(x=>x.str()))===JSON.stringify(n.lower),'Bernstein reconstruction');
  if(n.kind==='closed'){assert(ls.every(x=>x.cmp(Z)>0),'strict overlap');closed++}else{assert(n.kind==='open','leaf');open++}
 }walk(which,box);
}
assert(seen.size===Object.keys(d.nodes).length&&closed===d.closed_leaves&&open===d.open_leaves&&d.full_angle_range_proved===(open===0),'counts');
assert(d.whole_test_node_closed===false,'local lemma scope');
let out={status:open?'PASS_EXACT_PARTIAL_HIGH_CORNER_STRAIGHTENING':'PASS_EXACT_HIGH_CORNER_STRAIGHTENING',sha256:crypto.createHash('sha256').update(raw).digest('hex'),closed_leaves:closed,open_leaves:open,whole_test_node_closed:false};
fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
