// Exakte gewöhnliche Teilungen und Wand-Leerblätter; kein Float-Test.
const {R}=require('./poly_math.js');
const T=new R('4675530093604551/1000000000000000'),H=new R('20711/50000'),half=new R(1,2);
function check(v,m){if(!v)throw Error(m)}
const min=(a,b)=>a.cmp(b)<0?a:b,max=(a,b)=>a.cmp(b)>0?a:b;
const sub=(a,b)=>a.add(b.neg()),div=(a,b)=>new R(a.n*b.d,a.d*b.n);
const signature=cs=>cs.map(c=>JSON.stringify([c.box.map(v=>new R(v).str()),c.k0,c.k1,c.n,c.signs||[1]])).sort();
const equal=(a,b)=>JSON.stringify(signature(a))===JSON.stringify(signature(b));
function split(classes,spl){let [i,dim,cut]=spl;check(Number.isInteger(i)&&i>=0&&i<classes.length,'split index');let c=classes[i],b=c.box.map(x=>new R(x)),A={...c},B={...c};let rest=classes.filter((_,j)=>j!==i).map(x=>({...x}));
 const symmetric=()=>b[0].cmp(b[2])===0&&b[1].cmp(b[3])===0&&b[0].add(b[1]).cmp(T)===0&&b[0].cmp(b[1])<0;
 if(dim==='q'){check(symmetric(),'q symmetric square');return [rest.concat({...c,box:[b[0].str(),div(T,new R(2)).str(),b[0].str(),div(T,new R(2)).str()],name:(c.name||'c')+'.q'})]}
 if(dim==='a'){let r=new R(cut);check(symmetric()&&b[0].cmp(r)<0&&r.cmp(div(T,new R(2)))<0,'ring split');A.box=[b[0],sub(T,b[0]),b[0],r].map(x=>x.str());B.box=[r,sub(T,r),r,sub(T,r)].map(x=>x.str())}
 else if(dim==='t'){check(Number.isInteger(cut)&&c.k0<cut&&cut<c.k1,'tilt cut');A.k1=cut;B.k0=cut}
 else{check(dim==='x'||dim==='y','split dimension');let j=dim==='x'?0:2,r=new R(cut);check(b[j].cmp(r)<0&&r.cmp(b[j+1])<0,'position cut');A.box=b.map(x=>x.str());B.box=b.map(x=>x.str());A.box[j+1]=r.str();B.box[j]=r.str()}
 let children=[];for(let n=0;n<=c.n;n++){let child=rest.map(x=>({...x}));if(n)child.push({...A,n});if(c.n-n)child.push({...B,n:c.n-n});children.push(child)}return children;
}
function empty(classes){for(let k=0;k<classes.length;k++){let c=classes[k];check(Number.isInteger(c.n)&&c.n>0&&Number.isInteger(c.k0)&&Number.isInteger(c.k1)&&0<=c.k0&&c.k0<c.k1&&c.k1<=2486&&JSON.stringify(c.signs||[1])==='[1]','empty class');let a=new R(c.k0,6000),b=min(new R(c.k1,6000),H),h=t=>div(new R(1).add(t.mul(t).neg()).add(new R(2).mul(t)),new R(2).mul(new R(1).add(t.mul(t)))),m=min(h(a),h(b)),x=c.box.map(v=>new R(v));if(max(m,x[0]).cmp(min(sub(T,m),x[1]))>0||max(m,x[2]).cmp(min(sub(T,m),x[3]))>0)return {class_index:k,lo:a.str(),hi:b.str(),minimum_height:m.str()}}return null}
function rootCase(doc,index){let r=doc.case_rule;check(r.type==='corner_zones','case rule');let D=new R(r.D),W=new R(r.W),p=r.profile,v=D.add(W).add(half.neg()),z=D.add(half.neg());check(new R(2).mul(v.mul(v)).cmp(new R(1))<0&&W.mul(W).add(z.mul(z)).cmp(new R(1))<0&&v.mul(v).add(z.mul(z)).cmp(new R(1))<0&&half.cmp(D)<0&&W.cmp(new R(0))>0&&D.add(W).cmp(T.add(D.neg()).add(W.neg()))<0,'corner zone inequalities');let cases=[];for(let L=0;L<=4-p.corner;L++)for(let R_=0;R_<=4-p.corner-L;R_++){let sum=L+R_;if(sum>p.side)continue;let c=[];let add=(box,n)=>{if(n)c.push({box:box.map(x=>x.str()),n,k0:0,k1:2486,signs:[1]})};add([D,sub(T,D),D,sub(T,D)],p.interior);add([new R(0),D,new R(0),D],p.corner);add([D,D.add(W),new R(0),D],L);add([sub(sub(T,D),W),sub(T,D),new R(0),D],R_);add([D.add(W),sub(sub(T,D),W),new R(0),D],p.side-sum);check(c.reduce((s,c)=>s+c.n,0)===17,'case sum');cases.push(c)}check(cases.length===doc.cases.length&&cases.every((c,i)=>equal(c,doc.cases[i])),'complete exact root cases');check(Number.isInteger(index)&&0<=index&&index<cases.length,'case index');return doc.cases[index]}
module.exports={split,empty,rootCase,equal,signature,T,H};
