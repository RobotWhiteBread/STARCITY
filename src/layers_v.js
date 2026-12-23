
// =====================================================================================================
// Wind. Broad bands of moving air at four heights. The lowest layer is the wind measured at Lincoln Airport;
// the three above it are the wind at 260, 390 and 590 feet right now from a weather model (Open-Meteo).
// The stronger the wind, the more bands there are, the longer and wider they get, the faster they run and the
// warmer their color. Reported gusts roll through as brighter, faster waves.
// =====================================================================================================
const WN={m:null,g:null,N:0,q:null,dk:[],D:[0,1],tx:null,gp:9,gN:0,G:0,tw:null,lb:[],al:null,alT:0,busy:false};
// color by miles per hour: white to deep blue for everyday wind, amber from about 31 (whole trees sway), red from about 40 (twigs snap off),
// violet from 58, the gust speed that makes a thunderstorm severe
const WNC=[[0,[.95,.98,1]],[8,[.80,.92,1]],[15,[.52,.82,1]],[23,[.24,.68,1]],[30,[.16,.52,1]],[33,[1,.80,.26]],[39,[1,.62,.18]],[43,[1,.32,.18]],[56,[.95,.16,.24]],[62,[.84,.26,1]]];
function wnCol(mph){let k=1;while(k<WNC.length-1&&mph>WNC[k][0])k++;const A=WNC[k-1],B=WNC[k],f=Math.max(0,Math.min(1,(mph-A[0])/(B[0]-A[0])));return A[1].map((v,i)=>v+(B[1][i]-v)*f)}
const wnFeet=h=>h===10?33:Math.round(h*3.281/10)*10,wnFace=d=>['north','northeast','east','southeast','south','southwest','west','northwest'][Math.round(d/45)%8];
// what each speed looks like on the ground: the Beaufort scale, in plain words
const WNB=[[1,'Smoke rises straight up'],[4,'Smoke drifts, but flags hang still'],[8,'Leaves rustle and you can feel it on your face'],[13,'Leaves and twigs keep moving and flags lift'],[19,'Dust and loose paper blow around'],[25,'Small trees sway'],[32,'Large branches move and umbrellas are hard to hold'],[39,'Whole trees sway and walking into it takes effort'],[47,'Twigs snap off trees'],[55,'Shingles can come loose'],[64,'Trees can be uprooted'],[1e9,'Widespread damage']];
const wnSay=mph=>WNB.find(q=>mph<q[0])[1];
// the wind above the airport's 33-foot mast. Without the model, the usual rule for open ground fills in: speed grows with the seventh root of height
function wnDecks(){const L=[{h:10,ms:windV.ms,dir:WN.dir}],A=(!wxDemo&&WN.al&&Date.now()-WN.al.t<5400000)?WN.al.L:null,al=A&&A.every(q=>q.ms!=null&&q.dir!=null&&q.ms>=windV.ms*.9)?A:null;
  for(const [i,h] of [80,120,180].entries())L.push(al?{h,ms:al[i].ms,dir:al[i].dir,real:true}:{h,ms:windV.ms*Math.pow(h/10,1/7),dir:WN.dir});return L}
async function loadAloft(){if(WN.busy||!location.protocol.startsWith('http')||(WN.al&&Date.now()-WN.al.t<900000))return;WN.busy=true;
  try{const r=await fetch('https://api.open-meteo.com/v1/forecast?latitude=40.8136&longitude=-96.7026&hourly=wind_speed_80m,wind_speed_120m,wind_speed_180m,wind_direction_80m,wind_direction_120m,wind_direction_180m&wind_speed_unit=ms&forecast_hours=2');if(!r.ok)throw 0;
    const j=(await r.json()).hourly;let k=0;for(let i=0;i<j.time.length;i++)if(Date.parse(j.time[i]+'Z')<=Date.now()+1800000)k=i;
    WN.al={t:Date.now(),L:[80,120,180].map(h=>({h,ms:j['wind_speed_'+h+'m'][k],dir:j['wind_direction_'+h+'m'][k]}))};if(windV){wnFill();if(wxOn&&!wxDemo)wxCard()}else if(wxOn&&!wxDemo&&wx&&wx.kmh>=3.3){applyWx();wxCard()}}catch(e){}
  WN.busy=false}
const WN_VS=`uniform float uT,uWave,uSh;uniform vec3 uSun;attribute vec4 aP,aD,aS;attribute vec3 aC;varying vec2 vUv2;varying vec3 vC,vN,vW;varying vec4 vS;
void main(){float u=position.x,v=position.y,L=aD.z,W=aD.w,s=u*L,ph=aS.x*6.2832,g=aS.z,k=6.2832/L;vec3 D=vec3(aD.x,0.,aD.y),S=vec3(-aD.y,0.,aD.x);
  float off=(sin(s*k*.8+ph-uT*.55)*.045+sin(s*k*1.7+ph*2.3-uT*.9)*.014)*L;
  float dof=(cos(s*k*.8+ph-uT*.55)*.8*.045+cos(s*k*1.7+ph*2.3-uT*.9)*1.7*.014)*6.2832;
  float up=(sin(s*k*1.2+ph*1.7-uT*1.1)*.55+sin(s*k*2.3+ph*.6-uT*1.7)*.22)*W*(.45+uWave)+g*W*.45;
  float rl=sin(s*k*.75+ph*.9-uT*.5)*(.5+.5*uWave)+.25*sin(s*k*1.9+ph*3.1-uT*.8);
  float e=smoothstep(-.5,-.18,u)*(1.-smoothstep(.18,.5,u));
  vec3 X=S*cos(rl)+vec3(0.,sin(rl),0.),T=normalize(D+S*dof);
  vec3 P=aP.xyz+D*s+S*off+vec3(0.,up,0.)+X*(v*W*(.6+.4*e)*(1.+.3*g));
  if(uSh>0.){float hh=P.y-aD.w*.35-aS.w;P.xz-=uSun.xz/max(uSun.y,.35)*min(hh,L*.5)*.55;P.y=aS.w+uSh;}
  vUv2=vec2(u,v);vC=aC;vS=vec4(aS.x,aS.y*e,g,aP.w);vN=normalize(cross(T,X));vW=normalize(cameraPosition-P);gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`;
const WN_FS=`uniform float uT,uNight,uRows,uA,uSh;varying vec2 vUv2;varying vec3 vC,vN,vW;varying vec4 vS;
float rn(float n){return fract(sin(n*12.9898+vS.x*78.233)*43758.5453);}
void main(){float a=abs(vUv2.y)*2.;if(uSh>0.){gl_FragColor=vec4(.03,.06,.10,(1.-smoothstep(.1,1.,a))*vS.y*uA);return;}float y=(vUv2.y+.5)*uRows,r=floor(y),f=fract(y),q=rn(r+1.),q2=rn(r+9.);
  float body=1.-smoothstep(.35,1.,a);
  float x=vUv2.x*(1.5+q*1.3)-uT*vS.w*(.75+.5*q2)+q*9.-a*.22,d=fract(x);
  float dash=smoothstep(0.,.42,d)*(1.-smoothstep(.58,1.,d)),line=smoothstep(0.,.45,f)*(1.-smoothstep(.55,1.,f));
  float st=dash*line*(.45+.55*q)*(1.-smoothstep(.75,1.,a));
  float face=abs(dot(normalize(vN),normalize(vW))),rim=pow(1.-face,2.),lit=.74+.26*max(0.,normalize(vN).y*(gl_FrontFacing?1.:-1.));
  vec3 c=mix(vC,vec3(1.),st*mix(.34,.55,uNight)+vS.z*.18)*mix(.96,lit,.8);
  float al=(.20*body+.62*st+.16*rim*body)*vS.y*(1.+.7*vS.z)*uA;
  if(al<.004)discard;gl_FragColor=vec4(c,min(al,.92));}`;
function wnBuild(){const N=WN.N=mobile?34:68,g=new THREE.InstancedBufferGeometry(),b=new THREE.PlaneGeometry(1,1,mobile?26:40,4);g.index=b.index;g.setAttribute('position',b.attributes.position);
  for(const [n,k] of [['aP',4],['aD',4],['aS',4],['aC',3]]){const at=new THREE.InstancedBufferAttribute(new Float32Array(N*k),k);at.setUsage(THREE.DynamicDrawUsage);g.setAttribute(n,at)}g.instanceCount=0;
  const m=new THREE.ShaderMaterial({uniforms:{uT:{value:0},uWave:{value:.3},uNight:U.uNight,uRows:{value:7},uA:{value:1},uSh:{value:0},uSun:{value:sunDir}},vertexShader:WN_VS,fragmentShader:WN_FS,transparent:true,depthWrite:false,side:THREE.DoubleSide,fog:false}),
    sm=m.clone();sm.uniforms=Object.assign({},m.uniforms,{uSh:{value:8},uA:{value:0}});sm.depthTest=false;
  WN.g=g;WN.m=new THREE.Mesh(g,m);WN.m.frustumCulled=false;WN.m.renderOrder=3;scene.add(WN.m);WN.sh=new THREE.Mesh(g,sm);WN.sh.frustumCulled=false;WN.sh.renderOrder=2;scene.add(WN.sh);
  WN.q=[];for(let i=0;i<N;i++)WN.q.push({a:rnd(i*7+11),b:rnd(i*7+12),s:rnd(i*7+13),w:.75+.5*rnd(i*7+14),v:.82+.36*rnd(i*7+15),k:0})}
// the wind in a few words, the same everywhere on the map
const WNP=['N','NE','E','SE','S','SW','W','NW'],wxWind=w=>{const m=Math.round(w.kmh*.6214);return m<1?'calm wind':w.dir==null?`light wind that keeps shifting, ${m} mph`:`wind ${WNP[Math.round(w.dir/45)%8]} ${m} mph${w.gust?', gusts '+Math.round(w.gust*.6214):''}`};
// which way to draw it: the reading, or for a shifting wind the way it last blew, or the way it blows just above
const wnDir=w=>w.dir!=null?w.dir:w.dd!=null?w.dd:WN.al?WN.al.L[0].dir:null;
// a new reading: how many bands each layer gets, and how fast they run
function setWind(w){const ms=w&&w.kmh!=null?w.kmh/3.6:0,dir=ms<.9?null:wnDir(w);if(dir==null){if(ms>=.9&&!wxDemo)loadAloft();windV=null;if(WN.m)WN.m.visible=WN.sh.visible=false;wnTower(false);dirty=true;return}
  const a=dir*Math.PI/180;WN.dir=dir;windV={x:-Math.sin(a)*ms,z:Math.cos(a)*ms,ms,vrb:w.dir==null,gust:w.gust?Math.max(ms,w.gust/3.6):ms};if(!WN.m)wnBuild();WN.m.visible=WN.sh.visible=true;wnFill();if(!wxDemo)loadAloft();dirty=true}
function wnFill(){const mph=windV.ms*2.237;WN.dk=wnDecks();for(const d of WN.dk){const a=d.dir*Math.PI/180;d.x=-Math.sin(a);d.z=Math.cos(a);d.mph=d.ms*2.237}
  WN.n=Math.min(WN.N,Math.round((mobile?9:14)+mph*(mobile?.55:1.05)));const share=[.46,.2,.18,.16];let i=0;
  // every layer spreads its bands evenly across the wind, so they never bunch up
  for(let k=0;k<4;k++){const n=k===3?WN.n-i:Math.round(WN.n*share[k]);for(let j=0;j<n;j++,i++){const q=WN.q[i];q.k=k;q.b=((j+.2+.6*q.s)/Math.max(1,n)+k*.13)%1}}
  WN.G=Math.max(0,Math.min(1.2,(windV.gust-windV.ms)/windV.ms*1.6));WN.g.instanceCount=WN.n;wnTower(true)}
function stepWind(dt,now){if(!WN.m||!WN.m.visible||!windV)return;const t=controls.target,d=camera.position.distanceTo(t),R=Math.min(9000,Math.max(240,d*.62)),hs=Math.max(1,d/1050),mph=windV.ms*2.237,T=WN.m.material.uniforms;
  const mvx=WN.tx?t.x-WN.tx[0]:0,mvz=WN.tx?t.z-WN.tx[1]:0,far=Math.hypot(mvx,mvz)>R*1.5;WN.tx=[t.x,t.z];
  T.uT.value=(T.uT.value+dt*(.55+mph*.028))%4096;T.uWave.value=Math.min(1,.12+mph*.012);
  // seen from high up the bands are drawn stronger, and by day they cast a soft shadow, so they stand off the ground
  const fz=Math.min(1,Math.max(0,(d-1800)/9000)),ny=U.uNight.value;
  // an everyday wind has fewer bands than a storm, so each one is drawn bolder
  T.uA.value=(1.12-.2*ny)*(1+fz*(.8-.3*ny))*(1+.45*Math.min(1,mph/14)*Math.max(0,1-Math.max(0,mph-22)/30));WN.sh.material.uniforms.uA.value=.34*Math.max(fz,.55*Math.min(1,Math.max(0,(d-400)/900)))*(1-ny);WN.sh.material.uniforms.uSh.value=10+d*.0012;
  // a gust front crosses the view, then waits a few seconds
  if(WN.G>.08){WN.gp+=dt*(.32+windV.gust*.03);if(WN.gp>1.9&&now>WN.gN){WN.gp=-1.5;WN.gN=now+2600+5200*Math.random()}}else WN.gp=9;
  const P=WN.g.attributes.aP.array,Dd=WN.g.attributes.aD.array,Ss=WN.g.attributes.aS.array,C=WN.g.attributes.aC.array,clear=Math.max(20,d*.022);
  for(let i=0;i<WN.n;i++){const q=WN.q[i],k=WN.dk[q.k],ux=k.x,uz=k.z,run=k.ms*.0135*q.v;
    if(!far){q.a+=run*dt-(mvx*ux+mvz*uz)/(2*R);q.b-=(-mvx*uz+mvz*ux)/(2*R)}q.a-=Math.floor(q.a);q.b-=Math.floor(q.b);
    const al=(q.a-.5)*2.5*R,ac=(q.b-.5)*2.1*R,x=t.x+ux*al-uz*ac,z=t.z+uz*al+ux*ac,L=R*Math.min(1.15,.34+k.mph*.016)*q.w,W=R*Math.min(.13,.032+k.mph*.0017)*q.w*(d<900?.8:1+.25*fz);
    const e=Math.abs(q.a-.5)*2,ef=(1-Math.min(1,Math.max(0,(e-.72)/.28)))*(1-Math.min(1,Math.max(0,(Math.abs(q.b-.5)*2-.8)/.2))),gu=WN.G>0?WN.G*Math.exp(-Math.pow((al/R-WN.gp)/.3,2)):0;
    const gy=Math.max(hAt(x,z),hAt(x+ux*L*.35,z+uz*L*.35),hAt(x-ux*L*.35,z-uz*L*.35)),y=gy+Math.max(clear*(1+q.k*.35),k.h*hs)+W*.35;
    const o=4*i,c=wnCol(k.mph+gu*(windV.gust-windV.ms)*2.237);P[o]=x;P[o+1]=y;P[o+2]=z;P[o+3]=.34+k.mph*.011;Dd[o]=ux;Dd[o+1]=uz;Dd[o+2]=L;Dd[o+3]=W;Ss[o]=q.s;Ss[o+1]=ef*(precip?.6:1)*(q.k?.86:1);Ss[o+2]=Math.min(1,gu);Ss[o+3]=gy;C[3*i]=c[0];C[3*i+1]=c[1];C[3*i+2]=c[2]}
  for(const n of ['aP','aD','aS','aC'])WN.g.attributes[n].needsUpdate=true;if(WN.tw)wnTowerStep(hs,d);dirty=true}
// the wind tower at the airport: one arrow for each height, as long as the wind is fast, pointing where it is going
function wnTower(on){if(!on){if(WN.tw&&WN.tw.visible){WN.tw.visible=false;const i=pickables.indexOf(WN.tw);if(i>=0)pickables.splice(i,1)}return}
  if(!WN.tw){const g=new THREE.Group(),mast=new THREE.Mesh(new THREE.CylinderGeometry(1,1.6,1,8),new THREE.MeshLambertMaterial({color:0xe8edf2,emissive:0x39424c}));g.add(mast);g.userData={mast,ar:[],card:()=>wnCard()};
    for(let i=0;i<4;i++){const a=new THREE.Group(),m=new THREE.MeshLambertMaterial({color:0xffffff}),sh=new THREE.Mesh(new THREE.CylinderGeometry(1,1,1,10),m),hd=new THREE.Mesh(new THREE.ConeGeometry(2.7,5.6,14),m);sh.rotation.x=hd.rotation.x=Math.PI/2;a.add(sh,hd);a.userData={sh,hd,m};g.add(a);g.userData.ar.push(a);WN.lb.push({t:'',x:0,y:0,z:0,k:15,pri:2100,near:0,far:42000})}
    const x=(-96.7644-H.lon0)*KXm,z=-(40.8311-H.lat0)*KYm;g.position.set(x,hAt(x,z),z);scene.add(g);g.visible=false;WN.tw=g}
  if(!WN.tw.visible){WN.tw.visible=true;pickables.push(WN.tw)}}
function wnTowerStep(hs,d){const g=WN.tw,u=g.userData;if(!g.visible)return;const s=Math.max(1.6,hs),top=196*s;u.mast.scale.set(s*2.2,top,s*2.2);u.mast.position.y=top/2;
  WN.dk.forEach((k,i)=>{const a=u.ar[i],len=Math.max(30*s,k.mph*4.2*s),y=Math.max(k.h,18)*s,c=wnCol(k.mph),r=s*4.6,D=a.userData;a.position.y=y;a.rotation.y=Math.atan2(k.x,k.z);D.sh.scale.set(r,len,r);D.sh.position.z=len/2;D.hd.scale.setScalar(r);D.hd.position.z=len+2.8*r;
    D.m.color.setRGB(c[0],c[1],c[2],THREE.SRGBColorSpace);D.m.emissive.copy(D.m.color).multiplyScalar(.5);
    const l=WN.lb[i],e=len+7*r+72*s;l.t=wnFeet(k.h)+' ft up: '+Math.round(k.mph)+' mph';l.x=g.position.x+k.x*e;l.y=g.position.y+y;l.z=g.position.z+k.z*e})}
// ---- the words that go with it
const wnMph=k=>Math.round(k.ms*2.237);
function wnLine(){if(!windV||!WN.dk.length)return '';const D=WN.dk,m=wnMph(D[0]);return ` ${wnSay(m)} at that speed. Higher up it is about ${wnMph(D[1])} mph at 260 feet, ${wnMph(D[2])} at 390 and ${wnMph(D[3])} at 590.`}
function wnCard(){if(!windV||!WN.dk.length){showCard('Wind by height','The wind is calm right now, so there is nothing to draw.');return}
  const D=WN.dk,demo=!!wxDemo,real=D[1].real||D[2].real||D[3].real;
  if(WN.tw){const p=WN.tw.position,a=Math.atan2(D[3].x,D[3].z)/RD+90;flyTo(camTo(p.x+D[3].x*260,p.z+D[3].z*260,1500,a,14,150),2200)}
  showCard('Wind by height',`${demo?'Preview, not real weather. ':''}${wnSay(wnMph(D[0]))} at the wind speed near the ground. `+(demo?'':'The Lincoln Airport mast measures the lowest arrow, 33 feet up. ')+(real?'The three above it come from a weather model for this hour.':'The three above it are estimated from the one below, because wind picks up with height.')
    +' Bands and arrows go from white to deep blue for everyday wind, to amber from about 31 mph, red from about 40, and violet from 58, the gust speed that makes a thunderstorm severe.',-1,null,[{label:'Weather and alerts',fn:()=>wxDetail()}]);
  $('cp').insertAdjacentHTML('afterbegin','<span style="display:block;margin-bottom:8px">'+wnBars()+'</span>')}
function wnBars(){const D=WN.dk,g=Math.round(windV.gust*2.237),top=Math.max(40,g,...D.map(wnMph));
  return D.slice().reverse().map(k=>{const m=wnMph(k),c=wnCol(k.mph).map(q=>Math.round(q*255)).join(',');return `<span class="prow"><span style="width:62px;flex:none">${wnFeet(k.h)} feet</span><span class="pbar"><i style="width:${Math.round(100*m/top)}%;background:rgb(${c})"></i></span><b>${m} mph, ${k.h===10&&windV.vrb?'shifting':'from the '+wnFace(k.dir)}${k.h===10&&g>m+3?', gusts '+g:''}</b></span>`}).join('')}
