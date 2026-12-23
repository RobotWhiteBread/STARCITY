
// =====================================================================================================
// The Little Bluestem Star City Prix: Nebraska's state animals race north on the Jamaica North Trail from the south city
// limit, cross to the MoPac Trail and race east to where MoPac leaves the city limits. A fox starts them; a raccoon waves
// the checkered flag. The rules (pxTick and pxMix) draw nothing, so the race on the map and the practice races that work
// out the odds run the same code.
// =====================================================================================================
const PX={on:false,cl:null,course:null,racers:[],dir:[],fx:[],pick:0,len:'full',rev:false,wx:'real',wd:225,lvl:1,stag:false,wild:false,S:null,spd:1,say:'',sayT:0,done:false,odds:null,od0:null,low:null,hist:[],ol:null,
 cT:0,mT:0,ph:0,phd:false,t0:0,last:0,cardT:0,oid:0,sc:0,glow:new Set(),gn:-1,cfg:null,calm:matchMedia('(prefers-reduced-motion:reduce)').matches,
 // v is pace, tuned with thousands of practice races so that each one has a fair chance; w is how much the wind moves it. The last three are the mystery racers
 R:[{k:'lark',n:'Western meadowlark',s:'meadowlark',em:'🐦',c:0xf2c200,hue:'#ffe14a',v:1.108,w:.13,tag:'state bird, sings at every fence post',st:['singing on a fence post','stopped to sing'],go:['skimming the bluestem','flew low over the bluestem']},
  {k:'bee',n:'Honeybee',s:'honeybee',em:'🐝',c:0xffb300,hue:'#ff9a2e',v:1.099,w:.16,tag:'state insect, loves goldenrod',st:['visiting goldenrod','stopped for goldenrod'],go:['waggle dance, knows the way','danced out the shortest way']},
  {k:'deer',n:'White-tailed deer',s:'deer',em:'🦌',c:0xa0703c,hue:'#ff7b6b',v:1.035,w:.04,tag:'state mammal, spooks easily',st:['spooked, frozen','froze when something rustled'],go:['bounding!','bounded ahead']},
  {k:'cat',n:'Channel catfish',s:'catfish',em:'🐟',c:0x6f7f8a,hue:'#62b8ff',v:.934,w:.05,tag:'state fish, rides a wet wagon until the creeks',st:['wagon needs water','stopped to top up the wagon'],go:['creek crossing, swimming fast','swam the creeks']},
  {k:'turtle',n:'Ornate box turtle',s:'turtle',em:'🐢',c:0x6b8f3a,hue:'#7be07b',v:.823,w:0,tag:'state reptile, knows every culvert',st:['tucked in its shell','tucked in for a second'],go:['in a culvert shortcut!','took the culverts']},
  {k:'crane',n:'Sandhill crane',s:'crane',em:'🪶',c:0x9c9a96,hue:'#d5b8ff',v:1.092,w:.13,st:['dancing','stopped to dance'],go:['riding a thermal','rode a thermal']},
  {k:'mam',n:'Columbian mammoth',s:'mammoth',em:'🦣',c:0x6b4a2b,hue:'#d5b8ff',v:1.032,w:.015,st:['picking goldenrod','stopped to pick goldenrod'],go:['stampeding!','stampeded']},
  {k:'bison',n:'American bison',s:'bison',em:'🦬',c:0x5a3a20,hue:'#d5b8ff',v:1.039,w:.015,st:['rolling in the dust','stopped for a dust bath'],go:['stampeding!','stampeded']}],
 // what each one does on its own: [chance each second, stop, go or hide, seconds, up to this many more, how much faster]
 E:{lark:[[.075,'stop',1.2,1],[.045,'go',1.8,.8,1.75]],bee:[[.075,'stop',1,1.3],[.05,'go',1.8,.8,1.8]],deer:[[.055,'stop',1.4,.6],[.06,'go',1.8,.7,1.95]],cat:[[.06,'stop',.8,.4],[.07,'go',2.2,.8,1.95]],turtle:[[.055,'hide',1.6,.8,3]],
  crane:[[.075,'stop',1.4,1],[.05,'go',2,.8,1.8]],mam:[[.06,'stop',1.2,.8],[.055,'go',2,.8,1.95]],bison:[[.065,'stop',1.4,.8],[.06,'go',2,.8,1.95]]}};
function pxIn(x,z){let c=false;for(const r of PX.cl.rings)for(let i=0,j=r.length-2;i<r.length;j=i,i+=2){const xi=r[i],zi=r[i+1],xj=r[j],zj=r[j+1];if((zi>z)!=(zj>z)&&x<(xj-xi)*(z-zi)/(zj-zi)+xi)c=!c}return c}
function pxPath(name){const TR=LM.trails;let best=-1;for(let w=0;w<TR.length;w++){const T=TR[w];if(T.tn===65535||!H.tnames||H.tnames[T.tn]!==name)continue;if(best<0||TR[best].len<T.len)best=w}return best<0?null:trailPath(best)}
function pxCourse(){const J=pxPath('Jamaica North Trail'),M=pxPath('MoPac Trail');if(!J||!M)return null;const pts=a=>{const o=[];for(let i=0;i<a.length;i+=2)o.push([a[i],a[i+1]]);return o};
  let j=pts(J),m=pts(M);if(j[0][1]<j[j.length-1][1])j.reverse();if(m[0][0]>m[m.length-1][0])m.reverse();
  // start: the first point of Jamaica North, going north, that is inside the city limits
  let s=0;while(s<j.length-1&&!pxIn(j[s][0],j[s][1]))s++;j=j.slice(s);
  // connect from Jamaica's north end to the nearest point on MoPac, then MoPac east to the last point inside the city limits
  const e=j[j.length-1];let bi=0,bd=1e18;m.forEach((p,i)=>{const d=(p[0]-e[0])**2+(p[1]-e[1])**2;if(d<bd){bd=d;bi=i}});
  // follow the trail network from Jamaica's north end to MoPac instead of cutting across town
  const link=pxLink(e,m);let conn=[];if(link){conn=link.path;bi=link.mi;bd=0}
  const jn=j.length;j=j.concat(conn);let mm=m.slice(bi);let f=0;for(let i=0;i<mm.length;i++){if(pxIn(mm[i][0],mm[i][1]))f=i;else if(i>f+3)break}mm=mm.slice(0,f+1);
  const all=j.concat(mm),cum=[0];for(let i=1;i<all.length;i++)cum.push(cum[i-1]+Math.hypot(all[i][0]-all[i-1][0],all[i][1]-all[i-1][1]));return {p:all,cum,L:cum[cum.length-1],jL:cum[jn-1],conn:Math.sqrt(bd)}}
function pxLink(e,m,SNAP){SNAP=SNAP||70;const TR=LM.trails,X=[],Z=[],adj=[],G=new Map(),cs=SNAP,key=(x,z)=>Math.floor(x/cs)*100003+Math.floor(z/cs);
  for(const T of TR){const D=T.d;let prev=-1;for(let k=0;k+1<D.length;k+=2){const id=X.length;X.push(D[k]);Z.push(D[k+1]);adj.push([]);if(prev>=0){const w=Math.hypot(D[k]-X[prev],D[k+1]-Z[prev]);adj[prev].push(id,w);adj[id].push(prev,w)}prev=id;const kk=key(D[k],D[k+1]);(G.get(kk)||G.set(kk,[]).get(kk)).push(id)}}
  for(const [kk,ids] of G){for(const a of ids){const gx=Math.floor(X[a]/cs),gz=Math.floor(Z[a]/cs);for(let dx=-1;dx<=1;dx++)for(let dz=-1;dz<=1;dz++){const L=G.get((gx+dx)*100003+gz+dz);if(!L)continue;for(const b of L){if(b<=a)continue;const w=Math.hypot(X[a]-X[b],Z[a]-Z[b]);if(w<SNAP){adj[a].push(b,w*3+5);adj[b].push(a,w*3+5)}}}}}
  const MG=new Map();m.forEach((p,i)=>{const kk=key(p[0],p[1]);(MG.get(kk)||MG.set(kk,[]).get(kk)).push(i)});
  let src=-1,sd=1e18;for(let i=0;i<X.length;i++){const d=(X[i]-e[0])**2+(Z[i]-e[1])**2;if(d<sd){sd=d;src=i}}if(src<0)return null;
  const dist=new Float64Array(X.length).fill(Infinity),prv=new Int32Array(X.length).fill(-1),H=[[0,src]];dist[src]=0;
  const push=(d,i)=>{H.push([d,i]);let c=H.length-1;while(c>0){const p=(c-1)>>1;if(H[p][0]<=H[c][0])break;[H[p],H[c]]=[H[c],H[p]];c=p}},pop=()=>{const t=H[0],l=H.pop();if(H.length){H[0]=l;let c=0;for(;;){const a=2*c+1,b=a+1;let s=c;if(a<H.length&&H[a][0]<H[s][0])s=a;if(b<H.length&&H[b][0]<H[s][0])s=b;if(s===c)break;[H[s],H[c]]=[H[c],H[s]];c=s}}return t};
  while(H.length){const [d,u]=pop();if(d>dist[u])continue;if(d>40000)break;const L=MG.get(key(X[u],Z[u]));if(L&&d>0){let mi=-1,md=1e18;for(const i of L){const dd=(m[i][0]-X[u])**2+(m[i][1]-Z[u])**2;if(dd<md){md=dd;mi=i}}if(md<400){const path=[];for(let v=u;v>=0;v=prv[v])path.push([X[v],Z[v]]);path.reverse();return {path,mi,d}}}
    const A=adj[u];for(let q=0;q<A.length;q+=2){const v=A[q],nd=d+A[q+1];if(nd<dist[v]){dist[v]=nd;prv[v]=u;push(nd,v)}}}return null}
// ---- the course
function pxRaw(s){const C=PX.course,p=C.p,c=C.cum;s=Math.max(0,Math.min(C.L,s));let lo=0,hi=c.length-1;while(hi-lo>1){const m=(lo+hi)>>1;if(c[m]<=s)lo=m;else hi=m}const u=(s-c[lo])/Math.max(1e-6,c[hi]-c[lo]);return [p[lo][0]+(p[hi][0]-p[lo][0])*u,p[lo][1]+(p[hi][1]-p[lo][1])*u,Math.atan2(p[hi][0]-p[lo][0],p[hi][1]-p[lo][1])]}
const pxLen=()=>PX.len==='sprint'?Math.min(PX.course.L,PX.course.jL):PX.course.L;
function pxAt(s){if(!PX.rev)return pxRaw(Math.min(s,PX.goal));const q=pxRaw(PX.goal-Math.max(0,s));q[2]+=Math.PI;return q}
function pxSetup(){if(!PX.course)PX.course=pxCourse();return !!PX.course}
async function pxReady(){if(!PX.cl)PX.cl=await (await fetch('data/city-limits.json')).json();return pxSetup()}
// ---- today's conditions. The wind is worked out against the way the trail runs, stretch by stretch
function pxWind(){const w=PX.wx==='calm'?null:PX.wx==='gusty'?{kmh:45,gust:72,dir:PX.wd}:wxNow(),dir=w&&w.kmh!=null?wnDir(w):null;if(dir==null)return {x:0,z:0,ms:0,gust:0,none:PX.wx==='real'&&!w};
  const ms=w.kmh/3.6,a=dir*Math.PI/180;return {x:-Math.sin(a)*ms,z:Math.cos(a)*ms,ms,gust:w.gust?Math.max(ms,w.gust/3.6):ms,dir,kmh:w.kmh,gk:w.gust}}
function pxMood(){const m={},say=[],w=wxNow();for(const r of PX.R)m[r.k]=1;const by=(o,t)=>{for(const k in o)m[k]*=o[k];say.push(t)};if(PX.wx!=='real'||!w)return {m,say};
  const F=w.tC!=null?Math.round(w.tC*9/5+32):null,h=lincolnNow().sec/3600;
  if(F!=null&&F<50)by({bee:.988,turtle:.985},'the cold slows the honeybee and the turtle');else if(F!=null&&F>=88)by({turtle:1.012,deer:.988,mam:.98,bison:.985},'the heat suits the turtle, not the deer');
  if(w.precip==='rain')by({cat:1.025,bee:.978,lark:.99,crane:1.01},'the catfish loves the rain');else if(w.precip==='snow')by({deer:1.015,bison:1.025,mam:1.03,cat:.985,bee:.98},'the snow suits the big animals');
  if(h<6.5||h>=18.5)by({cat:1.01,deer:1.01,bee:.986},'after dark the deer and the catfish are wide awake');return {m,say}}
// everything the rules need to know about this course and this weather, worked out once
function pxCfg(){const L=pxLen(),w=pxWind(),md=pxMood(),key=[PX.len,PX.rev,PX.lvl,PX.stag,PX.wx,w.x.toFixed(2),w.z.toFixed(2),w.gust.toFixed(1),JSON.stringify(md.m)].join('|');if(PX.cfg&&PX.cfg.key===key)return PX.cfg;
  const n=120,al=[],sl=[],f=Math.min(1.5,w.ms/9),ux=w.ms>.5?w.x/w.ms:0,uz=w.ms>.5?w.z/w.ms:0;for(let j=0;j<n;j++){const a=PX.rev?L-L*j/n:L*j/n,b=PX.rev?L-L*(j+1)/n:L*(j+1)/n,A=pxRaw(a),B=pxRaw(b),dx=B[0]-A[0],dz=B[1]-A[1],d=Math.hypot(dx,dz)||1;al.push((dx*ux+dz*uz)/d*f);sl.push((hAt(B[0],B[1])-hAt(A[0],A[1]))/(L/n))}
  const T=PX.len==='sprint'?55:110,C=PX.cfg={key,goal:L,K:L/T,T,lvl:PX.lvl,al,sl,nc:n,gu:w.ms>2&&w.gust>w.ms*1.2?Math.min(1,(w.gust-w.ms)/6):0,mph:w.ms*2.237,wind:w,wm:md.m,say:md.say,wait:null};
  // a head start for the slow ones: each waits for most of the time it would otherwise win by
  if(PX.stag){const t=PX.R.map((r,i)=>{let s=0;for(let k=0;k<6;k++){const S=pxNew(-1,[i],-1);while(!S.n&&S.t<900)pxTick(S,.3);s+=S.t/6}return s}),m=Math.max(...t);C.wait=t.map(v=>.8*(m-v))}return C}
function pxNew(wild,who,lvl){const C=pxCfg(),L=who||[0,1,2,3,4].concat(wild>=0?[wild]:[]);const S={goal:C.goal,K:C.K,T:C.T,lvl:lvl===undefined?C.lvl:lvl,al:C.al,sl:C.sl,nc:C.nc,gu:C.gu,mph:C.mph,t:0,n:0,next:0,R:L.map((i,j)=>{const r=PX.R[i];return {i:j,ri:i,k:r.k,w:r.w*3.2,ww:r.w,s:0,v:r.v*C.wm[r.k]*(.95+.1*Math.random()),wait:C.wait?C.wait[i]:0,stop:0,go:0,gk:1,slow:0,back:0,hide:0,hk:1,fin:0,ft:0}})};
  S.next=pxGap(S)*(.5+.5*Math.random());return S}
const pxGap=S=>S.lvl===0?16+10*Math.random():S.lvl===2?3.2+3*Math.random():8+6*Math.random();
// ---- the mix-ups. Each changes the race and says who it happened to
function pxMix(S,type,cb){const L=S.R.filter(q=>!q.fin&&q.wait<=0).sort((a,b)=>b.s-a.s);if(L.length<2)return null;
  if(!type){const W=[['devil',.7+Math.min(1.6,S.mph/14)],['ball',1],['kolache',1.1],['hydrant',.8],['wrong',.8],['geese',1],['corn',.9],['gust',1.1*S.gu]];let r=Math.random()*W.reduce((a,q)=>a+q[1],0);type='kolache';for(const q of W){r-=q[1];if(r<=0){type=q[0];break}}}
  const any=a=>a[Math.random()*a.length|0],o={type,who:[]};
  if(type==='devil'){const a=any(L),N=L.filter(q=>q!==a&&Math.abs(q.s-a.s)<S.goal*.14);if(!N.length)return pxMix(S,'kolache',cb);const b=any(N),s=a.s;a.s=b.s;b.s=s;a.stop=b.stop=.5;a.hide=b.hide=0;o.who=[a,b]}
  else if(type==='ball'){const a=L[0];a.stop=Math.max(a.stop,1.7);a.go=a.hide=0;o.who=[a]}
  else if(type==='kolache'){const a=L[L.length-1];a.go=3.2;a.gk=2.3;a.stop=0;o.who=[a]}
  else if(type==='hydrant'){const c=L.find(q=>q.k==='cat');if(!c)return pxMix(S,'geese',cb);for(const q of L)if(q===c){q.go=3;q.gk=2.2;q.stop=0}else if(q.k==='turtle'){q.go=2.4;q.gk=1.5}else if(q.k==='bee')q.slow=2.4;o.who=[c]}
  else if(type==='wrong'){const a=any(L.slice(0,2));a.back=1.3;a.go=a.stop=a.hide=0;o.who=[a]}
  else if(type==='geese'){const a=L[Math.min(1,L.length-1)];a.stop=Math.max(a.stop,1.5);a.go=a.hide=0;o.who=[a]}
  else if(type==='corn'){const a=any(L.slice(1));a.hide=1.7;a.hk=3;a.stop=0;o.who=[a];a.corn=true}
  else{let up=0;for(const q of L){const g=S.al[Math.min(S.nc-1,Math.max(0,q.s/S.goal*S.nc|0))]*q.w;if(g>.05){q.go=2.4;q.gk=1+g;up++;o.who.push(q)}else if(g<-.05){q.slow=2.4;up--;o.who.push(q)}}if(!o.who.length)return pxMix(S,'devil',cb);o.up=up}
  if(cb)cb(o);return o}
// ---- one small step of time. cb, if given, hears about everything that happens
function pxTick(S,dt,cb){S.t+=dt;if(S.lvl>=0&&S.t>S.next&&S.n<3){S.next=S.t+pxGap(S);pxMix(S,null,cb)}
  let lead=0;for(const q of S.R)if(q.s>lead)lead=q.s;
  for(const q of S.R){if(q.fin)continue;if(q.wait>0){q.wait-=dt;continue}let v=q.v*S.K;
    if(q.stop>0){q.stop-=dt;v=0}else if(q.back>0){q.back-=dt;v*=-.75}
    else{if(!(q.go>0||q.hide>0))for(const e of PX.E[q.k])if(Math.random()<e[0]*dt){const d=e[2]+Math.random()*(e[3]||0);if(e[1]==='stop')q.stop=d;else if(e[1]==='go'){q.go=d;q.gk=e[4]}else{q.hide=d;q.hk=e[4];q.corn=false}if(cb)cb({type:'own',who:[q],kind:e[1]});break}
      if(q.go>0){q.go-=dt;v*=q.gk}else if(q.hide>0){q.hide-=dt;v*=q.hk}if(q.slow>0){q.slow-=dt;v*=.6}
      const j=Math.min(S.nc-1,Math.max(0,q.s/S.goal*S.nc|0));v*=1+q.ww*S.al[j];if(q.k==='turtle'&&S.sl[j]<-.004)v*=1.14; // the turtle tucks in and slides downhill
      v*=1+.12*Math.min(1,(lead-q.s)/S.goal/.12)} // whoever is behind tries a little harder
    // once three are home, the crowd carries the rest in so nobody waits forever
    if(S.n>=3)v*=2.2;if(S.t>S.T*1.75)v*=4;q.s=Math.min(S.goal,Math.max(0,q.s+v*dt));if(q.s>=S.goal){q.fin=++S.n;q.ft=S.t;q.go=q.stop=q.hide=q.back=q.slow=0;if(cb)cb({type:'home',who:[q]})}}}
const pxOne=S=>{let g=0;while(!S.n&&g++<4000)pxTick(S,.3);return S.R.find(q=>q.fin===1)};
const pxPick=()=>5+(Math.random()*3|0);
function pxMesh(k,c){if(k==='mam'){const m=mamMesh(),w=new THREE.Group();m.scale.setScalar(.5);w.add(m);m.traverse(o=>{if(o.material)pxGlow(o.material)});w.userData={k,m:m.userData,body:m};return w}
  const g=new THREE.Group(),MC={},M=(col,op)=>{const key=col+'_'+(op||1);return MC[key]||(MC[key]=pxGlow(new THREE.MeshLambertMaterial(op?{color:col,transparent:true,opacity:op,depthWrite:false}:{color:col})))},
  B=(w,h,d,col,x,y,z,p,op)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),M(col,op));m.position.set(x,y,z);(p||g).add(m);return m},
  S=(r,col,x,y,z,sx,sy,sz,p,op)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(r,10,8),M(col,op));m.position.set(x,y,z);m.scale.set(sx||1,sy||1,sz||1);(p||g).add(m);return m},
  P=(x,y,z,p)=>{const o=new THREE.Group();o.position.set(x,y,z);(p||g).add(o);return o},u={k,legs:[],wings:[]};g.userData=u;
  if(k==='lark'){// western meadowlark: streaky brown back, yellow breast with a black V, white outer tail feathers
    const body=P(0,.65,0);u.body=body;S(.32,0x8a6a3a,0,0,0,1,.9,1.5,body);S(.27,0xf2c200,0,-.06,-.12,1,.85,1.25,body);
    B(.36,.07,.06,0x1b1b1b,0,.06,-.42,body).rotation.x=.3;B(.05,.2,.05,0x1b1b1b,-.1,-.02,-.4,body).rotation.z=.5;B(.05,.2,.05,0x1b1b1b,.1,-.02,-.4,body).rotation.z=-.5;
    for(const z of[-.1,.1,.3])B(.3,.02,.06,0x4a3620,0,.27,z,body);
    const hd=P(0,.28,-.45,body);u.head=hd;S(.17,0x8a6a3a,0,0,0,1,1,1.1,hd);S(.12,0xf2c200,0,-.06,-.07,1,.8,1,hd);B(.04,.02,.22,0xf2e6cc,0,.12,0,hd);
    for(const sx of[-.12,.12])S(.03,0x111111,sx,.04,-.07,1,1,1,hd);const bk=B(.05,.05,.28,0x9a8a6a,0,-.02,-.24,hd);bk.rotation.x=.12;u.beak=bk;
    const tl=P(0,.02,.42,body);B(.28,.04,.4,0x6a5030,0,0,.18,tl);for(const sx of[-.13,.13])B(.05,.045,.4,0xffffff,sx,.005,.18,tl);tl.rotation.x=-.25;u.tail=tl;
    for(const s of[-1,1]){const w=P(s*.28,.1,0,body);B(.6,.04,.5,0x7a5a32,s*.3,0,.02,w);for(const z of[-.12,.08])B(.55,.045,.05,0x3a2a18,s*.3,.01,z,w);u.wings.push([w,s])}
    for(const s of[-1,1]){const l=P(s*.1,-.22,0,body);B(.04,.3,.04,0xc9a27a,0,-.15,0,l);B(.12,.03,.14,0xc9a27a,0,-.3,-.04,l);u.legs.push(l)}}
  else if(k==='bee'){// honeybee: fuzzy amber thorax, striped abdomen, glassy wings that buzz
    const body=P(0,.75,0);u.body=body;S(.2,0xc9902a,0,.05,-.08,1,1,1,body);S(.16,0x2a1a0a,0,.05,-.33,1,1,1,body);
    for(const sx of[-.1,.1]){S(.07,0x111111,sx,.09,-.43,1,1.3,.6,body);const an=B(.025,.3,.025,0x1a1a1a,sx*.6,.27,-.42,body);an.rotation.set(-.6,0,sx*2)}
    const ab=P(0,0,.12,body);u.abdomen=ab;const cols=[0xf2b31b,0x1b1208,0xf2b31b,0x1b1208,0xf2b31b,0x1b1208];cols.forEach((col,i)=>S(.21-i*.025,col,0,-.02*i,.05+i*.08,1,1,.5,ab));B(.025,.025,.14,0x222222,0,-.12,.52,ab);
    for(const s of[-1,1]){const w=P(s*.1,.22,-.1,body);B(.5,.015,.25,0xe8f4ff,s*.26,0,.06,w,.55);B(.32,.015,.16,0xe8f4ff,s*.18,0,.3,w,.45);u.wings.push([w,s])}
    for(const s of[-1,1])for(const z of[-.15,-.05,.05]){const l=P(s*.12,-.1,z,body);B(.025,.22,.025,0x1a1a1a,s*.05,-.1,0,l).rotation.z=s*.5;u.legs.push(l)}
    const pol=S(.06,0xffd84a,0,-.15,.03,1,1,1,body);pol.visible=true}
  else if(k==='deer'){// white-tailed deer: tan coat, white belly and throat, a white flag tail, a buck's antlers
    const body=P(0,1.3,0);u.body=body;B(.5,.55,1.35,c,0,0,0,body);B(.42,.12,1.1,0xf2ead8,0,-.28,0,body);S(.3,c,0,.02,.6,1,1,1,body);S(.29,c,0,.06,-.58,1,1,1,body);
    const nk=P(0,.2,-.62,body);u.neck=nk;const n=B(.24,.6,.26,c,0,.22,-.08,nk);n.rotation.x=-.45;B(.16,.25,.08,0xffffff,0,.12,-.2,nk).rotation.x=-.45;
    const hd=P(0,.52,-.28,nk);u.head=hd;B(.24,.24,.32,c,0,0,0,hd);B(.18,.16,.26,c,0,-.05,-.26,hd);B(.1,.07,.06,0x1a1a1a,0,-.02,-.4,hd);B(.2,.05,.08,0xffffff,0,-.12,-.3,hd);
    for(const s of[-1,1]){S(.04,0x111111,s*.12,.04,-.08,1,1,1,hd);const e=B(.08,.22,.04,c,s*.15,.17,.08,hd);e.rotation.z=s*-.7;
      const an=P(s*.07,.13,0,hd);const m1=B(.035,.32,.035,0xd8c8a0,0,.15,0,an);m1.rotation.set(-.3,0,s*-.35);const m2=B(.035,.36,.035,0xd8c8a0,s*.09,.27,-.12,an);m2.rotation.set(-1.1,0,s*-.2);for(const t of[0,1])B(.03,.16,.03,0xd8c8a0,s*(.1+t*.02),.34,-.06-t*.12,an).rotation.z=s*-.15}
    const tl=P(0,.18,.68,body);u.tail=tl;B(.14,.08,.3,c,0,0,.12,tl);B(.13,.07,.28,0xffffff,0,-.04,.13,tl);
    for(const sx of[-.16,.16])for(const sz of[-.52,.52]){const l=P(sx,-.22,sz,body);B(.11,.5,.11,c,0,-.25,0,l);const lo=P(0,-.5,0,l);B(.08,.48,.08,c,0,-.24,0,lo);B(.09,.08,.11,0x2a2018,0,-.5,-.01,lo);u.legs.push([l,lo,sz<0])}}
  else if(k==='cat'){// channel catfish riding a little red wagon with a water tank: forked tail, whiskers, spotted gray-blue
    const wg=P(0,0,0);u.wagon=wg;B(1.2,.28,1.8,0xc81e1e,0,.42,0,wg);B(1.24,.06,1.84,0xe23a3a,0,.57,0,wg);u.wheels=[];
    for(const sx of[-.64,.64])for(const sz of[-.6,.6]){const w=new THREE.Mesh(new THREE.CylinderGeometry(.24,.24,.1,14),M(0x222222));w.rotation.z=Math.PI/2;w.position.set(sx,.24,sz);wg.add(w);const hub=B(.11,.08,.08,0xdddddd,sx*1.04,.24,sz,wg);u.wheels.push(w)}
    const hd=B(.06,.06,.8,0x555555,0,.32,-1.25,wg);hd.rotation.x=.5;B(.4,.06,.06,0x555555,0,.15,-1.6,wg);
    B(1.1,.8,1.7,0x5fb6e8,0,.98,0,wg,.35);B(1.12,.04,1.72,0xbfe6ff,0,1.32,0,wg,.6);
    const f=P(0,.95,0,wg);u.fish=f;S(.22,0x6e7f8c,0,0,-.15,1.1,.9,2.4,f);S(.17,0xdfe4e8,0,-.09,-.15,1,.6,2.1,f);for(let i=0;i<7;i++)S(.035,0x2a2f33,(i%2?.15:-.15)+(i%3-1)*.03,.1,-.5+i*.12,1,1,1,f);
    B(.03,.18,.25,0x5a6a78,0,.24,-.25,f);S(.18,0x6e7f8c,0,0,-.66,1.2,.8,1,f);for(const s of[-1,1]){S(.035,0x111111,s*.17,.05,-.7,1,1,1,f);for(const yy of[0,-.09]){const wh=B(.02,.02,.45,0x3a3a3a,s*.2,-.04+yy,-.82,f);wh.rotation.y=s*.6;wh.rotation.x=yy?.35:0}}
    const tl=P(0,0,.42,f);u.tail=tl;B(.04,.12,.3,0x5a6a78,0,0,.1,tl);B(.03,.35,.2,0x5a6a78,0,.14,.28,tl).rotation.x=.5;B(.03,.35,.2,0x5a6a78,0,-.14,.28,tl).rotation.x=-.5}
  else if(k==='crane'){// sandhill crane: gray body, long neck, red crown, legs trailing, broad wings with dark tips
    const body=P(0,1.5,0);u.body=body;S(.34,0x9c9a96,0,0,0,.9,.85,1.7,body);S(.26,0xa8815c,0,.1,.22,1,.7,1.3,body);const tl=P(0,.02,.62,body);B(.42,.1,.36,0x8a8884,0,0,.05,tl);u.tail=tl;
    const nk=P(0,.12,-.5,body);u.neck=nk;const n=B(.11,.12,.95,0xa3a19d,0,.2,-.42,nk);n.rotation.x=.42;const hd=P(0,.42,-.88,nk);u.head=hd;S(.12,0xb4b2ae,0,0,0,1,1,1.25,hd);S(.1,0xc8202c,0,.05,-.05,1,.75,1.1,hd);B(.05,.05,.42,0x4a463e,0,-.02,-.3,hd);
    for(const s of[-1,1]){S(.025,0x111111,s*.09,.02,-.08,1,1,1,hd);const w=P(s*.25,.1,-.05,body);B(1.15,.05,.62,0xa09e9a,s*.58,0,.05,w);B(.55,.05,.5,0x3e3c3a,s*1.36,0,.08,w);u.wings.push([w,s]);const l=P(s*.1,-.18,.3,body);B(.045,.045,1.1,0x2a2826,0,0,.55,l);u.legs.push(l)}}
  else if(k==='bison'){// bison: high shoulder hump, dark woolly head and beard, short curved horns, small hindquarters
    const body=P(0,1.45,0);u.body=body;B(.95,1.05,1.1,0x5a3a20,0,.12,-.32,body);S(.62,0x4a2f1a,0,.52,-.4,.85,.75,1.05,body);B(.8,.8,1.2,0x6b4626,0,-.02,.6,body);const nk=P(0,.02,-.95,body);u.neck=nk;const hd=P(0,-.05,-.2,nk);u.head=hd;
    B(.62,.72,.62,0x2e1c10,0,0,0,hd);B(.36,.34,.3,0x1e120a,0,-.18,-.42,hd);B(.22,.34,.16,0x1e120a,0,-.5,-.18,hd);for(const s of[-1,1]){S(.045,0xffffff,s*.3,.06,-.2,1,1,1,hd);S(.03,0x111111,s*.32,.06,-.22,1,1,1,hd);const h=B(.09,.28,.09,0xd8ccb0,s*.38,.36,.02,hd);h.rotation.z=s*-.45}
    const tl=P(0,.25,1.2,body);u.tail=tl;B(.07,.6,.07,0x3a2414,0,-.3,.02,tl);for(const sx of[-.28,.28])for(const sz of[-.55,.75]){const l=P(sx,-.38,sz,body);B(.24,.5,.24,0x3a2414,0,-.22,0,l);const lo=P(0,-.45,0,l);B(.16,.5,.16,0x2a1a0e,0,-.24,0,lo);u.legs.push([l,lo,sz<0])}}
  else {// ornate box turtle: domed dark shell with yellow lines radiating from each scute, yellow-flecked head and legs
    const body=P(0,.32,0);u.body=body;S(.62,0x3a2a14,0,.1,0,1,.62,1.15,body);S(.6,0xd8b84a,0,-.07,0,1,.18,1.08,body);
    for(let i=0;i<5;i++)for(const s of[-1,1]){if(i===0&&s>0)continue;const sx=i?s*.28:0,sz=-.42+i*.21;for(let r=0;r<6;r++){const a=r/6*Math.PI*2,l=B(.025,.02,.16,0xf2d24a,0,0,0,body);const nx=sx+Math.cos(a)*.08,nz=sz+Math.sin(a)*.08,ny=.1+.36*Math.sqrt(Math.max(0,1-(nx*nx)/.39-(nz*nz)/.51));l.position.set(nx,ny,nz);l.rotation.y=-a+Math.PI/2;l.rotation.z=nx*.9}}
    const hd=P(0,0,-.62,body);u.head=hd;S(.15,0x5a4a28,0,0,-.08,1,.9,1.3,hd);for(const sx of[-.08,.04,.1])S(.03,0xf2d24a,sx,.08,-.12,1,1,1,hd);for(const s of[-1,1])S(.035,0xc23a1a,s*.12,.04,-.18,1,1,1,hd);
    for(const sx of[-.42,.42])for(const sz of[-.42,.42]){const l=P(sx,-.08,sz,body);S(.12,0x5a4a28,0,-.06,0,1.1,.7,1.3,l);S(.03,0xf2d24a,0,0,-.08,1,1,1,l);u.legs.push(l)}
    const tl=B(.08,.06,.16,0x5a4a28,0,-.06,.66,body)}
  return g}
// animate a racer: legs in gait, wings flapping or buzzing, tails wagging, and special moves while paused or boosting
function pxAnim(q,now,run){const u=q.g.userData;if(!u)return;const t=now*.001,i=q.i,e=q.q,b=e.go>0&&run,p=!run||e.stop>0;
  if(u.k==='lark'){const f=p?0:Math.sin(t*(b?38:26)+i)*.9;for(const [w,s] of u.wings)w.rotation.z=s*(p?-.05:f*.8);u.body.rotation.x=p?-.25:Math.sin(t*3+i)*.08;u.beak.rotation.x=p?.12+Math.abs(Math.sin(t*14))*.35:.12;u.head.rotation.x=p?-.45:0;u.tail.rotation.x=-.25+(p?Math.sin(t*6)*.25:0);u.legs.forEach((l,k)=>l.rotation.x=p?0:.6)}
  else if(u.k==='bee'){for(const [w,s] of u.wings)w.rotation.z=s*(Math.sin(t*90+i)*.6);u.abdomen.rotation.x=Math.sin(t*(p?9:4)+i)*(p?.25:.1);u.body.rotation.z=Math.sin(t*2+i)*.12;u.body.position.y=.75+(p?-.3+Math.sin(t*5)*.05:Math.sin(t*6+i)*.08);u.legs.forEach((l,k)=>l.rotation.x=.4+Math.sin(t*12+k)*.2)}
  else if(u.k==='crane'){const f=p?.25:Math.sin(t*(b?9:6)+i)*.75;for(const [w,s] of u.wings)w.rotation.z=s*(p?.5+Math.sin(t*7)*.35:f*.7);u.body.position.y=1.5+(p?Math.abs(Math.sin(t*5))*.8:Math.sin(t*6+i)*.12);u.body.rotation.x=p?.2:0;u.head.rotation.x=p?Math.sin(t*7)*.4:0;u.legs.forEach(l=>l.rotation.x=p?1.3:0)}
  else if(u.k==='mam'){const sp=p?0:b?13:8,m=u.m;m.legs.forEach((l,k)=>{l.rotation.x=Math.sin(t*sp+(k%3?0:Math.PI))*(b?.7:.45)});m.seg.forEach((s,k)=>s.rotation.x=.12*Math.sin(t*2.2+k*.6)+(p?.28:0));m.fl.visible=p;u.body.position.y=p?0:Math.abs(Math.sin(t*sp))*(b?.35:.12)}
  else if(u.k==='bison'){const sp=p?0:b?15:10,ph=t*sp+i;u.legs.forEach(([l,lo,fr],k)=>{const sw=Math.sin(ph+(fr?0:Math.PI)+(k%2)*.5);l.rotation.x=p?-1.2:sw*(b?.8:.5);lo.rotation.x=p?1.4:Math.max(0,-Math.cos(ph+(fr?0:Math.PI)))*.8});u.body.position.y=p?.75:1.45+Math.abs(Math.sin(ph))*(b?.32:.1);u.body.rotation.z=p?Math.sin(t*5)*.9:0;u.neck.rotation.x=p?.2:.1+Math.sin(ph)*.06;u.tail.rotation.x=b?-1.1:Math.sin(t*4)*.2}
  else if(u.k==='deer'){const sp=p?0:b?16:11,ph=t*sp+i;u.legs.forEach(([l,lo,fr],k)=>{const off=(fr?0:Math.PI)+(k%2)*.4,sw=Math.sin(ph+off);l.rotation.x=p?0:sw*(b?.9:.6);lo.rotation.x=p?0:Math.max(0,-Math.cos(ph+off))*(b?1.1:.8)});
    u.body.position.y=1.3+(p?0:Math.abs(Math.sin(ph))*(b?.45:.15));u.body.rotation.x=p?0:Math.sin(ph)*(b?.18:.06);u.neck.rotation.x=p?-.35:.1;u.head.rotation.y=p?Math.sin(t*3)*.6:0;u.tail.rotation.x=p||b?-1.2+Math.sin(t*20)*.15:-.1}
  else if(u.k==='cat'){for(const w of u.wheels)w.rotation.x=0;u.wheels.forEach(w=>w.rotation.y=(e.s||0)*1.5);u.tail.rotation.y=Math.sin(t*(b?14:6)+i)*(b?.7:.4);u.fish.rotation.y=Math.sin(t*(b?14:6)+i+1.6)*.12;u.fish.position.y=.95+(b?Math.abs(Math.sin(t*7))*.25:0);u.wagon.rotation.z=p?0:Math.sin(t*9+i)*.03}
  else {const sp=p?0:b?9:5;u.legs.forEach((l,k)=>{l.rotation.x=Math.sin(t*sp+(k%3?0:Math.PI))*.5;l.rotation.y=Math.sin(t*sp+k)*.3});u.head.position.z=-.62-(p?-.12:0)+Math.sin(t*1.5+i)*.05;u.head.rotation.y=Math.sin(t*.8+i)*.3;u.body.rotation.z=Math.sin(t*sp)*.04}}
function pxDirector(kind,x,z,ang){const g=new THREE.Group(),M=col=>new THREE.MeshLambertMaterial({color:col}),B=(w,h,d,col,px,py,pz)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),M(col));m.position.set(px,py,pz);g.add(m)};
  const c=kind==='fox'?0xd2691e:0x8a8a8a;B(.5,.5,1,c,0,.55,0);B(.45,.4,.45,c,0,.95,-.55);B(.12,.12,.2,0x222222,0,.92,-.85);if(kind==='fox'){B(.25,.25,.8,c,0,.6,.8);B(.2,.2,.2,0xffffff,0,.6,1.2)}else{B(.47,.14,.47,0x222222,0,1,-.56);for(let i=0;i<4;i++)B(.22,.22,.18,i%2?0x222222:0xaaaaaa,0,.6,.55+i*.18)}
  B(.06,1.6,.06,0x5a4a3a,.45,1.3,-.2);const fc=document.createElement('canvas');fc.width=64;fc.height=48;const cx=fc.getContext('2d');if(kind==='fox'){cx.fillStyle='#2fa84f';cx.fillRect(0,0,64,48)}else for(let i=0;i<8;i++)for(let j=0;j<6;j++){cx.fillStyle=(i+j)%2?'#111':'#fff';cx.fillRect(i*8,j*8,8,8)}
  const fl=new THREE.Mesh(new THREE.PlaneGeometry(.8,.6),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(fc),side:THREE.DoubleSide}));fl.position.set(.85,1.9,-.2);g.add(fl);g.userData.flag=fl;
  g.position.set(x,hAt(x,z),z);g.rotation.y=ang;scene.add(g);return g}
// ---- what a mix-up looks like and what gets said about it
const PXM={
 devil:{em:'🌪️',t:o=>`Dust devil! The ${o.a} and the ${o.b} traded places.`,n:'riding a dust devil',st:'rode a dust devil',fx:o=>{for(const w of o.w)pxFxDevil(w)}},
 ball:{em:'🏐',t:o=>`A giant volleyball bonked the ${o.a}.`,n:'bonked by a volleyball',st:'took a volleyball to the head',fx:o=>pxFxBall(o.w[0])},
 kolache:{em:'🍒',t:o=>`Free kolaches! The ${o.a} is on a sugar rush.`,n:'sugar rush!',st:'ran on kolaches',fx:o=>pxFxTreat(o.w[0])},
 hydrant:{em:'💦',t:()=>'Somebody opened a hydrant. The catfish is thrilled.',n:'back in the water!',st:'found an open hydrant',fx:o=>pxFxWater(o.w[0])},
 wrong:{em:'↩️',t:o=>`Wrong turn! The ${o.a} is running backward.`,n:'going the wrong way',st:'ran the wrong way for a bit',fx:o=>pxFxSign(o.w[0])},
 geese:{em:'🦆',t:o=>`Geese on the trail. Nobody argues with geese, so the ${o.a} waits.`,n:'waiting on the geese',st:'waited on the geese',fx:o=>pxFxGeese(o.w[0])},
 corn:{em:'🌽',t:o=>`The ${o.a} cut through the corn.`,n:'somewhere in the corn',st:'cut through the corn',fx:o=>pxFxCorn(o.w[0])},
 gust:{em:'💨',t:o=>{const g=Math.round(PX.cfg.wind.gust*2.237);return `A ${g} mph gust, right ${o.up>0?'at their backs':'in their faces'}.`},fx:()=>pxFxGust()}};
function pxHear(o,quiet){const w=o.who.map(q=>PX.racers[q.i]);
  if(o.type==='own'){const t=o.kind==='stop'?w[0].r.st:w[0].r.go;w[0].note=t[0];w[0].story=t[1];return}
  if(o.type==='home'){const p=w[0].q.fin;w[0].note='';if(quiet)return;if(p===1)pxFxConfetti();PX.say=p===1?`Raccoon: The ${w[0].r.s} takes it!`:`Raccoon: The ${w[0].r.s} is home, ${['','','second','third','fourth','fifth','sixth'][p]}.`;PX.sayT=performance.now();return}
  const M=PXM[o.type];if(M.n)for(const x of w){x.note=M.n;x.story=M.st}if(quiet)return;
  // a swap carries both of them through the air instead of blinking from one spot to the other
  if(o.type==='devil'&&!PX.calm)for(const x of w)x.jump={x:x.g.position.x,y:x.g.position.y,z:x.g.position.z,k:0};
  const t=M.t({a:w[0].r.s,b:w[1]&&w[1].r.s,up:o.up});pxToast(M.em,t);PX.say=t;PX.sayT=performance.now();M.fx({w})}
function pxToast(em,t,ms){pxCss();let e=$('pxToast');if(!e){e=document.createElement('div');e.id='pxToast';e.setAttribute('role','status');document.body.appendChild(e)}e.innerHTML=`<span aria-hidden="true">${em}</span><b>${esc(t)}</b>`;e.classList.remove('pop');void e.offsetWidth;e.classList.add('pop');clearTimeout(PX.tt);PX.tt=setTimeout(()=>{const q=$('pxToast');if(q)q.remove()},ms||3200)}
// ---- small shows that ride along with a racer. Each is a group, a length in seconds and what to do as it runs from 0 to 1
function pxFx(g,secs,fn){scene.add(g);PX.fx.push({g,secs,fn,k:0})}
const pxMat=(c,o)=>new THREE.MeshLambertMaterial({color:c,emissive:c,emissiveIntensity:.3,transparent:o!==undefined,opacity:o===undefined?1:o,depthWrite:o===undefined,side:THREE.DoubleSide}),pxB=(g,w,h,d,m,x,y,z)=>{const o=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);o.position.set(x,y,z);g.add(o);return o};
const pxOn=(g,w,f,up)=>{const a=w.a||0,s=PX.sc;g.position.set(w.g.position.x+Math.sin(a)*(f||0)*s,w.g.position.y+(up||0)*s,w.g.position.z+Math.cos(a)*(f||0)*s);g.rotation.y=a+Math.PI;g.scale.setScalar(s)};
function pxFree(g){scene.remove(g);g.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material&&!o.material.map)o.material.dispose()})}
function pxFxStep(dt,now){for(let i=PX.fx.length-1;i>=0;i--){const f=PX.fx[i];f.k+=dt/f.secs;if(f.k>=1){pxFree(f.g);PX.fx.splice(i,1)}else f.fn(f.k,now)}}
function pxFxDevil(w){const g=new THREE.Group(),m=pxMat(0xc9a878,.42),R=[];for(let i=0;i<6;i++){const r=.5+i*.42,c=new THREE.Mesh(new THREE.CylinderGeometry(r+.36,r,1.25,18,1,true),m);c.position.y=.6+i*1.15;g.add(c);R.push(c)}const D=[],dm=pxMat(0x7a5c34);for(let i=0;i<14;i++)D.push(pxB(g,.16,.16,.16,dm,0,0,0));
  pxFx(g,1.9,(k,now)=>{pxOn(g,w);const s=Math.sin(Math.PI*Math.min(1,k*1.05));g.scale.multiplyScalar(.35+.75*s);m.opacity=.5*s;R.forEach((c,i)=>{c.rotation.y=now*.02+i;c.position.x=Math.sin(now*.008+i*.7)*.12*i;c.position.z=Math.cos(now*.007+i*.7)*.12*i});D.forEach((d,i)=>{const a=now*.014+i*1.3,h=(i*.53+now*.003)%6.5,r=.7+h*.42;d.position.set(Math.cos(a)*r,h,Math.sin(a)*r)})})}
function pxFxBall(w){const g=new THREE.Group(),b=new THREE.Mesh(new THREE.SphereGeometry(1.5,20,14),new THREE.MeshLambertMaterial({map:vbTexture(),emissive:0x442222}));g.add(b);
  pxFx(g,2,k=>{pxOn(g,w);if(k<.28){const u=k/.28;b.position.set(0,1.5+Math.abs(Math.sin(u*6))*1.4,-15*(1-u)-1.6)}else{const u=(k-.28)/.72;b.position.set(u*9,1.8+Math.sin(u*Math.PI)*8-u*.6,-1.6-u*4)}b.rotation.x+=.3})}
function pxFxTreat(w){const g=new THREE.Group(),K=[],d=pxMat(0xdca554),j=pxMat(0xb3122c);for(let i=0;i<3;i++){const c=new THREE.Group(),a=new THREE.Mesh(new THREE.CylinderGeometry(.62,.7,.34,18),d),f=new THREE.Mesh(new THREE.CylinderGeometry(.34,.34,.38,14),j);f.position.y=.04;c.add(a,f);g.add(c);K.push(c)}
  pxFx(g,1.7,(k,now)=>{pxOn(g,w);K.forEach((c,i)=>{const u=Math.min(1,Math.max(0,k*2.2-i*.35)),a=now*.005+i*2.1;c.visible=u<1;c.position.set(Math.cos(a)*1.7*(1-u),3.6-2.4*u,Math.sin(a)*1.7*(1-u));c.rotation.set(.7,a,0);c.scale.setScalar(1-.6*u)})})}
function pxFxWater(w){const g=new THREE.Group(),r=pxMat(0xd5202c),h=new THREE.Group();const c=new THREE.Mesh(new THREE.CylinderGeometry(.34,.4,1.3,12),r);c.position.y=.65;h.add(c);const t=new THREE.Mesh(new THREE.SphereGeometry(.36,12,8),r);t.position.y=1.35;h.add(t);pxB(h,1.1,.3,.3,r,0,.85,0);h.position.set(-2.3,0,-1);g.add(h);
  const n=46,m=new THREE.InstancedMesh(new THREE.SphereGeometry(.14,6,5),pxMat(0x9fdcff,.85),n);m.frustumCulled=false;g.add(m);pxFx(g,3,(k,now)=>{pxOn(g,w);for(let i=0;i<n;i++){const u=(i/n+now*.0011)%1,s=((i*7)%11)/11-.5;lP.set(-2.1+u*4.4,.95+Math.sin(u*Math.PI)*(2.3+s),-1+s*2.6*u);lQ.identity();lS.setScalar(k>.85?(1-k)/.15:1);lM.compose(lP,lQ,lS);m.setMatrixAt(i,lM)}m.instanceMatrix.needsUpdate=true})}
function pxFxSign(w){const g=new THREE.Group(),cv=document.createElement('canvas');cv.width=256;cv.height=160;const c=cv.getContext('2d');c.fillStyle='#c8102e';c.fillRect(0,0,256,160);c.strokeStyle='#fff';c.lineWidth=10;c.strokeRect(9,9,238,142);c.fillStyle='#fff';c.textAlign='center';c.font='800 58px system-ui,sans-serif';c.fillText('WRONG',128,72);c.fillText('WAY',128,130);
  const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;const s=new THREE.Mesh(new THREE.PlaneGeometry(2.7,1.7),new THREE.MeshBasicMaterial({map:tx,side:THREE.DoubleSide}));s.position.y=3.9;pxB(g,.12,3.2,.12,pxMat(0x9aa0a6),0,1.6,0);g.add(s);pxFx(g,1.7,k=>{pxOn(g,w,1.2);g.position.x+=Math.cos(w.a)*2*PX.sc;g.position.z-=Math.sin(w.a)*2*PX.sc;const b=k<.12?k/.12:k>.9?(1-k)/.1:1;g.scale.multiplyScalar(Math.max(.01,b));s.rotation.y=Math.sin(k*22)*.18})}
function pxFxGeese(w){const g=new THREE.Group(),L=[],br=pxMat(0x7a6a56),bk=pxMat(0x15130f),wh=pxMat(0xf4f1ea);for(let i=0;i<4;i++){const o=new THREE.Group(),b=new THREE.Mesh(new THREE.SphereGeometry(.42,10,8),br);b.scale.set(.8,.75,1.35);b.position.y=.72;o.add(b);const n=pxB(o,.15,.75,.15,bk,0,1.28,.42);n.rotation.x=.15;const h=new THREE.Mesh(new THREE.SphereGeometry(.17,8,6),bk);h.position.set(0,1.7,.52);o.add(h);pxB(o,.3,.1,.12,wh,0,1.62,.5);pxB(o,.08,.07,.22,bk,0,1.68,.74);pxB(o,.05,.4,.05,bk,-.13,.2,0);pxB(o,.05,.4,.05,bk,.13,.2,0);const W=[];for(const s of[-1,1]){const q=new THREE.Group();q.position.set(s*.3,.85,0);pxB(q,.8,.05,.5,br,s*.4,0,0);o.add(q);W.push([q,s])}o.position.set((i-1.5)*1.35,0,-3.4+(i%2)*.7);g.add(o);L.push([o,W])}
  pxFx(g,2.3,(k,now)=>{pxOn(g,w);const fly=Math.max(0,(k-.66)/.34);L.forEach(([o,W],i)=>{o.position.y=fly*fly*13;o.position.x=(i-1.5)*(1.35+fly*3);o.rotation.x=fly?-.3:Math.sin(now*.012+i)*.09;for(const [q,s] of W)q.rotation.z=s*(fly?Math.sin(now*.035+i)*.8:1.25+Math.sin(now*.02+i)*(i%2?.1:.45))})})}
function pxFxCorn(w){const g=new THREE.Group(),gr=pxMat(0x5f9a34),ye=pxMat(0xf2c530),L=[];for(let i=0;i<26;i++){const c=new THREE.Group(),h=2.6+((i*7)%5)*.22;pxB(c,.1,h,.1,gr,0,h/2,0);for(const s of[-1,1]){const l=pxB(c,1,.05,.2,gr,s*.42,h*.62,0);l.rotation.z=s*.6}pxB(c,.2,.52,.2,ye,.16,h*.55,.08);c.position.set(((i%5)-2)*.95+(i%2)*.3,0,((i/5|0)-2.4)*1.15);g.add(c);L.push(c)}
  pxFx(g,1.9,(k,now)=>{pxOn(g,w);const s=k<.15?k/.15:k>.85?(1-k)/.15:1;g.scale.y*=Math.max(.02,s);L.forEach((c,i)=>{c.rotation.z=Math.sin(now*.018+i*1.7)*.22;c.rotation.x=Math.cos(now*.021+i)*.16})})}
function pxFxGust(){const W=PX.cfg.wind,ux=W.x/W.ms,uz=W.z/W.ms,g=new THREE.Group(),m=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.5,depthWrite:false,side:THREE.DoubleSide}),L=[];for(let i=0;i<20;i++){const o=new THREE.Mesh(new THREE.PlaneGeometry(9+(i%4)*3,.42),m);o.rotation.x=-1;const q=new THREE.Group();q.add(o);g.add(q);L.push(q)}
  pxFx(g,2.4,k=>{const w=pxWho(),s=PX.sc;g.position.copy(w.g.position);g.scale.setScalar(s);g.rotation.y=Math.atan2(ux,uz)-Math.PI/2;m.opacity=.55*Math.sin(Math.PI*k);L.forEach((q,i)=>{const u=((i*.37+k*2.1)%1)-.5;q.position.set(u*44,1.2+(i%5)*1.5+Math.sin(k*9+i)*.4,((i*5)%20-9.5)*1.25)})})}
function pxFxConfetti(){const [x,z,a]=pxAt(PX.goal),n=mobile?70:130,g=new THREE.InstancedMesh(new THREE.PlaneGeometry(.34,.5),new THREE.MeshBasicMaterial({color:0xffffff,side:THREE.DoubleSide}),n),c=new THREE.Color(),P=[...'ffe14a,ff7b6b,62b8ff,7be07b,ffffff,e41c38'.split(',')];g.frustumCulled=false;const V=[];for(let i=0;i<n;i++){c.set('#'+P[i%P.length]);g.setColorAt(i,c);V.push([(Math.random()-.5)*9,7+Math.random()*9,(Math.random()-.5)*9,Math.random()*6])}
  pxFx(g,4,(k,now)=>{const t=k*4,s=PX.sc;g.position.set(x,hAt(x,z),z);g.scale.setScalar(s);g.rotation.y=a;for(let i=0;i<n;i++){const v=V[i],e=Math.min(t,1.1);lP.set(v[0]*(.3+Math.min(1,t)),Math.max(.1,v[1]*e-3.4*e*e-Math.max(0,t-1.1)*2.6),v[2]*(.3+Math.min(1,t)));lE.set(now*.004+v[3],now*.006+v[3],0);lQ.setFromEuler(lE);lS.setScalar(k>.85?(1-k)/.15:1);lM.compose(lP,lQ,lS);g.setMatrixAt(i,lM)}g.instanceMatrix.needsUpdate=true})}
// racers light up a little after dark
function pxGlow(m){m.emissive=m.color.clone();m.emissiveIntensity=.12;PX.glow.add(m);return m}
// ---- the race camera. It rides with whoever it is told to follow, turns with the trail and looks a little ahead.
// Grab the map and it lets go; let go of the map and it catches up. A turn, a tilt or a zoom of your own is kept.
const PXC={m:'me',i:0,ox:0,oz:0,y:0,az:0,el:24,d:430,lt:null,la:0,le:0,ld:0,held:-1e9,hand:-1e9,P:{},m0:'me',adopt:false};
for(const [el,ev] of [[canvas,'pointerdown'],[canvas,'wheel'],[$('nav'),'pointerdown'],[$('nav'),'pointermove'],[$('knobs'),'input']])el.addEventListener(ev,()=>{PXC.hand=performance.now()},{passive:true});
const pxPref=()=>PXC.P[PXC.m]||(PXC.P[PXC.m]={f:1,el:null,ua:0});
const pxTurn=(a,b)=>{const d=(b-a)%360;return d>180?d-360:d<-180?d+360:d};
function pxLead(){let b=null;for(const w of PX.racers)if(!b||w.q.s>b.q.s||(w.q.fin&&b.q.fin&&w.q.fin<b.q.fin))b=w;return b}
function pxWho(){return PXC.m==='lead'||(PXC.m==='fin'&&PXC.m0==='lead')?pxLead():PXC.m==='one'?PX.racers[PXC.i]||PX.racers[PX.pick]:PX.racers[PX.pick]||PX.racers[0]}
// the zoom buttons, a double-click and the like change how far back the camera rides instead of stopping it
function pxZoom(f){if(!PX.on||!PXC.lt||PXC.m==='fin')return false;const p=pxPref();p.f=Math.max(.16,Math.min(12,p.f*f));dirty=true;return true}
function pxCam(now,dt){const t=controls.target;if(!PX.racers.length||fly||walk.on||ride||NSKY.on||pan||panV||(g2&&!g2.sp)){if(pan||panV||g2)PXC.held=now;if(g2)PXC.adopt=true;PXC.lt=null;return}
  const v=viewAngles(),hand=now-PXC.hand<700||ptrs.size>0||navHold,p=pxPref(),k=r=>PX.calm&&r<9?1:1-Math.exp(-dt*r);let x,z,h=null,d0,e0=24,ahead=0;
  if(PXC.m==='all'){let a=1e9,b=1e9,c=-1e9,e=-1e9;const L=PX.racers.filter(w=>!w.q.fin);for(const w of L.length?L:PX.racers){const q=w.g.position;a=Math.min(a,q.x);c=Math.max(c,q.x);b=Math.min(b,q.z);e=Math.max(e,q.z)}x=(a+c)/2;z=(b+e)/2;d0=Math.min(14000,Math.max(620,Math.hypot(c-a,e-b)*1.32+430));e0=50}
  else if(PXC.m==='fin'){const q=pxAt(PX.goal);x=q[0];z=q[1];h=q[2]/RD-68;d0=300;e0=12}
  else{const w=pxWho(),s=w.q.s,A=pxAt(Math.max(0,s-70)),B=pxAt(Math.min(PX.goal,s+330));x=w.g.position.x;z=w.g.position.z;if(Math.hypot(B[0]-A[0],B[1]-A[1])>25)h=Math.atan2(B[0]-A[0],B[1]-A[1])/RD;d0=mobile?500:430;ahead=mobile?-.2:.13}
  // before the start the camera faces the racers, then it swings around behind them
  const T=(now-PX.t0)/1000,front=PX.t0&&T<2.6&&PXC.m!=='all'&&!PX.calm?148:0;
  if(PXC.lt&&hand){const dx=t.x-PXC.lt[0],dz=t.z-PXC.lt[1];if(Math.hypot(dx,dz)>1){PXC.ox+=dx;PXC.oz+=dz;PXC.held=now}const da=pxTurn(PXC.la,v.az);if(Math.abs(da)>.05){p.ua+=da;PXC.az+=da}if(Math.abs(v.el-PXC.le)>.05){p.el=v.el;PXC.el=v.el}if(Math.abs(v.d/PXC.ld-1)>.002){p.f*=v.d/PXC.ld;PXC.d=v.d}}
  else if(!PXC.lt){PXC.ox=t.x-x;PXC.oz=t.z-z;PXC.y=t.y;PXC.az=v.az;PXC.el=v.el;PXC.d=v.d;if(PXC.adopt){p.f=v.d/d0;p.el=v.el;if(h!==null)p.ua=pxTurn(h+180,v.az);PXC.adopt=false}}
  const dW=Math.max(70,Math.min(20000,d0*p.f)),eW=p.el===null?e0:p.el;PXC.d*=Math.exp(Math.log(dW/PXC.d)*k(1.7));PXC.el+=(eW-PXC.el)*k(1.8);
  if(h!==null&&!(PX.calm&&PXC.lt))PXC.az+=pxTurn(PXC.az,h+180+p.ua+front)*k(front?6:1.55);
  const hd=$('pxHud'),side=innerWidth>760&&hd&&!hd.classList.contains('min')?Math.min(.2,150/innerWidth*1.25):0,sa=PXC.az*RD,hr=(h===null?0:h)*RD,ax=Math.sin(hr)*ahead*dW-Math.cos(sa)*side*dW,az=Math.cos(hr)*ahead*dW+Math.sin(sa)*side*dW,q=now-PXC.held>650?k(2.9):0;PXC.ox+=(ax-PXC.ox)*q;PXC.oz+=(az-PXC.oz)*q;
  const tx=clX(x+PXC.ox),tz=clZ(z+PXC.oz);PXC.y+=(hAt(tx,tz)+PX.sc*(PXC.m==='all'?0:1.1)-PXC.y)*k(9);
  const a=PXC.az*RD,e=PXC.el*RD;t.set(tx,PXC.y,tz);camera.position.set(tx+PXC.d*Math.sin(a)*Math.cos(e),PXC.y+PXC.d*Math.sin(e),tz+PXC.d*Math.cos(a)*Math.cos(e));
  const g=hAt(camera.position.x,camera.position.z)+7;if(camera.position.y<g)camera.position.y=g;camera.lookAt(t);PXC.lt=[t.x,t.z];const n=viewAngles();PXC.la=n.az;PXC.le=n.el;PXC.ld=n.d}
function pxFollow(m,i){if(m==='one'&&i===PX.pick)m='me';PXC.m=m;if(i!==undefined)PXC.i=i;PX.ph=0;pxHudBtns()}
const PXSAY={start:['Fox: Racers, take your marks!','Fox: Remember, it is not a race, it is a Prix.','Fox: Nobody eats anybody today.'],
 mid:['Raccoon: I can see the whole field from this trash can.','Fox: The turtle has a culvert map. Unbelievable.','Raccoon: Somebody dropped a roller dog at mile two. Investigating.','Fox: I have seen closer races. I have not seen stranger ones.','Raccoon: The catfish is asking for a hose.','Fox: If you are cheering, cheer louder. They can hear you.']};
async function pxStart(){try{if(!await pxReady())throw 0}catch(e){showCard('The Prix is not ready','The trails or the city limits did not load. Try again in a moment.');return}
  pxEnd(true);closeSheet();hideCard();stopTour();panV=null;if(CORE.on)coreSet(false);if(PX.pick===5)PX.wild=true;
  const C=pxCfg(),L=C.goal,wild=PX.wild?pxPick():-1;PX.goal=L;PX.S=pxNew(wild);Object.assign(PX,{on:true,done:false,spd:1,cT:0,mT:0,ph:0,phd:false,t0:0,last:0,sc:14,hist:[],ol:null,gn:-1});
  // practice races with this exact field give the odds at the start line
  {const w=PX.S.R.map(()=>0),n=mobile?160:360;for(let i=0;i<n;i++){const S=pxNew(wild),q=pxOne(S);if(q)w[q.i]++}PX.od0=w.map(v=>v/n);PX.odds=PX.od0.slice();PX.low=PX.od0.map(o=>({o,left:L}));PX.hist=[{t:0,o:PX.od0}]}
  PX.racers=PX.S.R.map((q,i)=>{const r=PX.R[q.ri],g=pxMesh(r.k,r.c),me=i===PX.pick,hue=new THREE.Color(r.hue);scene.add(g);
    const disc=new THREE.Mesh(me?new THREE.RingGeometry(1.4,1.68,40):new THREE.CircleGeometry(1.35,28),new THREE.MeshBasicMaterial({color:me?0xffd34d:hue,transparent:true,opacity:me?.8:.28,depthWrite:false,side:THREE.DoubleSide}));disc.rotation.x=-Math.PI/2;disc.position.y=.09;disc.renderOrder=7;
    const tr=new THREE.Group(),tm=new THREE.MeshBasicMaterial({color:hue,transparent:true,opacity:.55,depthWrite:false});for(const [x,y,l] of [[-.55,.7,4.2],[0,1.15,5.6],[.55,.7,4.2]])pxB(tr,.13,.13,l,tm,x,y,1.4+l/2);tr.visible=false;const base=new THREE.Group();base.add(disc);scene.add(base);g.add(tr);
    return {r,i,q,g,base,tr,note:'',story:'',jump:null,a:undefined,lb:{t:r.n,sub:'',x:0,y:0,z:0,k:3,pri:me?4000:2500-i,near:0,far:30000}}});
  {const P=[];let a=null;for(let d=0;d<=L+14;d+=15){const [x,z]=pxRaw(Math.min(L,d)),b=[x,hAt(x,z)+1.8,z];if(a)P.push(...a,...b);a=b}const g=new LineSegmentsGeometry();g.setPositions(P);const m=new LineMaterial({color:0xffd36a,linewidth:mobile?3:4,transparent:true,opacity:.92,depthTest:false,worldUnits:false,fog:false});m.resolution.set(innerWidth,innerHeight);LM.lineMats.push(m);PX.line=new LineSegments2(g,m);PX.line.frustumCulled=false;PX.line.renderOrder=6;scene.add(PX.line)}
  const [sx,sz,sa]=pxAt(0),[fx,fz,fa]=pxAt(L),J='Jamaica North Trail at the south city limit',E=PX.len==='sprint'?'Jamaica North, before the turn to MoPac':'MoPac Trail where it leaves the city limits';PX.dir=[pxDirector('fox',sx+6,sz,sa),pxDirector('raccoon',fx+6,fz,fa+Math.PI)];
  const lb=(t,sub,x,z)=>({t,sub,x,y:hAt(x,z)+14,z,k:3,pri:3000,near:0,far:20000});PX.flb=[Object.assign(lb('START · Fox, race director',PX.rev?E:J,sx,sz),{far:2600}),lb('FINISH · Raccoon, race director',PX.rev?J:E,fx,fz)];
  // the wind that pushes them is drawn around them, even with the weather off
  PX.wn=null;if(!wxOn&&C.wind.ms>2.5){PX.wn={kmh:C.wind.kmh,gust:C.wind.gk,dir:C.wind.dir};setWind(PX.wn)}
  document.body.classList.add('racing');layoutCard();PXC.m='me';PXC.P={};PXC.lt=null;PXC.adopt=false;PXC.held=-1e9;PXC.hand=-1e9;PX.say=PXSAY.start[Math.random()*3|0];pxHudRace();
  if(wild>=0)pxToast(PX.R[wild].em,`The mystery racer is a ${PX.R[wild].n.toLowerCase().replace('american ','').replace('columbian ','')}!`,4200);
  flyTo(camTo(sx,sz,PX.calm?430:250,sa/RD+(PX.calm?180:-32),PX.calm?30:15),PX.calm?400:1500)}
function pxEnd(quiet){if(PX.line){const i=LM.lineMats.indexOf(PX.line.material);if(i>=0)LM.lineMats.splice(i,1);scene.remove(PX.line);PX.line.geometry.dispose();PX.line.material.dispose();PX.line=null}
  for(const w of PX.racers){pxFree(w.g);pxFree(w.base)}for(const d of PX.dir)scene.remove(d);for(const f of PX.fx)pxFree(f.g);PX.fx=[];PX.glow.clear();PX.racers=[];PX.dir=[];PX.on=false;PXC.lt=null;if(PX.wn){PX.wn=null;if(!wxOn)setWind(null)}
  for(const id of ['pxCount','pxToast'])if($(id))$(id).remove();{const h=$('pxHud');if(h&&!quiet)h.remove()}document.body.classList.remove('racing');layoutCard();if(!quiet)hideCard();dirty=true}
// a close finish runs in slow motion, seen from the side of the line
function pxPhoto(dt){const S=PX.S;if(PX.ph>0){PX.ph-=dt;if(PX.ph<=0||S.n>=2){PX.ph=0;PXC.m=PXC.m0;PXC.lt=null;return 1}return .3}
  if(PX.phd||S.n||PX.spd>=30)return 1;const L=S.R.slice().sort((a,b)=>b.s-a.s),a=L[0],b=L[1];if(b&&S.goal-a.s<S.goal*.013&&a.s-b.s<S.goal*.0045){PX.phd=true;PX.ph=7;if(!PX.calm){PXC.m0=PXC.m;PXC.m='fin';PXC.lt=null}pxToast('📸','Photo finish!',2600);return .3}return 1}
// the chance each one has of winning from right here: finish the race over and over from this moment and count
function pxLive(){const S=PX.S;if(S.n||S.t<=0)return;const O=PX.ol||(PX.ol={w:S.R.map(()=>0),n:0}),N=mobile?6:12;for(let i=0;i<N;i++){const q=pxOne(Object.assign({},S,{R:S.R.map(r=>Object.assign({},r))}));if(q)O.w[q.i]++;O.n++}
  if(O.n<(mobile?96:180))return;PX.odds=O.w.map(v=>v/O.n);PX.ol=null;PX.hist.push({t:S.t,o:PX.odds});PX.odds.forEach((o,i)=>{if(o<PX.low[i].o)PX.low[i]={o,left:S.goal-S.R[i].s}})}
function stepPX(now){if(!PX.on)return;const S=PX.S;if(!PX.t0){if(fly){pxDraw(now,.016,false);return}PX.t0=now;PX.last=now;PX.sayT=now}
  const dt=Math.min(.25,(now-PX.last)/1000);PX.last=now;const el=(now-PX.t0)/1000,go=el>3;pxCount(el);
  if(go&&!PX.done){if(!S.t){PX.say='Fox: And they are off!';PX.sayT=now}if(PX.spd>=30){for(let i=0;i<9000&&S.n<S.R.length;i++)pxTick(S,.1,o=>pxHear(o,true))}
    else{let t=dt*PX.spd*pxPhoto(dt);PX.cT-=dt;PX.mT-=dt;while(t>1e-4){const d=Math.min(.05,t);pxTick(S,d,pxHear);t-=d}pxLive()}}
  pxFxStep(dt,now);pxDraw(now,dt,go);pxCam(now,dt);
  if(!PX.done&&now-PX.sayT>6500){PX.sayT=now;PX.say=PXSAY.mid[Math.random()*PXSAY.mid.length|0]}
  if(go&&S.n===S.R.length&&!PX.done){PX.done=true;pxResults()}else if(!PX.done&&now-PX.cardT>200){PX.cardT=now;pxHudTick(el)}
  ambient=true;dirty=true}
function pxDraw(now,dt,go){const S=PX.S,n=PX.racers.length,d=camera.position.distanceTo(controls.target),want=Math.max(5,d/22);if(PX.t0)PX.sc+=(want-PX.sc)*Math.min(1,dt*3);else PX.sc=PX.calm?19:12;const sc=PX.sc,ny=U.uNight.value,ord=PX.racers.slice().sort((a,b)=>(a.q.fin||99)-(b.q.fin||99)||b.q.s-a.q.s);PX.ord=ord;
  if(Math.abs(ny-PX.gn)>.02){PX.gn=ny;for(const m of PX.glow)m.emissiveIntensity=.1+.5*ny}
  for(const w of PX.racers){const q=w.q,[x,z,a0]=pxAt(q.s),[x2,z2]=pxAt(q.s+25),ah=Math.hypot(x2-x,z2-z)>1?Math.atan2(x2-x,z2-z):a0;if(w.a===undefined)w.a=ah;w.a+=Math.atan2(Math.sin(ah-w.a),Math.cos(ah-w.a))*Math.min(1,dt*4);
    const lane=(w.i-(n-1)/2)*1.75*sc,run=go&&!q.fin&&q.wait<=0,fl=w.r.k==='lark'||w.r.k==='bee'||w.r.k==='crane';let px=x+Math.cos(w.a)*lane,pz=z-Math.sin(w.a)*lane,py=hAt(px,pz),lift=fl?(q.stop>0&&w.r.k!=='bee'?0:1.1*sc*.35+Math.sin(now*.006+w.i)*.12*sc):0,spin=0;
    if(w.jump){const j=w.jump;j.k+=dt/1.25;if(j.k>=1)w.jump=null;else{const e=j.k*j.k*(3-2*j.k),D=Math.hypot(px-j.x,pz-j.z);px=j.x+(px-j.x)*e;pz=j.z+(pz-j.z)*e;py=Math.max(hAt(px,pz),j.y+(py-j.y)*e)+Math.sin(Math.PI*j.k)*Math.min(420,D*.16+4*sc);spin=j.k*12}}
    w.g.position.set(px,py+lift,pz);w.g.rotation.y=w.a+Math.PI+spin+(q.back>0?Math.PI:0)+(q.stop>0&&/volleyball/.test(w.note)?Math.sin(now*.02)*.9:0);w.g.visible=!(q.hide>0&&!q.corn&&run);w.g.scale.setScalar(sc);
    w.base.position.set(px,(w.jump?hAt(px,pz):py)+.5,pz);w.base.scale.setScalar(sc*(w.i===PX.pick?1+.06*Math.sin(now*.006):1));w.tr.visible=run&&(q.go>0||q.hide>0);if(w.tr.visible)w.tr.scale.z=.8+.3*Math.sin(now*.03+w.i);pxAnim(w,now,run);
    const busy=q.stop>0||q.go>0||q.hide>0||q.back>0||q.slow>0;if(!busy&&w.note&&!q.fin)w.note='';const pos=ord.indexOf(w)+1,od=PX.odds?PX.odds[w.i]:0;w.lb.t=(w.i===PX.pick?'★ ':'')+w.r.em+' '+w.r.n;
    w.lb.sub=q.fin?PXN[q.fin]+' place':q.wait>0&&go?'starts in '+Math.ceil(q.wait)+' s':busy&&w.note?w.note:!go?'':PXN[pos]+(S.n?'':' · '+pxPct(od)+' to win');w.lb.x=px;w.lb.y=py+lift+2.7*sc;w.lb.z=pz;lifeLabels.push(w.lb)}
  for(const l of PX.flb)lifeLabels.push(l);for(const g of PX.dir)if(g.userData.flag)g.userData.flag.rotation.y=Math.sin(now*.008)*.6}
const PXN=['','1st','2nd','3rd','4th','5th','6th'],pxPct=v=>v<=0?'0%':v<.01?'<1%':v>.99&&v<1?'>99%':Math.round(100*v)+'%';
// ---- your part in it: cheer for your racer, or roll the dice for everybody
function pxCheer(){const w=PX.racers[PX.pick],q=w&&w.q;if(!w||PX.done||PX.S.t<=0||q.fin||q.wait>0||PX.cT>0)return;PX.cT=5;const r=Math.random();
  if(r<.62){q.stop=0;q.go=Math.max(q.go,2);q.gk=Math.max(q.gk,1.7);w.note='heard you cheering!';w.story='heard you cheering';pxToast('📣',`The ${w.r.s} heard you!`,2000)}else if(r<.85)pxToast('📣',`Too loud out there. The ${w.r.s} missed that one.`,2000);else{q.stop=1;q.go=0;w.note='waving at you';w.story='stopped to wave at you';pxToast('👋',`The ${w.r.s} stopped to wave at you.`,2000)}pxHudBtns()}
function pxRoll(){if(PX.done||PX.S.t<=0||PX.S.n>=3||PX.mT>0)return;PX.mT=7;if(!pxMix(PX.S,null,pxHear))pxToast('🎲','The dice came up empty.',1600);pxHudBtns()}
// ---- the race panel, the results and the setup sheet
function pxCss(){if($('pxCss'))return;const st=document.createElement('style');st.id='pxCss';st.textContent=`
body.racing #tools,body.racing #tbar,body.racing #hint,body.racing #title span,body.racing #title #wx,body.racing #title a,body.racing #title button,body.racing #cback,body.racing #bottom>:not(#row0),body.racing #row0>:not(#attr){display:none!important}body.racing{--barh:0px}
#pxHud{position:fixed;left:12px;bottom:calc(12px + env(safe-area-inset-bottom));max-height:calc(100vh - 84px);overflow:auto;width:min(348px,calc(100vw - 24px));background:var(--glass);border:1px solid var(--line);border-radius:14px;padding:10px 12px;backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);color:var(--ink);z-index:30;font-size:14px}
#pxHud .pxTop{display:flex;align-items:center;gap:8px;font-weight:700}#pxHud .pxTop span{margin-left:auto;font-weight:500;color:var(--dim);font-variant-numeric:tabular-nums}
#pxHud .pxIco{min-width:40px;min-height:40px;border-radius:10px;border:1px solid var(--line);background:transparent;color:var(--ink);font-size:16px;cursor:pointer}
#pxHud .pxSay{margin:6px 0 6px;color:var(--dim);font-style:italic;min-height:2.6em;line-height:1.3}
#pxHud .pxCap{display:flex;justify-content:space-between;font-size:11.5px;color:var(--dim);padding:0 7px 3px}
#pxHud ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:3px}
#pxHud li{display:flex}#pxHud li>button,#pxHud li>div{flex:1;min-width:0;display:grid;grid-template-columns:20px 24px minmax(0,1fr) auto;align-items:center;gap:2px 5px;padding:4px 7px;border-radius:9px;background:none;border:1px solid transparent;color:inherit;font:inherit;text-align:left}
#pxHud li>button{cursor:pointer;min-height:38px}#pxHud li>button:hover{background:rgba(255,255,255,.07)}#pxHud li.me>*{background:rgba(233,185,73,.16);border-color:rgba(233,185,73,.55)}#pxHud li.cam>button{border-color:#fff}
#pxHud li .pos{color:var(--dim);font-variant-numeric:tabular-nums}#pxHud li .nm{font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}#pxHud li .nt{color:var(--dim);font-size:11.5px;margin-left:6px}#pxHud li .od{font-size:13px;font-weight:700;font-variant-numeric:tabular-nums;min-width:38px;text-align:right}#pxHud li .od.up{color:#8be28b}#pxHud li .od.dn{color:#ff9d8f}
#pxHud li .bar{grid-column:3/-1;height:5px;border-radius:3px;background:rgba(255,255,255,.14);overflow:hidden}#pxHud li .bar i{display:block;height:100%;width:0;border-radius:3px;transition:width .25s linear}
#pxHud .pxBtns{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin-top:9px}#pxHud .pxBtns button{grid-column:span 2;min-height:42px;border-radius:10px;border:1px solid var(--line);background:rgba(255,255,255,.06);color:var(--ink);font:inherit;font-size:12.5px;line-height:1.15;cursor:pointer;padding:5px 6px}#pxHud .pxBtns button.big{grid-column:span 3;font-size:14px;font-weight:700;min-height:46px}
#pxHud .pxBtns button.on{border-color:var(--accent);color:var(--accent)}#pxHud .pxBtns button.pri{background:var(--accent);color:#111;font-weight:700;border-color:var(--accent)}#pxHud .pxBtns button.wide{grid-column:1/-1}#pxHud .pxBtns button:disabled{opacity:.5;cursor:default}
#pxHud.min .pxSay,#pxHud.min .pxCap,#pxHud.min ol,#pxHud.min .pxBtns{display:none}
#pxHud .pxHead{font-size:17px;font-weight:700;margin:4px 0 2px}#pxHud .pxNote{color:var(--dim);font-size:12.5px;margin-top:6px;line-height:1.35}#pxHud .pxChart{margin:8px 0 2px}#pxHud .pxChart svg{display:block;width:100%;height:78px}
#pxHud button:focus-visible,.pxPick:focus-visible,.pxSeg button:focus-visible,.pxGo:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
#pxCount{position:fixed;left:50%;top:21%;transform:translate(-50%,-50%);font-size:min(28vw,150px);font-weight:800;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.6),0 0 2px #000;pointer-events:none;z-index:31;font-variant-numeric:tabular-nums}
#pxToast{position:fixed;left:50%;top:calc(env(safe-area-inset-top) + 16px);transform:translateX(-50%);display:flex;align-items:center;gap:10px;max-width:min(430px,calc(100vw - 24px));padding:9px 16px 9px 12px;border-radius:14px;background:rgba(14,18,26,.9);border:1px solid var(--accent);color:#fff;z-index:32;pointer-events:none;box-shadow:0 6px 26px rgba(0,0,0,.5);font-size:15px;line-height:1.25}#pxToast span{font-size:28px;line-height:1}
@media (min-width:761px){#pxCount{left:calc(50% + 100px)}#pxToast{left:calc(50% + 100px)}}
@media (prefers-reduced-motion:no-preference){#pxCount.pop{animation:pxPop .9s ease-out}#pxToast.pop{animation:pxIn .28s ease-out}}@keyframes pxPop{0%{transform:translate(-50%,-50%) scale(1.5);opacity:.5}25%{opacity:1}100%{transform:translate(-50%,-50%) scale(1);opacity:.9}}@keyframes pxIn{0%{transform:translate(-50%,-14px) scale(.94);opacity:0}100%{transform:translateX(-50%);opacity:1}}
.pxGrid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:6px 0 12px}.pxPick{display:flex;gap:9px;align-items:center;text-align:left;min-height:64px;padding:8px 10px;border-radius:12px;border:1px solid var(--line);background:rgba(255,255,255,.05);color:var(--ink);cursor:pointer;font:inherit}
.pxPick .em{font-size:28px;line-height:1}.pxPick b{display:block;font-size:14px}.pxPick span{font-size:12px;color:var(--dim);line-height:1.25}.pxPick .pc{margin-left:auto;font-size:15px;font-weight:700;color:var(--ink);font-variant-numeric:tabular-nums}.pxPick.on{border-color:var(--accent);background:rgba(233,185,73,.14)}.pxPick{position:relative}.pxPick.on::after{content:'✓';position:absolute;right:9px;top:5px;color:var(--accent);font-weight:800;font-size:13px}
.pxSeg{display:flex;gap:6px;margin:6px 0 10px}.pxSeg button{flex:1;min-height:44px;border-radius:10px;border:1px solid var(--line);background:rgba(255,255,255,.05);color:var(--ink);cursor:pointer;font:inherit;font-size:13.5px;line-height:1.2;padding:6px}.pxSeg button.on{border-color:var(--accent);color:var(--accent);background:rgba(233,185,73,.12)}
.pxLab{font-size:13px;color:var(--ink);font-weight:700}#gbody .pxSm{font-size:12px;color:var(--dim);margin:0 0 12px;line-height:1.4}.pxGo{position:sticky;bottom:0;box-shadow:0 -14px 18px 8px rgba(16,20,26,.94);display:block;width:100%;min-height:50px;margin-top:6px;border-radius:12px;border:0;background:var(--accent);color:#111;font:inherit;font-size:16px;font-weight:800;cursor:pointer}
@media (max-width:420px){.pxGrid{gap:6px}.pxPick{min-height:58px;padding:7px 8px;gap:7px}.pxPick .em{font-size:23px}.pxPick b{font-size:13px}.pxPick .tg{display:none}}
@media (max-width:700px){#pxToast{top:calc(env(safe-area-inset-top) + 58px);font-size:14px}#pxHud{bottom:calc(26px + env(safe-area-inset-bottom));width:calc(100vw - 84px);padding:7px 9px}#pxHud:not(.res) li:not(.me):not(.lead):not(.cam){display:none}#pxHud:not(.res) .pxCap{display:none}#pxHud:not(.res) .pxSay{min-height:0;margin:2px 0 4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:12.5px}#pxHud:not(.res) .pxBtns{margin-top:6px;gap:5px}#pxHud:not(.res) .pxBtns button{font-size:12px;min-height:40px;padding:3px 2px}#pxHud:not(.res) .pxBtns button.big{font-size:13px;min-height:42px}#pxHud.res{width:calc(100vw - 24px);max-height:62vh}}`;document.head.appendChild(st)}
function pxHudEl(){pxCss();let h=$('pxHud');if(!h){h=document.createElement('div');h.id='pxHud';h.setAttribute('role','region');h.setAttribute('aria-label','Little Bluestem Star City Prix');document.body.appendChild(h);
    h.addEventListener('click',e=>{const li=e.target.closest('li[data-i] button');if(li){pxFollow('one',+li.parentNode.dataset.i);return}const b=e.target.closest('[data-a]');if(!b)return;const a=b.dataset.a;
      if(a==='min'){h.classList.toggle('min');const m=h.classList.contains('min');b.textContent=m?'▴':'▾';b.setAttribute('aria-expanded',String(!m));b.setAttribute('aria-label',m?'Open race panel':'Minimize race panel')}
      else if(a==='cheer')pxCheer();else if(a==='roll')pxRoll();else if(a==='cam')pxFollow(PXC.m==='all'?'me':PXC.m==='me'?'lead':'all');else if(a==='spd'){PX.spd=PX.spd===1?2:1;pxHudBtns()}else if(a==='skip'){PX.spd=30;pxHudBtns()}
      else if(a==='end'||a==='done')pxEnd();else if(a==='again')pxStart();else if(a==='change'){pxEnd(true);const q=$('pxHud');if(q)q.remove();pxOpen()}else if(a==='share')pxShare(b)})}
  return h}
function pxHudBtns(){const h=$('pxHud');if(!h||PX.done||!PX.racers.length)return;const set=(a,t,on,off)=>{const b=h.querySelector(`[data-a=${a}]`);if(!b)return;if(b.textContent!==t)b.textContent=t;b.classList.toggle('on',!!on);b.disabled=!!off},f=pxWho(),me=PX.racers[PX.pick],go=PX.S.t>0;
  set('cheer',PX.cT>0?'📣 '+Math.ceil(PX.cT):'📣 Cheer',false,PX.cT>0||!go||me.q.fin);set('roll',PX.mT>0?'🎲 '+Math.ceil(PX.mT):'🎲 Mix it up',false,PX.mT>0||!go||PX.S.n>=3);
  set('cam','📍 '+(PXC.m==='all'?'Everyone':PXC.m==='lead'?'The leader':PXC.m==='fin'?'Finish line':f===me?'My racer':'The '+f.r.s),true);set('spd',PX.spd>=2?'⏩ 2× speed':'▶ 1× speed',PX.spd>=2);
  for(const li of h.querySelectorAll('li[data-i]'))li.classList.toggle('cam',(PXC.m==='me'||PXC.m==='lead'||PXC.m==='one')&&f&&f.i===+li.dataset.i)}
function pxHudRace(){const h=pxHudEl();h.classList.remove('min','res');h.innerHTML='<div class="pxTop">🏁 Star City Prix<span class="pxPct"></span><button class="pxIco" data-a="min" aria-label="Minimize race panel" aria-expanded="true">▾</button></div><div class="pxSay"></div><div class="pxCap"><span>Tap a racer to follow it</span><span>Chance to win</span></div><ol>'+
   PX.racers.map(w=>`<li data-i="${w.i}" class="${w.i===PX.pick?'me':''}"><button aria-label="Follow the ${w.r.s}"><span class="pos"></span><span aria-hidden="true">${w.r.em}</span><span class="nm">${w.r.n}${w.i===PX.pick?' ★':''}<span class="nt"></span></span><span class="od"></span><span class="bar"><i style="background:${w.r.hue}"></i></span></button></li>`).join('')+
   '</ol><div class="pxBtns"><button class="big" data-a="cheer"></button><button class="big" data-a="roll"></button><button data-a="cam" aria-label="Change who the camera follows"></button><button data-a="spd"></button><button data-a="skip" aria-label="Skip to the finish">⏭ Skip</button><button class="wide" data-a="end" style="min-height:34px">✕ End race</button></div>';pxHudBtns();pxHudTick(0)}
function pxHudTick(el){const h=$('pxHud');if(!h||PX.done)return;const say=h.querySelector('.pxSay'),line=PX.say.replace(/^(Fox|Raccoon): /,(m,w)=>w==='Fox'?'🦊 ':'🦝 ');if(say&&say.textContent!==line)say.textContent=line;const ord=PX.ord||PX.racers,G=PX.goal,lead=ord[0],p=h.querySelector('.pxPct');if(p)p.textContent=el<3?'get ready':Math.round(100*lead.q.s/G)+'% of '+(G/1609).toFixed(1)+' mi';
  ord.forEach((w,n)=>{const li=h.querySelector(`li[data-i="${w.i}"]`);if(!li)return;const q=w.q,o=PX.odds[w.i],was=PX.od0[w.i];li.style.order=n;li.classList.toggle('lead',n===0);li.querySelector('.pos').textContent=(n+1)+'.';li.querySelector('.bar i').style.width=(100*q.s/G).toFixed(1)+'%';
    li.querySelector('.nt').textContent=q.fin?'':q.wait>0&&el>3?'starts in '+Math.ceil(q.wait)+' s':w.note||'';const d=li.querySelector('.od');d.textContent=q.fin?PXN[q.fin]:PX.S.n?'':pxPct(o);d.className='od'+(q.fin||PX.S.n?'':o>was+.04?' up':o<was-.04?' dn':'')});pxHudBtns()}
function pxCount(el){let c=$('pxCount');const t=el<1?'3':el<2?'2':el<3?'1':el<4?'GO!':'';if(!t){if(c)c.remove();return}if(!c){pxCss();c=document.createElement('div');c.id='pxCount';c.setAttribute('aria-live','assertive');document.body.appendChild(c)}if(c.textContent!==t){c.textContent=t;c.classList.remove('pop');void c.offsetWidth;c.classList.add('pop')}}
const pxOdd=v=>{const n=Math.round(100*v);return v<.01?'less than a 1% chance':`a${n===8||n===11||n===18||(n>79&&n<90)?'n':''} ${n}% chance`};
function pxResults(){const P=PX.racers.slice().sort((a,b)=>a.q.fin-b.q.fin),me=PX.racers[PX.pick],pl=me.q.fin,win=P[0],h=pxHudEl(),lo=PX.low[win.i],gap=P[1].q.ft-win.q.ft;h.classList.remove('min');h.classList.add('res');PX.spd=1;for(const id of ['pxCount','pxToast'])if($(id))$(id).remove();
  const head=pl===1?`🏆 Your ${me.r.s} won!`:`Your ${me.r.s} finished ${['','first','second','third','fourth','fifth','sixth'][pl]}`,left=(lo.left/1609).toFixed(1);
  let tale=`The ${win.r.s} started with ${pxOdd(PX.od0[win.i])}`;if(lo.o<PX.od0[win.i]*.6&&lo.left>200)tale+=` and was down to ${lo.o<.01?'under 1%':Math.round(100*lo.o)+'%'} with ${left} miles to go`;tale+=gap<.45?'. It came down to a nose.':'.';
  h.innerHTML='<div class="pxTop">🏁 Results<span>'+(PX.goal/1609).toFixed(1)+' mi</span></div><div class="pxHead" aria-live="polite">'+head+'</div><div class="pxSay" style="min-height:0">'+tale+'</div><div class="pxCap"><span></span><span>Chance at the start</span></div><ol>'+
   P.map((w,i)=>`<li class="${w===me?'me':''}"><div><span class="pos">${['🥇','🥈','🥉','4.','5.','6.'][i]}</span><span aria-hidden="true">${w.r.em}</span><span class="nm">${w.r.n}${w===me?' ★':''}<span class="nt">${w.story}</span></span><span class="od">${pxPct(PX.od0[w.i])}</span></div></li>`).join('')+'</ol>'+pxChart()+
   '<div class="pxBtns"><button class="pri big" data-a="again">↻ Race again</button><button class="big" data-a="share">📤 Share this</button><button class="big" data-a="change">Change the race</button><button class="big" data-a="done">Done</button></div>';
  if(!fly){const [x,z,a]=pxAt(PX.goal);PXC.lt=null;PXC.m='fin'}}
// how each one's chance moved, start to finish
function pxChart(){const H=PX.hist;if(H.length<8||H[H.length-1].t<PX.racers.find(w=>w.q.fin===1).q.ft*.75)return ''; // skipped ahead: there is no story to draw
  const T=H[H.length-1].t||1,W=320,Y=70,step=Math.max(1,Math.floor(H.length/70)),K=H.filter((q,i)=>i%step===0||i===H.length-1),win=PX.racers.find(w=>w.q.fin===1),L=PX.racers.slice().sort((a,b)=>(a.i===PX.pick)-(b.i===PX.pick));
  return `<div class="pxChart"><div class="pxCap" style="padding:0 0 2px"><span>How the odds moved</span><span>top of the chart is 100%</span></div><svg viewBox="0 0 ${W} ${Y+4}" preserveAspectRatio="none" role="img" aria-label="Each racer's chance of winning from start to finish. The ${win.r.s} went from ${pxPct(PX.od0[win.i])} to first."><path d="M0 ${Y/2+2}H${W}" stroke="rgba(255,255,255,.18)" stroke-dasharray="3 4" vector-effect="non-scaling-stroke"/>`+
   L.map(w=>`<path d="M${K.map(q=>(q.t/T*W).toFixed(1)+' '+(2+Y*(1-q.o[w.i])).toFixed(1)).join('L')}L${W} ${w===win?2:Y+2}" fill="none" stroke="${w.r.hue}" stroke-width="${w.i===PX.pick?3:1.7}" stroke-linejoin="round" vector-effect="non-scaling-stroke" opacity="${w.i===PX.pick||w===win?1:.65}"/>`).join('')+'</svg></div>'}
async function pxShare(b){const me=PX.racers[PX.pick],pl=me.q.fin,url=location.origin+location.pathname+'#prix',text=pl===1?`My ${me.r.s} won the Star City Prix in Lincoln, Nebraska at ${pxPct(PX.od0[PX.pick])} odds.`:`My ${me.r.s} finished ${PXN[pl]} in the Star City Prix in Lincoln, Nebraska. Think you can pick a winner?`;
  try{if(navigator.share&&mobile){await navigator.share({title:'The Little Bluestem Star City Prix',text,url});return}}catch(e){if(e&&e.name==='AbortError')return}
  try{await navigator.clipboard.writeText(text+' '+url);b.textContent='✓ Copied, ready to paste'}catch(e){b.textContent='Copy the link: '+url}}
// ---- the setup sheet. The chances come from practice races run on the spot with the settings shown
function pxWxLine(){const w=pxWind(),md=pxMood(),o=wxNow();if(PX.wx==='calm')return 'No wind, no weather. Just legs, wings and fins.';if(PX.wx==='gusty')return `A 28 mph wind from the ${wnFace(PX.wd)}, gusting to 45.`+pxLegs();if(!o)return 'Live weather has not loaded, so this one runs in still air.';
  const F=o.tC!=null?Math.round(o.tC*9/5+32)+'°':'';return `Right now: ${F}${F?', ':''}${w.ms<1?'calm':o.dir==null?wxWind(o):`wind from the ${wnFace(w.dir)} at ${Math.round(w.kmh*.6214)} mph${w.gk?', gusts '+Math.round(w.gk*.6214):''}`}.`+(w.ms>=1?pxLegs():'')+(md.say.length?' '+md.say.map((t,i)=>i?t:t.charAt(0).toUpperCase()+t.slice(1)).join(', and ')+'.':'')}
function pxLegs(){if(!PX.course)return '';const C=pxCfg(),cut=PX.len==='sprint'?C.nc:Math.round(C.nc*(PX.rev?1-PX.course.jL/PX.course.L:PX.course.jL/PX.course.L)),avg=(a,b)=>{let s=0;for(let i=a;i<b;i++)s+=C.al[i];return s/Math.max(1,b-a)/Math.min(1.5,C.wind.ms/9||1)},say=v=>v>.35?'a tailwind':v<-.35?'a headwind':'a crosswind',J='on Jamaica North',M='on MoPac';
  if(PX.len==='sprint')return ` That is ${say(avg(0,cut))} for the flyers.`;const a=say(avg(0,cut)),b=say(avg(cut,C.nc));return a===b?` That is ${a} most of the way.`:` That is ${a} ${PX.rev?M:J}, then ${b} ${PX.rev?J:M}.`}
function pxHTML(){pxCss();const seg=(k,opts)=>'<div class="pxSeg" role="group">'+opts.map(([v,l])=>`<button data-px="${k}:${v}" class="${String(PX[k])===v?'on':''}" aria-pressed="${String(PX[k])===v}">${l}</button>`).join('')+'</div>',tg=(k,l)=>`<button data-px="${k}:tog" class="${PX[k]?'on':''}" aria-pressed="${PX[k]}">${l}</button>`,me=PX.pick<5?PX.R[PX.pick]:null;
  const card=(i,em,n,t)=>`<button class="pxPick${PX.pick===i?' on':''}" data-px="pick:${i}" aria-pressed="${PX.pick===i}"><span class="em" aria-hidden="true">${em}</span><span><b>${n}</b><span class="tg">${t}</span></span><span class="pc" data-pc="${i}">${PX.sheetOdds&&PX.sheetOdds[i]!=null?pxPct(PX.sheetOdds[i]):''}</span></button>`;
  return '<p style="margin-top:0">Nebraska\'s state animals race Lincoln\'s trails, and the camera rides along. The fox starts them, the raccoon waves them home, and the real weather gets a say.</p><div class="pxLab">Your racer, and its chance to win</div><div class="pxGrid">'+PX.R.slice(0,5).map((r,i)=>card(i,r.em,r.n,r.tag)).join('')+card(5,'❓','Mystery racer',PX.wild?'you find out at the start line':'tap to add a sixth')+'</div>'+
   '<div class="pxLab">Mix it up</div><div class="pxSeg" role="group">'+tg('stag','Slow ones start first')+tg('rev','Run it backward')+'<button data-px="rand:1">🎲 Surprise me</button></div>'+
   '<div class="pxLab">How much chaos?</div>'+seg('lvl',[['0','A little'],['1','Normal'],['2','Mayhem']])+'<p class="pxSm">Dust devils, geese, wrong turns, free kolaches and a giant volleyball can hit anyone, any time.</p>'+
   '<div class="pxLab">Weather</div>'+seg('wx',[['real','Real, right now'],['calm','Calm'],['gusty','Windy']])+`<p class="pxSm" id="pxWx">${pxWxLine()}</p>`+
   '<div class="pxLab">Course</div>'+seg('len',[['full','Full Prix, about 18 miles'],['sprint','Jamaica sprint, about 8']])+
   `<button class="pxGo" data-px="go:1">Start the race with the ${me?me.s+' '+me.em:'mystery racer ❓'}</button><p class="pxSm" style="margin-top:8px">About two minutes, or one for the sprint. During the race you can cheer, roll the dice, switch cameras or skip ahead. Chances come from ${mobile?240:500} practice races your device just ran.</p>`}
function pxSheet(){const b=$('gbody');if(!b||sheet!==PXS)return;const y=b.scrollTop,f=document.activeElement&&document.activeElement.dataset?document.activeElement.dataset.px:null;b.innerHTML=pxHTML();b.scrollTop=y;if(f){const q=b.querySelector(`[data-px="${f}"]`);if(q)q.focus({preventScroll:true})}}
async function pxOdds(){const id=++PX.oid;try{if(!await pxReady())return}catch(e){return}if(id!==PX.oid||sheet!==PXS)return;const w=$('pxWx');if(w)w.textContent=pxWxLine();const N=mobile?240:500,W=[0,0,0,0,0,0];let n=0;
  const step=()=>{if(id!==PX.oid||sheet!==PXS)return;const t=Date.now();while(n<N&&Date.now()-t<14){const q=pxOne(pxNew(PX.wild?pxPick():-1));if(q)W[Math.min(5,q.ri)]++;n++}if(n>=60){PX.sheetOdds=W.map((v,i)=>i===5&&!PX.wild?null:v/n);for(const e of document.querySelectorAll('[data-pc]')){const o=PX.sheetOdds[+e.dataset.pc];e.textContent=o==null?'':pxPct(o)}}if(n<N)setTimeout(step,0)};step()}
const PXS={title:'The Little Bluestem <i>Star City Prix</i>',tabs:['Race'],html:pxHTML,click:e=>{const b=e.target.closest('[data-px]');if(!b)return;const [k,v]=b.dataset.px.split(':');if(k==='go'){pxStart();return}
  if(k==='pick'){PX.pick=+v;if(PX.pick===5)PX.wild=true;else if(PX.wild&&PX.pick<5&&b.classList.contains('on'))PX.wild=false}else if(k==='rand'){PX.stag=Math.random()<.5;PX.rev=Math.random()<.5;PX.wild=Math.random()<.7;PX.lvl=1+(Math.random()*2|0);PX.wx=Math.random()<.5?'real':'gusty';PX.wd=45*(Math.random()*8|0);PX.pick=Math.random()*(PX.wild?6:5)|0}
  else if(v==='tog')PX[k]=!PX[k];else{PX[k]=k==='lvl'?+v:v;if(k==='wx'&&v==='gusty')PX.wd=45*(Math.random()*8|0)}
  PX.sheetOdds=null;pxSheet();pxOdds()}};
function pxOpen(){if(PX.on)pxEnd(true);{const h=$('pxHud');if(h)h.remove()}PX.sheetOdds=null;openSheet(PXS,0);pxOdds()}
addEventListener('keydown',e=>{if(e.key==='Escape'&&PX.on)pxEnd()});
