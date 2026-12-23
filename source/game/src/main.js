import * as T from 'three';
import {loadWorld,tex,waits} from './world.js';
import {loadTunnel} from './tunnel.js';
import {loadShips,Bits} from './ships.js';
import {Bolts,Trail,Rings,Wreck} from './fx.js';
import {Post} from './post.js';
import {Sound} from './sound.js';
import {phone,pad,touch,tilt,level} from './phone.js';
const $=i=>document.getElementById(i),cv=$('c'),msg=$('msg'),Q=new URLSearchParams(location.search),bad=t=>{msg.hidden=false;msg.textContent=t};
addEventListener('error',e=>bad(e.message));addEventListener('unhandledrejection',e=>bad(String(e.reason)));
T.Object3D.DEFAULT_UP.set(0,0,1);touch();cv.addEventListener('webglcontextlost',()=>bad('The phone ran out of graphics memory. Close other tabs and reload.'));
const r=new T.WebGLRenderer({canvas:cv,antialias:false,powerPreference:'high-performance'});r.outputColorSpace=T.LinearSRGBColorSpace;r.toneMapping=T.NoToneMapping;r.info.autoReset=false;r.autoClear=true;
const vec=()=>new T.Vector3(),U={uCam:{value:vec()},uSun:{value:vec()},uSunCol:{value:vec()},uTime:{value:0},uIn:{value:0},uSh:{value:[vec(),vec()]},uL:{value:[...Array(6)].map(()=>new T.Vector4())},uLC:{value:[...Array(6)].map(vec)}};
const scene=new T.Scene(),cam=new T.PerspectiveCamera(66,1,.5,30000);
const st=tex('sky');st.wrapT=T.ClampToEdgeWrapping;st.generateMipmaps=false;st.minFilter=T.LinearFilter;
const W=await loadWorld(U),skyU={t:{value:st},rot:{value:W.sun.skyRot},g:{value:W.sun.sky}},TU=await loadTunnel(U,W,skyU);scene.add(W.group,TU.group);
const sky=new T.Mesh(new T.SphereGeometry(100,48,24),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{...U,...skyU},vertexShader:'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}',
 fragmentShader:`uniform sampler2D t;uniform float rot,g;uniform vec3 uSun;varying vec3 d;void main(){vec3 v=normalize(d);float u=fract(.5-(atan(v.y,v.x)+rot)/6.2831853),w=(.5-asin(v.z)/3.14159265)*16./9.;vec3 c=textureLod(t,vec2(u,1.-min(w,.93)),0.).rgb;c=c*c*12.*g;float m=max(dot(v,uSun),0.);
 c+=vec3(1.,.58,.28)*(.4*pow(m,60.)+2.5*pow(m,900.))+vec3(1.,.8,.55)*110.*smoothstep(.99996,.99998,m);float h=smoothstep(.10,-.02,v.z);c=mix(c,vec3(.167,.186,.248)+vec3(1.,.52,.24)*(.42*pow(m,3.)+.9*pow(m,16.)),h*.85);gl_FragColor=vec4(c,1.);}`}));
sky.frustumCulled=false;sky.renderOrder=10;scene.add(sky);
const cube=new T.WebGLCubeRenderTarget(128,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter}),eye=new T.CubeCamera(1,6000,cube);
const S=await loadShips(U,cube.texture),glow=new Bits(U,900,true),dust=new Bits(U,420,false),bolts=new Bolts(U),rings=new Rings(U),wreck=new Wreck(U),tipL=new Trail(U,[.75,.9,1.15],.07,3.5),tipR=new Trail(U,[.75,.9,1.15],.07,3.5),wake=new Trail(U,[6,1.2,.35],.42,16),FX=[S.hero.g,S.shrike.g,glow.m,dust.m,bolts.m,rings.g,wreck.m,tipL.m,tipR.m,wake.m];scene.add(...FX);
const TIP=(()=>{const a=S.hero.g.children[0].geometry.attributes.position;let k=0;for(let i=0;i<a.count;i++)if(a.getX(i)>a.getX(k))k=i;return[a.getX(k),a.getY(k),a.getZ(k)]})();
const post=new Post(r,U),snd=new Sound();
// picture quality steps down by itself on a slower computer, so the ride stays smooth
const LEVEL=phone?[[1.5,2,.7],[1.2,0,.55],[.95,0,.45],[.75,0,.35]]:[[1.5,4,1],[1,4,.8],[.8,2,.6],[.6,0,.45]];let lv=0;
function size(){const [m,sm,lod]=LEVEL[lv],d=phone?Math.min(devicePixelRatio,m,+(Q.get('dpr')||9)):Math.min(devicePixelRatio,+(Q.get('dpr')||9))*Math.min(1,m/Math.min(1.5,Math.max(1,devicePixelRatio))),w=innerWidth,h=innerHeight;r.setPixelRatio(d);r.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();post.size(Math.round(w*d),Math.round(h*d),sm);W.setLod(lod)}addEventListener('resize',size);size();
// ---------- the chase. a ship's place: s along the track, u to the right, h above the floor
const END=9300,TIN=4800,TOUT=7400,R=TU.J.rad,key={},clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)},damp=(a,b,k,dt)=>b+(a-b)*Math.exp(-k*dt);
const DMG=.0025,AIM=phone?12:9; // a thumb is less exact than keys, so the guns lock on a little sooner
let G,auto=Q.has('auto'),mute=false,frameN=0;
const fresh=()=>({mode:'ride',t:0,s:40,u:0,h:20,vu:0,vh:0,v:150,vs:150,lag:0,ix:0,iy:0,rv:0,pv:0,yv:0,kick:0,kv:0,ts:1,slow:0,near:new Set(),bo:0,stage:0,croll:0,roll:0,pitch:0,yaw:0,shield:1,boost:1,b:0,heat:0,cool:0,gun:1,shake:0,hurt:0,
 e:{s:250,u:0,h:22,vu:0,vh:0,v:170,ax:0,ay:0,tu:0,th:22,burn:0,nb:3,hp:1,roll:0,hit:0,dead:0,seed:Math.random()*9},shots:[],flash:0,fp:vec(),gird:new Set(),cu:0,ch:26,fov:66,note:'',nt:0});
const place=(s,u,h,o=vec())=>{const t=W.track.at(s);return o.set(t.x+t.nx*u,t.y+t.ny*u,t.z+h)};
const inside=s=>s>TIN&&s<TOUT;
// keeps a ship out of walls, floor and roof. returns how hard it touched
// close to a surface the air pushes back, so a touch is a slide and never a snap
function bound(o,m){let k=0;const soft=(gap,v)=>v>0?Math.min(v,Math.max(0,gap)*5.5+5):v;
 if(inside(o.s)){const y=o.h-17,l=Math.hypot(o.u,y)||1,n=(o.u*o.vu+y*o.vh)/l,c=n-soft(R-m-1.6-l,n);o.vu-=c*o.u/l;o.vh-=c*y/l}
 else if(o.s<TIN){o.vu=soft(W.wall(o.s,o.h,1)-o.u,o.vu);o.vu=-soft(o.u+W.wall(o.s,o.h,-1),-o.vu);o.vh=-soft(o.h-6,-o.vh);o.vh=soft(56-o.h,o.vh)}
 const near=ss(TIN-170,TIN-10,o.s);
 if(inside(o.s)||near>0){const y=o.h-17,l=Math.hypot(o.u,y),lim=(inside(o.s)?R-m-1.6:mix(90,R-m-1.6,near));if(l>lim){k=l-lim;o.u*=lim/l;o.h=17+y*lim/l;const n=o.u/l*o.vu+(o.h-17)/l*o.vh;if(n>0){o.vu-=1.5*n*o.u/l;o.vh-=1.5*n*(o.h-17)/l}}}
 if(o.s<TIN){for(const d of[-1,1]){const w=W.wall(o.s,o.h,d);if(o.u*d>w){k=Math.max(k,o.u*d-w);o.u=d*w;if(o.vu*d>0)o.vu*=-.45}}if(o.h<6){k=Math.max(k,(6-o.h)*.5);o.h=6;o.vh=Math.abs(o.vh)*.4}if(o.h>56){o.h=56;o.vh=Math.min(0,o.vh)}}
 else if(o.s>TOUT){const f=TU.sea-W.track.at(o.s).z+5;if(o.h<f){o.h=f;o.vh=Math.abs(o.vh)*.3}o.h=Math.min(o.h,90);o.u=clamp(o.u,-140,140)}return k}
const mix=(a,b,t)=>a+(b-a)*t;
// where to fly to miss the next girder
function dodge(s,u,h){for(const [gs,t,sh,th] of TU.J.girders)if(gs>s-4&&gs<s+230){const c=Math.cos(t),z=Math.sin(t),side=sh>0?-1:1,w=sh+side*(Math.max(8.5,th+7)),cl=clamp(w,-13,13);return[-z*cl,17+c*cl]}return null}
// the rock towers: go round on the open side
const SPIRES=W.track.spires,around=(s,u)=>{for(const [ps,pu,pr] of SPIRES)if(ps>s-12&&ps<s+330){const d=pu>0?-1:1,lim=pu+d*(pr+9);return d<0?Math.min(u,lim):Math.max(u,lim)}return u};
// second-order follow: starts softly, may overshoot a little, never snaps
const spring=(o,x,v,to,f,z,dt)=>{const w=6.2832*f;o[v]+=(w*w*(to-o[x])-2*z*w*o[v])*dt;o[x]+=o[v]*dt};
const noise=(t,k)=>Math.sin(t*1.7+k)*.4+Math.sin(t*2.9+k*2.3)*.35+Math.sin(t*4.3+k*4.1)*.25;
function burst(p,n,sp,col,size,life){for(let i=0;i<n;i++){const a=Math.random()*6.28,b=Math.acos(Math.random()*2-1),v=sp*(.3+Math.random());glow.add(p.x,p.y,p.z,Math.sin(b)*Math.cos(a)*v,Math.sin(b)*Math.sin(a)*v,Math.cos(b)*v,size*(.5+Math.random()),life*(.4+Math.random()),col,{len:.5+Math.random()*1.6,drag:1.2})}}
function boom(p,k,v){G.flash=1.6*k;G.fp.copy(p);burst(p,130*k,75,[30,12,3],.13,1.3);for(let i=0;i<26*k;i++){const a=()=>(Math.random()-.5)*26*k;glow.add(p.x+a()*.15,p.y+a()*.15,p.z+a()*.15,a()+v.x,a()+v.y,a()+v.z,2+3*Math.random(),.5+.6*Math.random(),[9,2.8,.5],{grow:9,drag:2.2})}for(let i=0;i<26*k;i++){const a=()=>(Math.random()-.5)*20*k;dust.add(p.x,p.y,p.z,a()+v.x*.8,a()+v.y*.8,a()+4,3,2+2*Math.random(),[.05,.045,.045],{grow:7,al:.75,drag:1})}rings.add(p,34*k,.55,[16,8,3]);rings.add(p,75*k,1.1,[4,2.4,1.4]);snd.play('blast',1.25,1,0,.85)}
let shown=0;const say=(t,n=2)=>{G.note=t;G.nt=n};
function card(t,p,go){$('t').textContent=t;$('p').textContent=p;$('go').innerHTML=phone?`<kbd>Tap</kbd> to ${go}`:`<kbd>Enter</kbd> ${go}`;shown=performance.now();$('card').classList.remove('off');document.body.classList.add('quiet')}
function begin(){G=fresh();$('card').classList.add('off');document.body.classList.remove('quiet');post.has=false;for(const q of[tipL,tipR,wake])q.clear();say('Stop them before the open sea',3.5)}
function step(dt){const g=G,e=g.e;g.t+=dt;g.nt-=dt;
 if(g.slow>0){g.slow-=dt/g.ts}let x=(key.KeyD||key.ArrowRight?1:0)-(key.KeyA||key.ArrowLeft?1:0),y=(key.KeyW||key.ArrowUp?1:0)-(key.KeyS||key.ArrowDown?1:0),fire=key.Space||pad.fire,bo=key.ShiftLeft||key.ShiftRight||pad.boost;x=clamp(x+pad.x,-1,1);y=clamp(y+pad.y,-1,1);
 if(auto||g.mode==='menu'){const d=inside(g.s)||g.s>TIN-200?dodge(g.s,g.u,g.h)||[0,17]:[around(g.s,e.u*.7),clamp(e.h-2,12,40)];x=clamp((d[0]-g.u)*.3-g.vu*.06,-1,1);y=clamp((d[1]-g.h)*.14-g.vh*.05,-1,1);fire=auto&&e.s-g.s<300&&g.t>+(Q.get('hold')||4);bo=e.s-g.s>85&&(g.boost>.35||g.b>.5)}
 if(g.mode==='lost'){x=y=0;fire=bo=0}
 const inn=inside(g.s);
 g.b=damp(g.b,bo&&g.boost>.02?1:0,7,dt);if(bo&&!g.bo&&g.boost>.15&&g.mode==='ride'){snd.play('surge',.9,1,0,.2);g.shake=Math.max(g.shake,.45);g.kv-=5}g.bo=bo;g.boost=clamp(g.boost+(bo?-.19:.12)*dt,0,1);
 g.v=damp(g.v,g.mode==='lost'?60:150+72*g.b-30*g.hurt,2.2,dt);g.s+=g.v*dt;g.vs=damp(g.vs,g.v,1.6,dt);g.lag=damp(g.lag,(g.v-g.vs)*.17,6,dt);g.ix=damp(g.ix,x,14,dt);g.iy=damp(g.iy,y,14,dt);
 g.vu=damp(g.vu,g.ix*56,5,dt);g.vh=damp(g.vh,g.iy*42-(g.mode==='lost'?22:0),5,dt);g.u+=g.vu*dt;g.h+=g.vh*dt;
 // the road bends under the ship: it drifts outward a little and has to be flown
 const a=W.track.at(g.s),b=W.track.at(g.s+20),bend=(a.tx*b.ty-a.ty*b.tx)/20;g.u+=bend*g.v*g.v*(inside(g.s)?.1:.35)*dt;
 spring(g,'roll','rv',-g.ix*1.05+bend*60,1.9,.62,dt);spring(g,'pitch','pv',g.iy*.3,2,.65,dt);spring(g,'yaw','yv',g.ix*.2,1.8,.7,dt);spring(g,'kick','kv',0,5,.5,dt);g.hurt=damp(g.hurt,0,1.6,dt);g.shake=Math.max(0,g.shake-1.5*dt);
 const p=place(g.s,g.u,g.h),k=bound(g,4.2);
 if(k>0&&g.mode==='ride'&&!(g.cool2>g.t)){g.cool2=g.t+.35;g.shield-=.1+Math.min(.12,k*.04);g.hurt=1;g.shake=1;snd.play('thud',.9,1.15,Math.sign(g.u)*.5,.4);const d=place(g.s+3,g.u+Math.sign(g.u)*4,g.h);burst(d,60,55,[30,14,4],.08,.6)}
 for(const q of TU.J.girders)if(Math.abs(q[0]-g.s)<4&&!g.gird.has(q)){const w=-g.u*Math.sin(q[1])+(g.h-17)*Math.cos(q[1]);if(Math.abs(w-q[2])<q[3]+1.5){g.gird.add(q);if(g.mode==='ride'){g.shield-=.34;g.hurt=1;g.shake=1.3;snd.play('thud',1.2,.9,0,.6);burst(p,60,50,[34,16,5],.1,.8)}}else if(Math.abs(w-q[2])<q[3]+6&&!g.gird.has(q)){g.gird.add(q);miss(0)}}
 for(const q of SPIRES){const ds=q[0]-g.s,du=g.u-q[1],d=Math.sign(du)||1;if(Math.abs(ds)<9&&g.h<q[3]&&!g.near.has(q)){const m=Math.abs(du);if(m<q[2]-1){g.near.add(q);g.vu=d*75;if(g.mode==='ride'){g.shield-=.28;g.hurt=1;g.shake=1.3;snd.play('thud',1.2,.85,-d*.5,.6);burst(p,70,60,[34,16,5],.1,.8)}}else if(ds<0){g.near.add(q);if(m<q[2]+11)miss(-d)}}}
 // the prey: keeps ahead, weaves, burns away when you get close, and is slowed by every hit
 if(!e.dead){const gap=e.s-g.s;if(g.t>e.nb&&gap<125&&g.mode==='ride'){e.nb=g.t+6+3*Math.random();e.burn=1.5;snd.play('surge',.5,.8,clamp((e.u-g.u)/30,-.7,.7));const c=place(e.s-8,e.u,e.h);rings.add(c,13,.4,[14,4,1.2])}e.burn=Math.max(0,e.burn-dt);
  const want=162+(gap<45?58:gap<70?34:gap<95?12:gap>290?-34:gap>200?-14:0)+14*Math.sin(g.t*.31+e.seed)-(1-e.hp)*12+(e.burn>0?46:0);e.v=damp(e.v,want+g.b*22,2,dt);e.s+=e.v*dt;
  const d=e.s>TIN-260&&e.s<TOUT?dodge(e.s,e.u,e.h)||[4*Math.sin(g.t*1.7),17+4*Math.cos(g.t*1.3)]:[17*Math.sin(g.t*.83+e.seed)+9*Math.sin(g.t*1.9),24+11*Math.sin(g.t*.57+e.seed*2)];if(e.hit>.3&&!(e.jink>g.t)){e.jink=g.t+1.6;e.ju=(Math.random()<.5?-1:1)*(8+6*Math.random());e.jh=(Math.random()-.4)*12}if(e.jink>g.t+.5&&!(e.s>TIN-260&&e.s<TOUT)){d[0]+=e.ju;d[1]+=e.jh}if(e.s<TIN-260)d[0]=around(e.s,d[0]);e.tu=damp(e.tu,d[0],6,dt);e.th=damp(e.th,d[1],6,dt);
  const ax=clamp((e.tu-e.u)*.17-e.vu*.05,-1,1),ay=clamp((e.th-e.h)*.17-e.vh*.05,-1,1);e.ax=damp(e.ax,ax,12,dt);e.ay=damp(e.ay,ay,12,dt);
  e.vu=damp(e.vu,e.ax*66,5,dt);e.vh=damp(e.vh,e.ay*50,5,dt);e.u+=e.vu*dt;e.h+=e.vh*dt;bound(e,6.5);e.roll=damp(e.roll,-e.ax*1.35,6,dt);e.hit=damp(e.hit,0,9,dt)}
 // shots: each flies along the track and leans toward the prey if it was well aimed
 g.cool-=dt;if(fire&&g.cool<0&&g.mode==='ride'){g.cool=.11;const gap=Math.max(30,e.s-g.s),aim=!e.dead&&gap<300&&Math.abs(e.u-g.u)<AIM&&Math.abs(e.h-g.h)<AIM-1;for(const w of[-1,1])g.shots.push({s:g.s+1,u:g.u+w*5.2*Math.cos(g.roll),h:g.h-.6-w*5.2*Math.sin(g.roll),t:1.1,v:g.v+430,s0:g.s+1,vu:aim?0:g.vu*.3,vh:aim?0:g.vh*.3,aim,w,n:0});snd.play('laser',.55,1,0,.12);g.kv-=2.2;g.muz=1}
 for(const q of g.shots){q.t-=dt;const o=q.s;q.s+=q.v*dt;q.u+=q.vu*dt;q.h+=q.vh*dt;if(q.aim&&!e.dead){const k=1-Math.exp(-15*dt);q.u+=(e.u-q.u)*k;q.h+=(e.h-q.h)*k}
  if(!e.dead&&o<=e.s+4&&q.s>=e.s-4&&Math.hypot(q.u-e.u,q.h-e.h)<7){q.t=0;e.hp-=DMG;if(e.s<TIN+500)e.hp=Math.max(e.hp,.14);e.hit=1;if(!(g.hs>g.t)){g.hs=g.t+.07;snd.play('clang',.42,1.25-.35*e.hp,clamp((e.u-g.u)/40,-.5,.5),.1)}g.mk=1;burst(place(e.s-3,e.u,e.h),12,42,[34,12,3],.12,.4);if(e.hp<(g.stage?.36:.68)&&g.stage<2){g.stage++;hurtPrey()}if(e.hp<=0){e.dead=g.t;e.p=place(e.s,e.u,e.h);const c=W.track.at(e.s);const fly=vec().set(c.tx*105,c.ty*105,0);boom(e.p,1.7,fly);wreck.burst(e.p,fly,70,42);g.mode='won';g.shake=1.5;g.slow=1.15;setTimeout(()=>G===g&&card('Target down',`Caught in ${g.dt.toFixed(1)} seconds, with ${Math.round(Math.max(0,g.shield)*100)}% shield left.`,'fly again'),2600);g.dt=g.t}}
  else if(q.t>0&&q.s<TIN&&(q.u>W.wall(q.s,q.h,1)+6||-q.u>W.wall(q.s,q.h,-1)+6||q.h<1)){q.t=0;const c=place(q.s-3,q.u,Math.max(1,q.h));burst(c,10,24,[26,9,3],.09,.5);dust.add(c.x,c.y,c.z,0,0,5,2,1.2,[.42,.30,.22],{grow:8,al:.6})}
  else if(q.t>0&&inside(q.s)&&Math.hypot(q.u,q.h-17)>R-2){q.t=0;burst(place(q.s-3,q.u,q.h),10,24,[26,9,3],.09,.5)}}
 g.shots=g.shots.filter(q=>q.t>0);
 if(g.mode==='ride'){if(g.shield<=0){g.mode='lost';boom(p,1,vec().set(a.tx*90,a.ty*90,0));wreck.burst(p,vec().set(a.tx*90,a.ty*90,0),50,34);g.shake=1.5;g.slow=.7;setTimeout(()=>G===g&&card('Ship lost','The walls won. Give the bends more room.','try again'),1900)}else if(e.s>END){g.mode='lost2';card('They got away','They reached the open sea. Boost on the straights and shoot sooner.','try again')}}
 if(e.s>END+900)e.s=END+900;if(g.s>END+700)g.s=END+700;
 // dust from the floor under a low ship, spray over the sea, specks in the air that show the speed
 for(const o of[g,e])if(!(o===e&&e.dead)&&!(o===g&&g.mode==='lost')&&o.s<TIN&&o.h<26&&Math.random()<dt*95*(1-o.h/28)){const c=place(o.s-7,o.u+(Math.random()-.5)*7,1);dust.add(c.x,c.y,c.z,(Math.random()-.5)*9+a.tx*22,(Math.random()-.5)*9+a.ty*22,5+5*Math.random(),1.5,1.3+Math.random(),W.litAt(o.s,o.u)>.5?[.85,.52,.31]:[.20,.165,.16],{grow:7,al:.42,drag:.9})}
 if(Math.random()<dt*(70+260*g.b)){const an=Math.random()*6.283,ra=9+30*Math.random(),c=place(g.s+110+90*Math.random(),g.cu+Math.cos(an)*ra,Math.max(2,g.ch+Math.sin(an)*ra*.8)),t=W.track.at(g.s+150),L=2+g.v*.02+9*g.b;glow.add(c.x,c.y,c.z,t.tx*.01,t.ty*.01,t.dz*.01,.05,1.5,inn?[1.6,1.8,2.4]:[2.4,1.7,1.1],{len:L,al:.35+.45*g.b})}
 if(!e.dead&&e.hp<.55&&Math.random()<dt*50){const c=place(e.s-4,e.u,e.h);dust.add(c.x,c.y,c.z,a.tx*50,a.ty*50,3,1,1.1,[.04,.037,.037],{grow:6,al:.7});if(e.hp<.3)glow.add(c.x,c.y,c.z,a.tx*60,a.ty*60,2,1,.3,[9,3,.6],{grow:3})}
}
function miss(side){const g=G;if(g.mode!=='ride')return;g.boost=Math.min(1,g.boost+.22);g.shake=Math.max(g.shake,.5);snd.play('whoosh',1,1.1,side*.7);say('Close one. Boost up',1.1)}
function hurtPrey(){const g=G,e=g.e,c=W.track.at(e.s),p=place(e.s-3,e.u,e.h),v=vec().set(c.tx*e.v*.8,c.ty*e.v*.8,4);burst(p,60,60,[34,14,4],.13,.8);rings.add(p,20,.45,[14,7,3]);wreck.burst(p,v,12,20);g.flash=.7;g.fp.copy(p);g.shake=Math.max(g.shake,.7);g.slow=.12;snd.play('thud',1,.8,0,.4);snd.play('clang',.7,.7)}
const q1=new T.Quaternion(),M=new T.Matrix4(),ex=vec(),ey=vec(),ez=vec();
function pose(o,s,u,h,roll,pitch,yaw){place(s,u,h,o.position);const t=W.track.at(s),dz=t.dz;ey.set(t.tx+t.nx*yaw,t.ty+t.ny*yaw,dz+pitch).normalize();ex.crossVectors(ey,ez.set(0,0,1)).normalize();ez.crossVectors(ex,ey);M.makeBasis(ex,ey,ez);o.quaternion.setFromRotationMatrix(M).multiply(q1.setFromAxisAngle(ey.set(0,1,0),-roll))}
function draw(dt){const g=G,e=g.e;U.uTime.value+=dt;
 pose(S.hero.g,g.s+g.kick*.35,g.u,g.h,g.roll,g.pitch,g.yaw);S.hero.g.visible=g.mode!=='lost'||false;pose(S.shrike.g,e.s,e.u,e.h,e.roll+Math.sin(g.t*.7)*.2,e.vh*.004,e.vu*.004);S.shrike.g.visible=!e.dead;
 const fl=1+.09*noise(U.uTime.value*14,1);S.hero.u.uHeat.value=(.75+.9*g.b)*fl;S.shrike.u.uHeat.value=(.9+.25*(1-e.hp)+.9*Math.min(1,e.burn))*fl;S.shrike.u.uHit.value=e.hit;for(const f of S.hero.fire)f.scale.set(1-.2*g.b,(3.2+4.2*g.b)*fl,1-.2*g.b);for(const f of S.shrike.fire)f.scale.set(1+.25*Math.min(1,e.burn),(7+8*Math.min(1,e.burn))*fl,1+.25*Math.min(1,e.burn));
 for(const [o,q] of[[S.hero,g],[S.shrike,e]]){const v=inside(q.s)?0:q.s<TIN?W.litAt(q.s,q.u):1;o.u.uLit.value=damp(o.u.uLit.value,v,7,dt)}
 // camera: behind and above, late in the bends, wider when fast
 g.cu=damp(g.cu,g.u*.84,5.5,dt);g.ch=damp(g.ch,g.h+3.3,6.5,dt);const inn=inside(g.s),back=16.2-1.6*g.b+clamp(g.lag,-3,8);const cs=g.s-back;let cu=g.cu,ch=g.ch;for(const q of SPIRES){const k=ss(26,10,Math.abs(q[0]-cs));if(k>0&&ch<q[3]+4){const d=Math.sign(g.u-q[1])||1,m=q[2]+3.5-(cu-q[1])*d;if(m>0)cu+=d*m*k}}if(inn||inside(cs)||g.s>TIN-60&&g.s<TIN+60){const y=ch-17,l=Math.hypot(cu,y),m=R-4.2;if(l>m){cu*=m/l;ch=17+y*m/l}}
 const tt=U.uTime.value,tr=Math.min(1.3,g.shake),sh=tr*tr*1.1,n=k=>noise(tt*9,k);place(cs,cu+n(31)*sh*.6,ch+n(37)*sh*.6,cam.position);const L=place(g.s+46,g.cu*.7+g.u*.3+g.vu*.12,g.ch*.55+g.h*.45+g.vh*.1-1.6);
 g.fov=damp(g.fov,68+17*g.b+(inn?5:0)+clamp((g.v-150)*.03,-4,4),4,dt);const vf=cam.aspect<1?2*Math.atan(Math.tan(g.fov*.00872665)*mix(1,1/cam.aspect,.55))*57.29578:g.fov;if(Math.abs(cam.fov-vf)>.01){cam.fov=vf;cam.updateProjectionMatrix()}cam.up.set(0,0,1);cam.lookAt(L);cam.rotateZ((g.croll=damp(g.croll,g.roll,5,dt))*.3+n(23)*sh*.022);cam.updateMatrixWorld();U.uCam.value.copy(cam.position);sky.position.copy(cam.position);
 U.uIn.value=damp(U.uIn.value,g.s>TIN+20&&g.s<TOUT-60?1:0,2.4,dt);
 post.fin.uniforms.uExp.value=damp(post.fin.uniforms.uExp.value,inn&&g.s<TOUT-120?2.1:g.s>TOUT-120?.82:1.5,1.3,dt);
 // lights that move
 const li=(i,p,w,c,k)=>{U.uL.value[i].set(p.x,p.y,p.z,w);U.uLC.value[i].set(...c).multiplyScalar(k)};const hp=vec().set(0,-8,0).applyMatrix4(S.hero.g.updateMatrixWorld()||S.hero.g.matrixWorld),ep=vec().set(0,-8,0).applyMatrix4((S.shrike.g.updateMatrixWorld(),S.shrike.g.matrixWorld));
 li(0,hp,S.hero.g.visible?60:0,[.45,.9,1.9],(.7+1.1*g.b)*fl);li(1,ep,e.dead?0:75,[2.6,.55,.2],1.3*fl);
 const near=g.shots.slice(-3);for(let i=0;i<3;i++){const q=near[i];if(q)li(2+i,place(q.s,q.u,q.h),inn?26:40,[.7,2.2,1.],inn?.3:.7);else U.uL.value[2+i].w=0}
 g.flash*=Math.exp(-3.2*dt);li(5,g.fp,g.flash>.02?230:0,[9,4,1.4],g.flash*(inn?2.2:5));
 const bl=[],b1=vec();for(const q of g.shots){q.go=(q.go||0)+430*dt;const len=clamp(q.go,5,36),a=place(q.s,q.u,q.h),b=place(q.s-len,q.u-(q.u-(q.pu??q.u))*.6,q.h-(q.h-(q.ph??q.h))*.6,b1),l=11*2;q.pu=q.pu??q.u;q.ph=q.ph??q.h;bl.push({x:(a.x+b.x)/2,y:(a.y+b.y)/2,z:(a.z+b.z)/2,dx:(a.x-b.x)/l,dy:(a.y-b.y)/l,dz:(a.z-b.z)/l,k:Math.min(1,q.t*6)})}bolts.set(bl);
 g.muz=(g.muz||0)*Math.exp(-26*dt);if(g.muz>.5)for(const w of[-1,1]){const m=place(g.s+.8,g.u+w*5.2*Math.cos(g.roll),g.h-.6-w*5.2*Math.sin(g.roll)),t=W.track.at(g.s);glow.add(m.x,m.y,m.z,t.tx*g.v,t.ty*g.v,0,.75,.035,[6,26,10],{al:g.muz})}
 const mw=S.hero.g.matrixWorld,ta=clamp(Math.abs(g.ix)*.5+g.b*.6+Math.abs(g.roll)*.3-.1,0,1)*(S.hero.g.visible?1:0),tn=U.uTime.value;tipR.push(vec().set(...TIP).applyMatrix4(mw),ta,tn);tipL.push(vec().set(-TIP[0],TIP[1],TIP[2]).applyMatrix4(mw),ta,tn);if(!e.dead)wake.push(vec().set(0,-6,.8).applyMatrix4(S.shrike.g.matrixWorld),.35+.65*Math.min(1,e.burn),tn);for(const [q,l] of[[tipL,.4],[tipR,.4],[wake,.5]])q.draw(cam.position,tn,l);
 rings.step(dt,cam);wreck.step(dt);const pb=post.blur.uniforms,pf=post.fin.uniforms;pb.uRad.value=damp(pb.uRad.value,.3+1.1*g.b+.6*g.hurt,6,dt);pf.uCA.value=damp(pf.uCA.value,.45*g.b+.9*g.hurt+.5*Math.min(1,g.flash),8,dt);
 U.uSh.value[0].copy(S.hero.g.visible?S.hero.g.position:ez.set(0,0,-9e3));U.uSh.value[1].copy(e.dead?ez.set(0,0,-9e3):S.shrike.g.position);
 glow.step(dt);dust.step(dt);
 r.info.reset();TU.update(g.s);
 // the hull's mirror picture: one of its six sides each frame, so no frame is heavier than the rest
 {const f=frameN++%6,v=FX.map(o=>[o,o.visible,o.visible=false]);W.update(cam,g.s,true);if(!eye.ok){eye.ok=1;eye.position.copy(S.hero.g.position);eye.update(r,scene)}if(!f)eye.position.copy(S.hero.g.position).z+=1.5;eye.updateMatrixWorld();const c=U.uCam.value.clone();U.uCam.value.copy(eye.position);cube.texture.generateMipmaps=f===5;r.setRenderTarget(cube,f);r.clear();r.render(scene,eye.children[f]);r.setRenderTarget(null);U.uCam.value.copy(c);for(const [o,k] of v)o.visible=k}
 const tris=W.update(cam,g.s);post.render(scene,cam,.5);
 // words
 if(frameN%3===0){const gap=Math.max(0,e.s-g.s);$('d').textContent=e.dead?'':Math.round(gap)+' m';$('note').textContent=pad.wait&&g.mode==='ride'?'Hold the phone level':g.nt>0?g.note:'';$('v').textContent=Math.round(g.v*7.2);$('sh').firstChild.style.transform=`scaleX(${clamp(g.shield,0,1)})`;$('sh').className='bar'+(g.shield<.35?' low':'');$('bo').firstChild.style.transform=`scaleX(${g.boost})`}
 const m=$('mark'),p=S.shrike.g.position.clone().project(cam),ok=!e.dead&&g.mode==='ride'&&p.z<1;m.style.opacity=ok?1:0;if(ok){g.mk=(g.mk||0)*Math.exp(-11*dt);m.style.transform=`translate(${(p.x*.5+.5)*innerWidth}px,${(.5-p.y*.5)*innerHeight}px) scale(${1+.45*g.mk})`;m.className=e.s-g.s<300&&Math.abs(e.u-g.u)<AIM&&Math.abs(e.h-g.h)<AIM-1?'on':''}
 $('veil').style.opacity=g.hurt*.16;
 const w=inn?R-Math.hypot(g.u,g.h-17):g.s<TIN?Math.min(W.wall(g.s,g.h,1)-g.u,W.wall(g.s,g.h,-1)+g.u):40;snd.set(g.v,g.b,inn,clamp(1-w/14,0,1),.35+.65*g.ts);return tris}
let going=false;const start=async()=>{if(going)return;going=true;snd.start();if(phone&&!document.fullscreenElement)try{document.documentElement.requestFullscreen?.({navigationUI:'hide'}).then(()=>screen.orientation?.lock?.('landscape')).catch(()=>{})}catch{}if(mute)snd.master.gain.value=0;if(phone){const ok=await tilt();level();if(!ok&&!start.told){start.told=1;setTimeout(()=>say('Tilt is off here. Left thumb flies',4),50)}}going=false;if(G.mode!=='ride')begin()};
addEventListener('keydown',e=>{key[e.code]=true;if(['Space','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code))e.preventDefault();if(e.code==='Enter'&&!e.repeat)start();if(e.code==='KeyM'&&!e.repeat)hush()});addEventListener('keyup',e=>key[e.code]=false);addEventListener('blur',()=>{for(const k in key)key[k]=false});const hush=()=>{mute=!mute;if(snd.x)snd.master.gain.value=mute?0:.8;$('mute').textContent=mute?'Sound off':'Sound on'};$('mute').addEventListener('click',e=>{e.stopPropagation();hush()});
// phones allow sound only from a finished tap, so the start waits for the finger to lift
cv.parentNode.addEventListener('click',()=>{if(!$('card').classList.contains('off')&&performance.now()-shown>600)start()});document.addEventListener('visibilitychange',()=>{if(snd.x)document.hidden?snd.x.suspend():snd.x.resume()});if(phone){$('keys').innerHTML=(self!==top?'Left thumb flies. Right thumb fires and boosts. ':'Tilt the phone to fly. Left thumb boosts, right thumb fires. ')+'<span id="turn">Turn the phone sideways.</span>';addEventListener('touchend',()=>{if(snd.x&&snd.x.state!=='running')snd.x.resume()});$('go').innerHTML='<kbd>Tap</kbd> to start'}
G=fresh();G.mode='menu';document.body.classList.add('quiet');$('p').textContent='They stole it. You have one canyon and one tunnel to bring them down before the open sea.';
let last=performance.now();const tick=d0=>{const g=G;g.ts=g.slow>0?Math.max(.14,g.ts-d0*14):Math.min(1,g.ts+d0*1.9);const dt=d0*g.ts,n=Math.max(1,Math.ceil(dt/.0085));for(let i=0;i<n;i++)step(dt/n);if(G.mode==='menu'&&G.s>4300)G=Object.assign(fresh(),{mode:'menu'});return draw(dt)};
window.GAME={snd,r,W,TU,cam,S,tick,step,draw,begin,key,get g(){return G},ready:false,set auto(v){auto=v},goto(s,gap=75){begin();G.s=s;G.e.s=s+gap;G.nt=0;const d=inside(s)?dodge(s,0,17)||[0,17]:[0,20];[G.u,G.h]=d;const f=inside(s+gap)?dodge(s+gap,0,17)||[0,17]:[5,24];[G.e.u,G.e.h]=f;G.cu=G.u*.86;G.ch=G.h+3.6}};
Promise.all(waits).then(()=>{window.bar?.(1);setTimeout(()=>{msg.hidden=true;GAME.ready=true},260)});
// time between pictures is averaged over a few of them: the screen shows them evenly, the clock does not
const ds=[];let sum=0,cnt=0,was=0,lock=false;function pace(d){if(lock||Q.has('dpr')||document.hidden)return;sum+=d;if(++cnt<70)return;const m=sum/cnt;sum=cnt=0;if(was&&m>was*.93){lv--;lock=true;size();return}was=0;if(m>.0195&&lv<LEVEL.length-1){was=m;lv++;size();cnt=-15;sum=0}}
if(!Q.has('still'))r.setAnimationLoop(t=>{const d=(t-last)/1e3;last=t;if(d>.12||d<=0){ds.length=0;tick(1/60);return}ds.push(d);if(ds.length>8)ds.shift();if(cnt<0)cnt++;else if(GAME.ready)pace(d);tick(Math.min(.05,ds.reduce((a,b)=>a+b)/ds.length))});
Object.defineProperty(GAME,'lv',{get:()=>lv});
