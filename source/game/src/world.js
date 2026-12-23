// The canyon: every rock drawn from two versions (fine close by, thin far off), lit by the light traced in build/light.py
import {phone} from './phone.js';
import * as T from 'three';
import {data,json,picture} from './load.js';
import {COMMON} from './glsl.js';
const J_S0=4800;const tl=new T.TextureLoader(),P='tex/';
export const waits=[];export const tex=(n,srgb)=>{let ok,no;waits.push(new Promise((a,b)=>{ok=a;no=b}));const f=P+(phone?'m/':'')+n+'.webp',t=new T.Texture();picture(f).then(u=>tl.load(u,q=>{t.image=q.image;t.needsUpdate=true;if(u.startsWith('blob:'))URL.revokeObjectURL(u);ok()},undefined,()=>no('missing picture: '+n)),no);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=phone?4:8;if(srgb)t.colorSpace=T.SRGBColorSpace;return t};
const TINT={mountainside:[1.35,.93,.72],namaqualand_boulder_02:[1.1,.85,.7],namaqualand_boulder_03:[.95,.72,.58]};
export async function loadWorld(U){
 const [J,B,K]=await Promise.all([json('world/canyon.json'),data('world/canyon.bin'),json('world/track.json')]);
 const f32=([a,n])=>new Float32Array(B,a,n),i8=([a,n])=>new Int8Array(B,a,n),u8=([a,n])=>new Uint8Array(B,a,n),u16=([a,n])=>new Uint16Array(B,a,n),u32=([a,n])=>new Uint32Array(B,a,n);
 const group=new T.Group(),track=makeTrack(K);
 // light of every point of every rock, one picture
 const LW=2048,LH=Math.ceil(J.points/LW),ld=new Uint8Array(LW*LH*4);ld.set(u8(J.light));
 const lt=new T.DataTexture(ld,LW,LH,T.RGBAFormat,T.UnsignedByteType);lt.needsUpdate=true;
 U.uSun.value.fromArray(J.sun.dir);U.uSunCol.value.fromArray(J.sun.color).multiplyScalar(J.sun.power/Math.PI);
 const sand={tSand:{value:tex('dry_riverbed_rock_diff',1)},tSandN:{value:tex('dry_riverbed_rock_nor_gl')},tCliff:{value:tex('cliff_side_diff',1)},tCliffN:{value:tex('cliff_side_nor_gl')},tAer:{value:tex('aerial_rocks_02_diff',1)}};
 const kinds=[];
 for(const [name,k] of Object.entries(J.kinds)){
  const M=f32(k.mat),n=k.count,info=[];
  for(let i=0;i<n;i++){const x=M[i*16+12],y=M[i*16+13],s=track.near(x,y),e=M.subarray(i*16,i*16+16);const big=Math.max(Math.hypot(e[0],e[1],e[2]),Math.hypot(e[4],e[5],e[6]),Math.hypot(e[8],e[9],e[10]));info.push({x,y,z:M[i*16+14],s,fz:track.at(s).z,base:k.first+i*k.points,r:big*(name==='mountainside'?8:3),big:big>6})}
  const mat=new T.ShaderMaterial({uniforms:{...U,...sand,tL:{value:lt},tD:{value:tex(name+'_diff',1)},tN:{value:tex(name+'_nor_gl')},uTint:{value:new T.Vector3(...TINT[name])},uDet:{value:1}},
   vertexShader:/*glsl*/`precision highp sampler2D;attribute vec3 li,lw;attribute vec4 inst;uniform sampler2D tL;varying vec3 vP,vN;varying vec2 vUv;varying vec4 vL;varying float vF;
    vec4 pt(float i){int k=int(inst.x+i+.5);return texelFetch(tL,ivec2(k%${LW},k/${LW}),0);}
    void main(){vec4 a=pt(li.x)*lw.x+pt(li.y)*lw.y+pt(li.z)*lw.z;vL=vec4(a.rgb*a.rgb*${J.range.toFixed(1)},a.a);
     vec4 w=instanceMatrix*vec4(position,1.);vP=w.xyz;vN=mat3(instanceMatrix)*normal;vUv=uv;vF=inst.y;gl_Position=projectionMatrix*viewMatrix*w;}`,
   fragmentShader:COMMON+/*glsl*/`uniform sampler2D tD,tN,tCliff,tCliffN,tSand;uniform vec3 uTint;uniform float uDet;varying vec3 vP,vN;varying vec2 vUv;varying vec4 vL;varying float vF;
    void main(){vec3 G=normalize(vN);vec3 V=normalize(uCam-vP);if(dot(cross(dFdx(vP),dFdy(vP)),V)<0.)G=G;
     vec3 al=stone(texture2D(tD,vUv).rgb,uTint);vec3 N=bumpN(G,vP,vUv,texture2D(tN,vUv).xyz*2.-1.);
     float dist=length(uCam-vP);
     if(uDet>.5){ // the scan is ten metres of rock shown sixty tall: a second, finer rock laid over it close by
      vec2 q=vUv*5.3;float k=smoothstep(260.,30.,dist);vec3 d=texture2D(tCliff,q).rgb;al*=mix(1.,clamp(dot(d,vec3(.33))/.13,.45,1.8),.75*k);
      vec3 t=texture2D(tCliffN,q).xyz*2.-1.;t.xy*=1.3*k;N=normalize(mix(N,bumpN(N,vP,q,normalize(t)),k));}
     float up=vP.z-vF;float dust=smoothstep(.35,.95,G.z)*.55+smoothstep(13.,1.,up+4.*vn(vP.xy*.15))*.8;
     vec3 sd=stone(texture2D(tSand,vP.xy/7.).rgb,vec3(1.35,.93,.7));al=mix(al,sd,clamp(dust,0.,.9)*smoothstep(-.1,.6,N.z));
     float nl=max(dot(N,uSun),0.);float rel=clamp(1.+.9*(dot(N,normalize(G+vec3(0,0,.5)))-dot(G,normalize(G+vec3(0,0,.5)))),.35,1.5);
     vec3 c=al*(vL.rgb*rel+uSunCol*nl*smoothstep(.12,.75,vL.a)*shade(vP)+lamps(vP,N));
     vec3 H=normalize(V+uSun);c+=uSunCol*vL.a*.03*pow(max(dot(N,H),0.),24.)*nl;
     gl_FragColor=vec4(haze(c,vP,vF),1.);}`,side:T.DoubleSide});
  const lods=k.lods.map(L=>{const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(f32(L.pos),3));g.setAttribute('normal',new T.BufferAttribute(i8(L.nor),3,true));g.setAttribute('uv',new T.BufferAttribute(f32(L.uv),2));
   g.setAttribute('li',new T.BufferAttribute(u16(L.li),3));g.setAttribute('lw',new T.BufferAttribute(u8(L.lw),3,true));g.setIndex(new T.BufferAttribute(u32(L.idx),1));
   const ia=new T.InstancedBufferAttribute(new Float32Array(n*4),4);ia.setUsage(T.DynamicDrawUsage);g.setAttribute('inst',ia);
   const m=new T.InstancedMesh(g,mat,n);m.instanceMatrix.setUsage(T.DynamicDrawUsage);m.frustumCulled=false;m.count=0;group.add(m);return m});
  kinds.push({M,info,lods,small:name!=='mountainside'});
 }
 // the ground, cut into pieces along the track so what lies behind is not drawn
 const R=J.terrain,pos=f32(R.pos),nor=u8(R.nor),lit=u8(R.light),C=R.cols,fz=new Float32Array(R.rows*C);
 for(let r=0;r<R.rows;r++){const z=pos[(r*C+(C-1)/2)*3+2];for(let c=0;c<C;c++)fz[r*C+c]=z}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('nor',new T.BufferAttribute(nor,3,true));g.setAttribute('lit',new T.BufferAttribute(lit,4,true));g.setAttribute('fz',new T.BufferAttribute(fz,1));
 const ix=new Uint32Array((R.rows-1)*(C-1)*6);let q=0;for(let r=0;r<R.rows-1;r++)for(let c=0;c<C-1;c++){const a=r*C+c,b=a+C;ix.set([a,a+1,b+1,a,b+1,b],q);q+=6}g.setIndex(new T.BufferAttribute(ix,1));
 const gm=new T.ShaderMaterial({uniforms:{...U,...sand},side:T.DoubleSide,vertexShader:/*glsl*/`attribute vec3 nor;attribute vec4 lit;attribute float fz;varying vec3 vP,vN;varying vec4 vL;varying float vF;void main(){vP=position;vN=nor*2.-1.;vL=vec4(lit.rgb*lit.rgb*${J.range.toFixed(1)},lit.a);vF=fz;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
  fragmentShader:COMMON+/*glsl*/`uniform sampler2D tSand,tSandN,tCliff,tCliffN,tAer;varying vec3 vP,vN;varying vec4 vL;varying float vF;
   void main(){vec3 G=normalize(vN);float d=length(uCam-vP);
    vec2 a=vP.xy/7.,b=vP.yx/31.+.3;float far=smoothstep(40.,260.,d);
    vec3 s=stone(mix(texture2D(tSand,a).rgb,texture2D(tSand,b).rgb,.35+.4*far),vec3(1.35,.93,.7));
    s*=.78+.5*vn(vP.xy/19.)*vn(vP.xy/5.+7.)+.18*texture2D(tAer,vP.xy/90.).g;
    vec3 t=texture2D(tSandN,a).xyz*2.-1.;t.xy*=1.-.8*far;vec3 Ns=normalize(vec3(G.xy+t.xy*.9,G.z*max(t.z,.2)));
    // drifts and ripples, along the wind
    float rp=sin(dot(vP.xy,vec2(1.9,.8))+3.*vn(vP.xy*.25));Ns=normalize(Ns+vec3(.10,.04,0.)*rp*(1.-far)*smoothstep(.4,.7,vn(vP.xy/14.)));
    vec2 w=vec2(dot(vP.xy,normalize(vec2(-G.y,G.x)+1e-4)),vP.z)/16.;
    vec3 r=stone(texture2D(tCliff,w).rgb,vec3(1.25,.92,.74));vec3 Nr=bumpN(G,vP,w,texture2D(tCliffN,w).xyz*2.-1.);
    float k=smoothstep(.80,.55,G.z+.25*(vn(vP.xy/3.)-.5));
    vec3 al=mix(s,r,k),N=normalize(mix(Ns,Nr,k));
    float nl=max(dot(N,uSun),0.),rel=clamp(1.+1.1*(N.z-G.z),.5,1.4);
    vec3 c=al*(vL.rgb*rel+uSunCol*nl*smoothstep(.05,.9,vL.a)*shade(vP)+lamps(vP,N));
    gl_FragColor=vec4(haze(c,vP,vF),1.);}`});
 const ground=new T.Mesh(g,gm);ground.frustumCulled=false;group.add(ground);
 {const H=J.head,hp=f32(H.pos),h=new T.BufferGeometry(),z=track.at(J_S0).z;h.setAttribute('position',new T.BufferAttribute(hp,3));h.setAttribute('nor',new T.BufferAttribute(u8(H.nor),3,true));h.setAttribute('lit',new T.BufferAttribute(u8(H.light),4,true));h.setAttribute('fz',new T.BufferAttribute(new Float32Array(hp.length/3).fill(z-40),1));h.setIndex(new T.BufferAttribute(u32(H.idx),1));const m=new T.Mesh(h,gm);m.frustumCulled=false;group.add(m)}
 // how far to each side the canyon is open, for every row and height (metres above the floor)
 const HS=[4,10,18,28,40,55,75,100],side=[-1,1].map(d=>HS.map(h=>{const a=new Float32Array(R.rows);for(let r=0;r<R.rows;r++){const t=track.at(r*3),mid=(C-1)/2;let u=300;for(let c=0;c<=mid;c++){const i=(r*C+mid+d*c)*3;if(pos[i+2]-t.z>h){u=Math.abs((pos[i]-t.x)*t.nx+(pos[i+1]-t.y)*t.ny);break}}a[r]=u}
   const b=a.slice();for(let r=0;r<R.rows;r++){let m=1e9;for(let q=-5;q<=5;q++)m=Math.min(m,a[Math.min(R.rows-1,Math.max(0,r+q))]);b[r]=m}const c=b.slice();for(let r=0;r<R.rows;r++){let m=0,n=0;for(let q=-9;q<=9;q++){const w=10-Math.abs(q);m+=w*b[Math.min(R.rows-1,Math.max(0,r+q))];n+=w}c[r]=m/n}return c}));
 const wall=(s,h,d)=>{const rr=Math.min(R.rows-1.01,Math.max(0,s/3)),r=rr|0,rf=rr-r;let i=0;while(i<HS.length-2&&HS[i+1]<h)i++;const f=Math.min(1,Math.max(0,(h-HS[i])/(HS[i+1]-HS[i]))),a=side[d>0?1:0];return (a[i][r]*(1-f)+a[i+1][r]*f)*(1-rf)+(a[i][r+1]*(1-f)+a[i+1][r+1]*f)*rf-13};
 const litAt=(s,u)=>{const r=Math.min(R.rows-1,Math.max(0,Math.round(s/3))),mid=(C-1)/2,c=mid+Math.round(Math.max(-14,Math.min(14,u/2.2))),i=(r*C+c)*4;return lit[i+3]/255};
 const m4=new T.Matrix4(),fr=new T.Frustum(),sp=new T.Sphere();let tris=0;
 let lodK=1;const setLod=v=>lodK=v;function update(cam,s,round){
  group.visible=s<4870;if(!group.visible)return 0;
  fr.setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));tris=0;
  for(const k of kinds){const c=[0,0];for(let i=0;i<k.info.length;i++){const o=k.info[i];if(o.s<s-(round?160:120)||o.s>s+(round?260:k.small&&!o.big?900:2600))continue;
    sp.center.set(o.x,o.y,o.z);sp.radius=o.r;if(!round&&!fr.intersectsSphere(sp))continue;
    const d=Math.hypot(o.x-cam.position.x,o.y-cam.position.y,o.z-cam.position.z)-o.r,l=!round&&d<(k.small&&!o.big?70:190)*lodK?0:1,m=k.lods[l],j=c[l]++;
    m.instanceMatrix.array.set(k.M.subarray(i*16,i*16+16),j*16);const e=m.geometry.attributes.inst;e.array[j*4]=o.base;e.array[j*4+1]=o.fz}
   k.lods.forEach((m,l)=>{m.count=c[l];m.instanceMatrix.clearUpdateRanges();m.instanceMatrix.addUpdateRange(0,c[l]*16);m.instanceMatrix.needsUpdate=true;const e=m.geometry.attributes.inst;e.clearUpdateRanges();e.addUpdateRange(0,c[l]*4);e.needsUpdate=true;tris+=c[l]*m.geometry.index.count/3})}
  const r=Math.max(0,Math.floor((s-150)/3)),e=Math.min(R.rows-1,r+1000);g.setDrawRange(r*(C-1)*6,(e-r)*(C-1)*6);return tris}
 return {group,update,track,sun:J.sun,wall,litAt,setLod,sand,lt,kinds};
}
export function makeTrack(K){const p=K.p,ds=K.ds,n=p.length;
 const D=p.map((_,i)=>{const a=p[Math.max(0,i-4)],b=p[Math.min(n-1,i+4)],x=b[0]-a[0],y=b[1]-a[1],l=Math.hypot(x,y);return[x/l,y/l,(b[2]-a[2])/l]});
 const at=s=>{const x=Math.min(Math.max(s/ds,0),n-2.001),i=x|0,f=x-i,a=p[i],b=p[i+1],tx=D[i][0]*(1-f)+D[i+1][0]*f,ty=D[i][1]*(1-f)+D[i+1][1]*f,l=Math.hypot(tx,ty)||1;
  return{x:a[0]+(b[0]-a[0])*f,y:a[1]+(b[1]-a[1])*f,z:a[2]+(b[2]-a[2])*f,tx:tx/l,ty:ty/l,nx:ty/l,ny:-tx/l,dz:D[i][2]*(1-f)+D[i+1][2]*f}};
 const near=(x,y)=>{let b=0,m=1e18;for(let i=0;i<n;i+=5){const d=(p[i][0]-x)**2+(p[i][1]-y)**2;if(d<m){m=d;b=i}}return b*ds};
 return{at,near,length:K.canyon,spires:K.spires||[]}}
