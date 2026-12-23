// =====================================================================================================
// Names you can tap. One tap on a name says what it is; a double tap, or the button on its card, goes there.
// A neighborhood with an official boundary is outlined and fills the view, a street lights up from end to end,
// and everything else gets a ring on the ground.
// =====================================================================================================
const GO={hot:null,sel:null,on:false,title:'',wait:0,last:null,line:null,key:null,ring:null,rt:0,mv:0,set:null,calm:matchMedia('(prefers-reduced-motion:reduce)').matches};
const goName=t=>String(t).toLowerCase().replace(/["'’‘“”.]/g,'').replace(/\s+/g,' ').trim();
// only the names of places: neighborhoods, streets, parks, water, trails and buildings, not the captions that ride along with moving things
const goPlace=l=>{if(!GO.set)GO.set=new Set(labels);return GO.set.has(l)&&!/^[“"]/.test(l.t)};
// which name is under this spot on the screen. Street names lie along their street, so the spot is turned to match
function goHit(x,y,pad){let best=null,bd=1;for(const e of pool){if(!e.on||!e.l)continue;const dx=x-e.cx,dy=y-e.cy;if(dx*dx+dy*dy>9e4)continue;const w=e.d.offsetWidth/2+pad,h=e.d.offsetHeight/2+pad;if(dx*dx+dy*dy>w*w+h*h)continue;
    const c=Math.cos(e.r),s=Math.sin(e.r),q=Math.max(Math.abs(dx*c+dy*s)/w,Math.abs(dy*c-dx*s)/h);if(q<bd){bd=q;best=e}}return best}
// the neighborhood association with this name, if the city has a boundary for it
function goHood(l){const L=DL.get('hoods');if(!L||!L.X)return null;const nm=fget(L,L.fields.find(f=>f.k==='name')),a=goName(l.t),ok=i=>{const b=goName(nm(i));return b===a||b===a+' street'};
  const at=dlAt(L,l.x,l.z);if(at>=0&&ok(at))return {L,i:at};for(let i=0;i<L.n;i++)if(ok(i))return {L,i};return null}
// newer subdivisions are not in that list, but the homeowners associations that carry their name often are: Edenton, Edenton North and Edenton South.
// Townhome and condominium groups cover only a corner of a place, so they do not count
const GOX=new Set('homeowners homeowner home owners owner neighborhood community residential association assoc inc hoa'.split(' ')),GOY=new Set([...GOX,...'first second third 1st 2nd 3rd addition add north south east west'.split(' ')]);
const goWords=t=>goName(t).replace(/,/g,'').split(' ');
function goHoas(l){if(!HOA.d)return [];const a=goWords(l.t);return HOA.d.hoa.filter(h=>{const b=goWords(h.n);return a.every((w,i)=>w===b[i])&&b.slice(a.length).every(w=>GOY.has(w))&&Math.hypot(h.c[0]-l.x,h.c[1]-l.z)<2000})}
const goShort=n=>{const w=n.replace(/[,.]/g,'').split(/\s+/);while(w.length>1&&GOX.has(goName(w[w.length-1])))w.pop();return w.join(' ')};
// the outline of a neighborhood, wherever it comes from
function goArea(l){const h=goHood(l);if(h)return {hood:h,rings:ringsOf(h.L,h.i)};const m=goHoas(l);if(!m.length)return null;const rings=[];for(const q of m)for(const p of q.p){const r=[];for(let i=0;i<p.length;i+=2)r.push([p[i],p[i+1]]);rings.push(r)}return {hoas:m.map(q=>goShort(q.n)).sort((a,b)=>a.length-b.length),rings}}
function goBuilding(l){const same=b=>H.infos[S.b_info[b]]===l.t,at=typeof bAt==='function'?bAt(l.x,l.z):-1;if(at>=0&&same(at))return at;let best=-1,bd=160*160;for(let b=0;b<S.b_info.length;b++){if(!S.b_info[b]||!same(b))continue;const d=(LM.bc[2*b]-l.x)**2+(LM.bc[2*b+1]-l.z)**2;if(d<bd){bd=d;best=b}}return best}
// ---- the gold line: a boundary, or every piece of a street
function goLine(P,key){goClear();GO.key=key;if(!P.length)return;const g=new LineSegmentsGeometry();g.setPositions(P);const m=new LineMaterial({color:0xffcf3f,linewidth:mobile?4:5,transparent:true,opacity:.95,depthTest:false,worldUnits:false,fog:false});m.resolution.set(innerWidth,innerHeight);LM.lineMats.push(m);
  GO.line=new LineSegments2(g,m);GO.line.frustumCulled=false;GO.line.renderOrder=6;scene.add(GO.line);dirty=true}
function goClear(){GO.key=null;if(GO.line){const i=LM.lineMats.indexOf(GO.line.material);if(i>=0)LM.lineMats.splice(i,1);scene.remove(GO.line);GO.line.geometry.dispose();GO.line.material.dispose();GO.line=null;dirty=true}}
function goSeg(P,ax,az,bx,bz,up){const n=Math.max(1,Math.ceil(Math.hypot(bx-ax,bz-az)/45));let x0=ax,z0=az,y0=hAt(ax,az)+up;for(let i=1;i<=n;i++){const x=ax+(bx-ax)*i/n,z=az+(bz-az)*i/n,y=hAt(x,z)+up;P.push(x0,y0,z0,x,y,z);x0=x;y0=y;z0=z}}
function goDraw(l,area){const key=l.t+(area?'+':'');if(GO.key===key)return;const P=[];if(area)for(const r of area.rings)for(let i=0;i<r.length;i++){const a=r[i],b=r[(i+1)%r.length];goSeg(P,a[0],a[1],b[0],b[1],3)}
  else if(l.k===4||l.k===8){const RD=LM.road;for(let i=0;i<RD.rn.length;i++){const sn=RD.rsn[i];if(sn===65535||RD.rc[i]>6||(RD.rf[i]&8)||H.snl[sn]!==l.t)continue;const o=RD.off[i],q=RD.xy;for(let k=1;k<RD.rn[i];k++)goSeg(P,q[o+2*k-2]*Qm,-q[o+2*k-1]*Qm,q[o+2*k]*Qm,-q[o+2*k+1]*Qm,2.4)}}
  goLine(P,key)}
// ---- the card
function goCard(l,going){clearTimeout(GO.wait);GO.sel=l;const k=l.k,area=k===1?goArea(l):null,hood=area&&area.hood,links=[],near={label:'What is around here',fn:()=>aroundCard(l.x,l.z,l.t)};goDraw(l,area);
  if(k===1&&!area&&!HOA.d)hoaLoad().then(d=>{if(d&&GO.sel===l&&GO.on&&goArea(l))goCard(l,going)});
  if(k===0||k===3){const b=goBuilding(l),o=b<0?pickables.find(q=>q.userData&&q.userData.info&&q.userData.info[0]===l.t):null;if(b>=0)showB(b);else if(o&&o.userData.dev)devCard(0);else if(o)showCard(...o.userData.info,undefined,o.userData.act);else showCard(l.t,l.sub?l.sub+'.':'',undefined,undefined,[near])}
  else if(k===6){const w=LM.trails.findIndex(T=>T.tn!==65535&&H.tnames[T.tn]===l.t&&T.tc<3);if(w>=0)showTrail(w);else showCard(l.t,'Trail.',undefined,undefined,[near])}
  else{links.push(near);let t;
    if(hood){const f=q=>fget(hood.L,hood.L.fields.find(p=>p.k===q))(hood.i),d=hood.L.def.asof;t=`Neighborhood. ${N0(f('homes'))} homes, and the median one is assessed at ${fmtN(f('median'),'$')}. Everything inside the gold line is assessed at ${fmtN(f('total'),'$')} together. The line is the neighborhood association's boundary from the city, and the values are the county assessor's${d?', read '+new Date(d+'T12:00').toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric'}):''}.`}
    else if(area)t=area.hoas.length>1?`Neighborhood. The gold lines are the ${area.hoas.length} homeowners associations that carry the name in the city's records: ${area.hoas.slice(0,-1).join(', ')} and ${area.hoas[area.hoas.length-1]}. The neighborhood can reach past them.`:'Neighborhood or subdivision. The gold line is its homeowners association in the city\'s records. The neighborhood can reach past it.';
    else if(k===1)t='Neighborhood or subdivision. The map has its name and its spot, but no boundary for it.';
    else if(k===4||k===8)t='Street. The gold line is all of it on this map.';
    else{const p=H.plabels.find(p=>p[0]===l.t&&Math.abs(p[1]-l.x)<2&&Math.abs(p[2]+l.z)<2);t=({park:'Park or open space',golf:'Golf course',water:'Lake, pond or creek',cemetery:'Cemetery',wood:'Woods'}[p&&p[4]]||'Place')+'.'}
    if(k===1)links.push({label:'Neighborhood sheet',fn:()=>{SPOT.arm=false;SPOT.x=l.x;SPOT.z=l.z;spotSheet(l.t)}});showCard(l.t,t,undefined,undefined,links)}
  if(!going){const h=$('clinks'),b=document.createElement('button');b.className='btn go2';b.textContent='Take me there';b.onclick=()=>goTo(l);h.insertBefore(b,h.firstChild)}
  GO.on=true;GO.title=$('ch').textContent;dirty=true}
// ---- the flight. It keeps the direction you are facing, and gets the whole place in view
function goTo(l,ready){clearTimeout(GO.wait);GO.last=null;const k=l.k,place=goPlace(l);
  // the association outlines are a small file; give them half a second so the view can fit the whole place
  if(k===1&&!ready&&!HOA.d&&!goHood(l)){GO.sel=l;Promise.race([hoaLoad(),new Promise(r=>setTimeout(r,500))]).then(()=>goTo(l,true));return}
  const v=viewAngles(),area=k===1||k===3&&!place?goArea(l):null,top=!!flat,T=Math.tan(camera.fov*Math.PI/360);let x=l.x,z=l.z,d,e0=36,up=0;
  if(area){e0=44;const a=(top?0:v.az)*RD,se=Math.sin((top?88.6:Math.min(58,Math.max(44,v.el)))*RD),ux=Math.cos(a),uz=-Math.sin(a),wx=Math.sin(a),wz=Math.cos(a);let u0=1e9,u1=-1e9,w0=1e9,w1=-1e9;for(const r of area.rings)for(const p of r){const u=p[0]*ux+p[1]*uz,w=p[0]*wx+p[1]*wz;u0=Math.min(u0,u);u1=Math.max(u1,u);w0=Math.min(w0,w);w1=Math.max(w1,w)}
    // the open part of the screen: beside the card or above it, whichever lets the camera stay closer. The whole outline is fitted into it
    const ph=innerWidth<760,tr=$('tools').getBoundingClientRect(),R=innerWidth-(ph?8:tr.width&&!$('tools').classList.contains('shut')?tr.width+70:76),up1=innerHeight-(ph?270:Math.max(60,bottomH)+190),open=ph?[[8,200,R,up1]]:[[392,112,R,innerHeight-Math.max(60,bottomH)-8],[12,190,R,up1]];let best=null;
    for(const [L,A,R1,B] of open){const fw=Math.max(160,R1-L),fh=Math.max(120,B-A),q=Math.max((u1-u0)*innerHeight/(2*T*fw*.9),(w1-w0)*se*innerHeight/(2*T*fh*.82));if(!best||q<best.q)best={q,cx:(L+R1)/2,cy:(A+B)/2}}
    d=Math.max(620,Math.min(15000,best.q));const m=2*d*T/innerHeight,u=(u0+u1)/2-(best.cx-innerWidth/2)*m,w=(w0+w1)/2-(best.cy-innerHeight/2)*m/se;x=u*ux+w*wx;z=u*uz+w*wz}
  else if(!place)d=Math.min(700,Math.max(140,v.d*.5));
  else if(k===1)d=l.pri>=700?1800:1000;else if(k===8)d=1200;else if(k===4)d=520;else if(k===6)d=1500;
  else if(k===2||k===5){const p=H.plabels.find(p=>p[0]===l.t&&Math.abs(p[1]-l.x)<2&&Math.abs(p[2]+l.z)<2);d=Math.min(3500,300+Math.sqrt(p?p[3]:60000)*1.8)}
  else{const b=goBuilding(l),h=b>=0?S.b_h[b]/10:k===0?60:8;d=k===0?Math.max(430,h*5):Math.max(170,h*5.5);e0=28;up=h*.4;if(b>=0){x=LM.bc[2*b];z=LM.bc[2*b+1]}}
  // already looking right at it: go closer, never back out
  if(!area&&d>v.d*.8&&Math.hypot(x-controls.target.x,z-controls.target.z)<v.d*.4)d=Math.max(60,v.d*.55);
  const far=Math.hypot(x-controls.target.x,z-controls.target.z);if(place)goCard(l,true);stopTour();panV=null;GO.rt=0;
  flyTo(camTo(clX(x),clZ(z),d,top?0:v.az,top?88.6:Math.min(58,Math.max(e0,v.el)),up),GO.calm?500:Math.min(2800,1300+far*.16),()=>{GO.rt=area||place&&(k===4||k===8)?0:performance.now();GO.rx=l.x;GO.rz=l.z;dirty=true})}
// ---- taps, called from the map's own tap handling
function goTap(x,y){clearTimeout(GO.wait);GO.last=null;const e=goHit(x,y,mobile?8:3);if(!e)return false;const l=e.l;GO.last={l,t:performance.now()};if(l.k===1)hoaLoad();if(WN.lb.includes(l)){GO.last=null;wnCard();return true}
  if(!goPlace(l))return false; // a bird, a bus or a caption: the tap goes to the thing itself, and a second tap still goes there
  if(GO.sel!==l)goClear();GO.sel=l;GO.on=false;dirty=true;GO.wait=setTimeout(()=>{if(GO.sel===l)goCard(l,false)},350);return true}
function goTwice(){const q=GO.last;GO.last=null;if(!q||performance.now()-q.t>420)return false;goTo(q.l);return true}
// during a race a tap on a racer or its name follows it, and nothing else opens over the race
function goRacer(x,y){const e=goHit(x,y,mobile?8:3);let w=e&&PX.racers.find(w=>w.lb===e.l);if(!w){let bd=mobile?56:40;for(const r of PX.racers){v3.copy(r.g.position);v3.y+=PX.sc;v3.project(camera);if(v3.z>1)continue;const d=Math.hypot((v3.x*.5+.5)*innerWidth-x,(-v3.y*.5+.5)*innerHeight-y);if(d<bd){bd=d;w=r}}}if(w&&!PX.done)pxFollow('one',w.i)}
// a name lights up under the mouse
canvas.addEventListener('pointermove',e=>{if(e.pointerType!=='mouse')return;const now=performance.now();if(now-GO.mv<50)return;GO.mv=now;let l=null;if(!e.buttons&&!walk.on&&!ride&&!rideMode&&!codeOn&&!fly){const q=goHit(e.clientX,e.clientY,3);if(q&&(PX.on?PX.racers.some(w=>w.lb===q.l):goPlace(q.l)||WN.lb.includes(q.l)))l=q.l}
  if(l!==GO.hot){GO.hot=l;canvas.style.cursor=l?'pointer':'';dirty=true}});
canvas.addEventListener('pointerleave',()=>{if(GO.hot){GO.hot=null;canvas.style.cursor='';dirty=true}});
function stepGo(now){if(GO.sel&&GO.on&&($('card').style.display!=='block'||$('ch').textContent!==GO.title)){GO.sel=null;GO.on=false;goClear();GO.rt=0;dirty=true}
  const k=GO.rt?(performance.now()-GO.rt)/1000:9;if(k>5){if(GO.ring&&GO.ring.visible){GO.ring.visible=false;dirty=true}return}
  if(!GO.ring){GO.ring=new THREE.Mesh(new THREE.RingGeometry(.8,1,56),new THREE.MeshBasicMaterial({color:0xffcf3f,transparent:true,depthTest:false,depthWrite:false,side:THREE.DoubleSide,fog:false}));GO.ring.rotation.x=-Math.PI/2;GO.ring.renderOrder=7;scene.add(GO.ring)}
  const p=GO.calm?.5:k*.9%1,s=camera.position.distanceTo(controls.target)*.075*(.35+.75*p);GO.ring.visible=true;GO.ring.position.set(GO.rx,hAt(GO.rx,GO.rz)+2,GO.rz);GO.ring.scale.setScalar(s);GO.ring.material.opacity=(GO.calm?.8:1-p)*Math.min(1,5-k);dirty=true}
