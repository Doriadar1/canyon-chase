// The two ships, their engines' fire, shots, sparks, dust and blasts
import * as T from 'three';
import {data,json} from './load.js';
import {COMMON} from './glsl.js';
export async function loadShips(U,env){
 const [J,B]=await Promise.all([json('world/ships.json'),data('world/ships.bin')]),out={};
 for(const [n,k] of Object.entries(J)){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(B,...k.pos),3));g.setAttribute('normal',new T.BufferAttribute(new Int8Array(B,...k.nor),3,true));g.setAttribute('mat',new T.BufferAttribute(new Uint8Array(B,...k.mat),1));g.setAttribute('part',new T.BufferAttribute(new Uint8Array(B,...k.part),1));g.setAttribute('ao',new T.BufferAttribute(new Uint8Array(B,...k.ao),1,true));g.setIndex(new T.BufferAttribute(new Uint32Array(B,...k.idx),1));
  const dark=n==='shrike',u={...U,env:{value:env},uLit:{value:1},uHeat:{value:1},uHit:{value:0},cA:{value:new T.Vector3(...(dark?[.045,.047,.055]:[.62,.59,.54]))},cB:{value:new T.Vector3(...(dark?[.42,.03,.02]:[.72,.19,.03]))},cG:{value:new T.Vector3(...(dark?[34,5,2]:[9,20,40]))}};
  const m=new T.Mesh(g,new T.ShaderMaterial({uniforms:u,side:T.DoubleSide,vertexShader:/*glsl*/`attribute float mat,part,ao;varying vec3 vP,vN,vO,vNo;varying float vA;flat varying float vM,vQ;void main(){vO=position;vNo=normal;vM=mat;vQ=part;vA=ao;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*w;}`,
   fragmentShader:COMMON+/*glsl*/`uniform samplerCube env;uniform float uLit,uHeat,uHit;uniform vec3 cA,cB,cG;varying vec3 vP,vN,vO,vNo;varying float vA;flat varying float vM,vQ;
    vec3 E(vec3 d,float l){return textureLod(env,vec3(-d.x,d.yz),l).rgb;}
    // plate joints: uneven rows of plates laid over the hull from three sides
    vec3 plates(vec2 p){float r=floor(p.y/.92+vQ*.37);p.x+=hash(vec2(r,vQ))*1.3;float w=.7+.9*hash(vec2(r,3.));vec2 c=vec2(floor(p.x/w),r),f=vec2(fract(p.x/w)*w,fract(p.y/.92+vQ*.37)*.92);float e=min(min(f.x,w-f.x),min(f.y,.92-f.y));vec2 q=f-vec2(.07);return vec3(e,hash(c+vQ),min(length(q),length(f-vec2(w-.07,.07))));}
    void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);if(dot(N,V)<0.&&vM>3.5)N=-N;vec3 a=abs(vNo);vec2 p=a.x>a.y&&a.x>a.z?vO.yz:a.z>a.y?vO.yx:vO.xz;float px=length(uCam-vP)*.0012;
     vec3 al;float ro,me=0.;vec3 em=vec3(0.);float gr=vn(p*2.3+vQ)*.6+vn(p*9.+vQ)*.4;
     if(vM<1.5){vec3 pl=plates(p);float j=smoothstep(.016+px,.004,pl.x)*smoothstep(.09,.02,px);al=vM<.5?cA:cB;al*=.86+.22*pl.y;ro=.34+.2*pl.y+.25*gr;
      float edge=1.-smoothstep(0.,.07,pl.x);float wear=smoothstep(.62,.8,vn(p*14.+vQ)*.55+vn(p*37.)*.3+.3*edge)*(.25+.75*edge);al=mix(al,vec3(.33,.32,.31),wear*.8);me=wear*.8;ro=mix(ro,.38,wear);
      float st=smoothstep(.45,.95,vn(vec2(p.x*.55,p.y*6.+vQ)))*.5;al*=mix(vec3(1.),vec3(.55,.47,.40),st);al*=1.-.75*j;al*=1.-.5*smoothstep(.02+px,.01,pl.z)*smoothstep(.05,.01,px);
      al=mix(al,al*vec3(.32,.28,.26),smoothstep(.55,.1,vA)*.6);float so=smoothstep(-1.5,-5.6,vO.y)*(.35+.65*gr);al*=1.-.55*so;}
     else if(vM<2.5){al=vec3(.055,.055,.06)*(.6+.9*gr);ro=.45+.2*gr;me=.6;}else if(vM<3.5){al=vec3(.012,.016,.02);ro=.05;}
     else if(vM<4.5){float r=length(vO.xz-vec2(sign(vO.x)*(cA.x>.2?2.45:0.),0.));float c=smoothstep(cA.x>.2?.7:.9,.1,r);em=cG*uHeat*(.35+1.9*c*c);al=vec3(0.);ro=1.;}
     else{al=vec3(.42,.40,.38)*(.55+.6*gr);me=1.;ro=.28+.25*gr;float h=smoothstep(-4.2,-5.6,vO.y);al=mix(al,al*vec3(.75,.55,.5),h);}
     vec3 f0=mix(vec3(vM>2.5&&vM<3.5?.06:.04),al,me);float nv=max(dot(N,V),.02);vec3 F=f0+(max(vec3(1.-ro),f0)-f0)*pow(1.-nv,5.);
     vec3 amb=E(N,6.)*1.15;vec3 c=al*(1.-me)*(amb*(.25+.75*vA)*vA*1.4+lamps(vP,N))+E(reflect(-V,N),ro*7.)*F*min(1.,vA*1.7);
     float nl=max(dot(N,uSun),0.),A=ro*ro;vec3 H=normalize(V+uSun);float nh=max(dot(N,H),0.),D=A*A/(3.14159*pow(nh*nh*(A*A-1.)+1.,2.)),vis=.25/mix(nl*nv,1.,.35);
     c+=uSunCol*3.14159*nl*uLit*smoothstep(.12,.45,vA)*(al*(1.-me)/3.14159+min(D,40.)*vis*F);c+=em+vec3(9.,3.5,1.)*uHit*(.3+gr);
     gl_FragColor=vec4(haze(c,vP,vP.z-20.),0.);}`}));
  m.frustumCulled=false;const hold=new T.Group();hold.add(m);if(dark)hold.scale.setScalar(1.7);out[n]={g:hold,u};
  // fire behind the engines
  const fm=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,side:T.DoubleSide,uniforms:{...U,c:{value:u.cG.value},h:u.uHeat},vertexShader:'varying vec3 o;varying vec3 vP,vN;void main(){o=position;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*w;}',
   fragmentShader:COMMON+'uniform vec3 c;uniform float h;varying vec3 o,vP,vN;void main(){float y=-o.y,f=pow(abs(dot(normalize(vN),normalize(uCam-vP))),2.2);float d=1.+.45*sin(y*22.-uTime*3.)*exp(-y*2.);float n=.75+.5*vn(vec2(y*7.-uTime*60.,atan(o.x,o.z)*2.));gl_FragColor=vec4(c*mix(vec3(1.),vec3(.35,.55,1.),clamp(y,0.,1.)*step(c.r,c.b))*f*d*n*pow(max(1.-y,0.),2.6)*.2*h,1.);}'});
  out[n].fire=(dark?[[0,0,.8]]:[[-2.45,0,.58],[2.45,0,.58]]).map(([x,z,r])=>{const q=new T.CylinderGeometry(r,.12,1,28,12,true);q.translate(0,-.5,0);const a=q.attributes.position;for(let i=0;i<a.count;i++){const y=-a.getY(i),b=1+.5*Math.sin(Math.min(1,y*3)*Math.PI)*.4;a.setX(i,a.getX(i)*b);a.setZ(i,a.getZ(i)*b)}
   q.scale(1,-1,1);q.scale(1,-1,1);const f=new T.Mesh(q,fm);f.position.set(x,-5.2,z);f.renderOrder=20;f.frustumCulled=false;hold.add(f);return f})}
 return out}
// small bright or dusty flat pictures that always face the camera: one pool for each of the two ways of drawing
export class Bits{constructor(U,n,glow){this.n=n;this.i=0;this.p=new Float32Array(n*3);this.v=new Float32Array(n*3);this.a=new Float32Array(n*4);this.c=new Float32Array(n*3);this.t=new Float32Array(n*2);this.k=new Float32Array(n*2);
  const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);const q=(s,a,z)=>{const b=new T.InstancedBufferAttribute(a,z);b.setUsage(T.DynamicDrawUsage);g.setAttribute(s,b);return b};this.b=[q('p',this.p,3),q('w',this.v,3),q('a',this.a,4),q('c',this.c,3)];g.instanceCount=n;
  this.m=new T.Mesh(g,new T.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,...(glow?{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor}:{blending:T.CustomBlending,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor}),vertexShader:/*glsl*/`attribute vec3 p,w,c;attribute vec4 a;uniform vec3 uCam;varying vec2 q;varying vec4 k;varying vec3 vP;varying float r;void main(){q=position.xy;k=vec4(c,a.y);r=a.w;vec3 f=normalize(uCam-p),x=normalize(cross(vec3(0,0,1),f)),y=cross(f,x);vec3 o;
   if(a.z>0.){vec3 l=normalize(w+1e-5),s=normalize(cross(l,f));o=l*q.y*a.z+s*q.x*a.x;}else{float e=a.w*6.3,u=cos(e),v=sin(e);vec2 z=mat2(u,v,-v,u)*q;o=(x*z.x+y*z.y)*a.x;}vP=p+o;gl_Position=a.y<=0.?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(vP,1.);}`,
   fragmentShader:COMMON+(glow?'varying vec2 q;varying vec4 k;varying vec3 vP;varying float r;void main(){float e=max(0.,1.-length(q));gl_FragColor=vec4(k.rgb*k.a*e*e*(1.+3.*e*e),1.);}':'varying vec2 q;varying vec4 k;varying vec3 vP;varying float r;void main(){float e=max(0.,1.-length(q)),n=vn(q*2.1+r*40.)*.6+vn(q*5.+r*70.)*.4;float a=smoothstep(.15,.8,e*.9+n*.55-.2)*k.a;a*=smoothstep(2.,14.,length(uCam-vP));vec3 v=normalize(vP-uCam);gl_FragColor=vec4(k.rgb*(.6+.5*n)*(1.+2.*pow(max(dot(v,uSun),0.),6.)),a);}')}));
  this.m.frustumCulled=false;this.m.renderOrder=glow?30:25}
 add(x,y,z,vx,vy,vz,size,life,col,{grow=0,len=0,al=1,drag=0}={}){const i=this.i=(this.i+1)%this.n;this.p.set([x,y,z],i*3);this.v.set([vx,vy,vz],i*3);this.a.set([size,al,len,Math.random()],i*4);this.c.set(col,i*3);this.t[i*2]=life;this.t[i*2+1]=life;this.k[i*2]=grow;this.k[i*2+1]=drag;(this.o||(this.o=new Float32Array(this.n)))[i]=al}
 step(dt){for(let i=0;i<this.n;i++){if(this.t[i*2]<=0){this.a[i*4+1]=0;continue}const l=this.t[i*2]-=dt,d=Math.exp(-this.k[i*2+1]*dt);for(let j=0;j<3;j++){this.v[i*3+j]*=d;this.p[i*3+j]+=this.v[i*3+j]*dt}this.a[i*4]+=this.k[i*2]*dt;const f=Math.max(0,l/this.t[i*2+1]);this.a[i*4+1]=this.o[i]*f*Math.min(1,(1-f)*12+.3)}for(const b of this.b)b.needsUpdate=true}}
