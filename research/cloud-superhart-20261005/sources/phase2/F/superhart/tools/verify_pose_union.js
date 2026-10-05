// Unabhängiger BigInt-Replay einer orientierten Posevereinigung mit Kapazität 1.
const fs=require('fs'),crypto=require('crypto'),{R,Z,ONE}=require('./poly_math.js');
function assert(x,m){if(!x)throw Error(m)}function min(a,b){return a.cmp(b)<0?a:b}function max(a,b){return a.cmp(b)>0?a:b}function div(a,b){return new R(a.n*b.d,a.d*b.n)}
const sl=new R('1414213/1000000'),sh=new R('1414214/1000000');assert(sl.pow(2).cmp(2)<0&&sh.pow(2).cmp(2)>0,'sqrt bound');
function value(t,a,b){return div(ONE.add(t.pow(2).neg()).mul(a).add(t.mul(2*b)),ONE.add(t.pow(2)))}
function range(iv,a,b){let [lo,hi]=iv;assert(lo.cmp(new R('-1001/1000'))>=0&&lo.cmp(hi)<=0&&hi.cmp(new R('1001/1000'))<=0&&[-1,0,1].includes(a)&&[-1,0,1].includes(b),'vector range');let vals=[value(lo,a,b),value(hi,a,b)];
 if(a===0&&b!==0){for(const t of [-1,1])if(lo.cmp(t)<=0&&hi.cmp(t)>=0)vals.push(new R(b*t))}
 else if(a!==0&&b===0){if(lo.cmp(0)<=0&&hi.cmp(0)>=0)vals.push(new R(a))}
 else if(a!==0&&b!==0){let cl=a*b>0?sl.add(-1):ONE.add(sh.neg()),ch=a*b>0?sh.add(-1):ONE.add(sl.neg());if(lo.cmp(ch)<=0&&cl.cmp(hi)<=0)vals.push(a>0?sh:sh.neg())}
 return [vals.reduce(min),vals.reduce(max)];
}
function support(A,B){let [al,ah]=A[2],[bl,bh]=B[2];assert(ONE.add([al.mul(bl),al.mul(bh),ah.mul(bl),ah.mul(bh)].reduce(min)).cmp(0)>0,'relative denominator');let lo=div(al.add(bh.neg()),ONE.add(al.mul(bh))),hi=div(ah.add(bl.neg()),ONE.add(ah.mul(bl)));
 for(const k of [-1,0,1])if(lo.cmp(k)<=0&&hi.cmp(k)>=0)return ONE;
 let omega=w=>div(ONE.add(w.pow(2).neg()),ONE.add(w.pow(2))).abs().add(div(w.mul(2),ONE.add(w.pow(2))).abs());return ONE.add(min(omega(lo),omega(hi))).mul(new R('1/2'));
}
function witness(A,B,M){let delta=[0,1].map(k=>[B[k][0].add(A[k][1].neg()),B[k][1].add(A[k][0].neg())]),H=support(A,B),U=[];
 for(const owner of [A,B])for(let edge=0;edge<4;edge++){let sum=Z;for(let k=0;k<2;k++){let [a,b]=edge<2?[M[0][k],M[1][k]]:[M[1][k],-M[0][k]];if(edge%2){a=-a;b=-b}let lr=range(owner[2],a,b),prods=[];for(const v of lr)for(const w of delta[k])prods.push(v.mul(w));sum=sum.add(prods.reduce(max))}U.push(sum)}return [H,U];
}
const path=process.argv[2],raw=fs.readFileSync(path),d=JSON.parse(raw),M=d.center_matrix;
assert(d.type==='pose_clique_union_capacity_v1'&&d.capacity===1&&d.whole_test_node_closed===false,'semantics');assert(['[[1,0],[0,1]]','[[1,-1],[1,1]]'].includes(JSON.stringify(M)),'matrix');
const cells=d.cells.map(c=>c.map(b=>b.map(x=>new R(x))));assert(cells.length>0&&cells.every(c=>c.length===3&&c.every(b=>b.length===2&&b[0].cmp(b[1])<=0)),'cells');let seen=new Set(),worst=null;
for(const record of d.pairs){let [i,j]=record.pair,id=`${i},${j}`;assert(Number.isInteger(i)&&Number.isInteger(j)&&i>=0&&i<=j&&j<cells.length&&!seen.has(id),'pair');seen.add(id);let [H,U]=witness(cells[i],cells[j],M);assert(H.str()===record.support_lower&&JSON.stringify(U.map(v=>v.str()))===JSON.stringify(record.projection_upper),'bounds');let gap=U.reduce(max).add(H.neg());assert(gap.cmp(0)<0,'not universally overlapping');worst=worst===null?gap:max(worst,gap)}
assert(seen.size===cells.length*(cells.length+1)/2,'missing pairs');const out={status:'PASS_EXACT_POSE_UNION_CAPACITY',sha256:crypto.createHash('sha256').update(raw).digest('hex'),cells:cells.length,pairs:seen.size,largest_projection_minus_support:worst.str(),whole_test_node_closed:false};fs.writeFileSync(path.replace('.json','_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
