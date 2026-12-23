// The tunnel (build/tunnel.py) and the sea behind it
import * as T from 'three';
import {data,json} from './load.js';
import {COMMON} from './glsl.js';
import {tex} from './world.js';
export async function loadTunnel(U,W,skyU){
 const [J,B]=await Promise.all([json('world/tunnel.json'),data('world/tunnel.bin')]);
 const g=new T.BufferGeometry(),a=(n,k,C,z,norm)=>g.setAttribute(n,new T.BufferAttribute(new C(B,J[k][0],J[k][1]),z,norm));
 a('position','pos',Float32Array,3);a('nor','nor',Int8Array,3,true);a('tc','tc',Float32Array,3);a('mat','mat',Uint8Array,1);a('lit','light',Uint8Array,4,true);g.setIndex(new T.BufferAttribute(new Uint32Array(B,J.idx[0],J.idx[1]),1));
 const tg=new Float32Array(J.n*2),tc=g.attributes.tc.array;for(let i=0;i<J.n;i++){const t=W.track.at(tc[i*3]);tg[i*2]=t.tx;tg[i*2+1]=t.ty}g.setAttribute('tg',new T.BufferAttribute(tg,2));
 const m=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{...U,tC:{value:tex('concrete_wall_008_diff',1)},tCn:{value:tex('concrete_wall_008_nor_gl')},tM:{value:tex('blue_metal_plate_diff',1)},tMn:{value:tex('blue_metal_plate_nor_gl')}},
  vertexShader:/*glsl*/`attribute vec3 nor,tc;attribute float mat;attribute vec4 lit;attribute vec2 tg;varying vec3 vP,vN,vT;varying vec4 vL;varying vec2 vG;flat varying float vM;void main(){vP=position;vN=nor;vT=tc;vG=tg;vM=mat;vL=vec4(lit.rgb*lit.rgb*${J.range.toFixed(1)},1.);gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
  fragmentShader:COMMON+/*glsl*/`uniform sampler2D tC,tCn,tM,tMn;varying vec3 vP,vN,vT;varying vec4 vL;varying vec2 vG;flat varying float vM;
   // lamps sit on every second rib: 48 m apart, five round the ring, every fifth ring amber. what a shiny plate shows of them is worked out on the ideal round tunnel
   vec3 ringLight(vec3 P,vec3 d,float rough){vec3 t=vec3(vG,0.),n=vec3(vG.y,-vG.x,0.);float a=vT.y,r=vT.z;vec2 p=vec2(cos(a),sin(a))*r,q=vec2(dot(d,n),d.z);float A=dot(q,q)+1e-4,b=dot(p,q),c=dot(p,p)-19.8*19.8;float k=(-b+sqrt(max(b*b-A*c,0.)))/A;if(k>400.||k<0.)return vec3(0.);
    float s=vT.x+dot(d,t)*k-4800.;vec2 h=p+q*k;float an=atan(h.y,h.x),w=.35+rough*k*.55+k*.02,x=abs(mod(s+20.,48.)-24.);float g=smoothstep(w+.5,0.,x)*.7/(w+.35);
    float e=1e3;e=min(e,abs(an-1.5708));e=min(e,abs(abs(an-1.5708)-.95));e=min(e,abs(an-.0+.2));e=min(e,abs(abs(an)-2.94));g*=smoothstep(.2+rough*1.3,.08,e);
    float id=floor((s+20.)/48.);return mix(vec3(16.,19.,23.),vec3(26.,9.,1.6),step(3.5,mod(id,5.)))*g;}
   void main(){vec3 V=normalize(uCam-vP),G=normalize(vN);float d=length(uCam-vP);vec3 c;
    if(vM>2.5&&vM<4.5){c=vM<3.5?vec3(17.,20.,24.):vec3(34.,11.,1.8);}else{
     vec2 q=vec2(vT.x,vT.y*21.);bool side=abs(dot(G,vec3(vG,0.)))>.7;if(side)q=vec2(vT.z,vT.y*21.);vec2 uv=q/(vM<.5?5.:2.6);
     vec3 al,N;float ro;float gr=vn(q*vec2(.35,.9))*vn(q*vec2(1.7,.5)+9.);
     if(vM<.5){vec3 e=texture2D(tC,uv).rgb;al=mix(e,vec3(dot(e,vec3(.33))),.4)*vec3(.95,.97,1.);N=bumpN(G,vP,uv,texture2D(tCn,uv).xyz*2.-1.);ro=.42;}
     else{vec3 e=texture2D(tM,uv).rgb;float l=dot(e,vec3(.33));al=vM<1.5?vec3(.55,.56,.6)*l*1.1:vec3(.9,.86,.8)*l*1.3;N=bumpN(G,vP,uv,texture2D(tMn,uv).xyz*2.-1.);ro=.22;
      if(vM>4.5){float st=step(.5,fract((vT.y*vT.z+vT.x+vP.z*.7)*.22));al=mix(vec3(.03),vec3(.75,.42,.04),st)*(.6+l);ro=.4;}}
     float wet=smoothstep(.3,.62,vn(q*.21+4.));float run=smoothstep(.55,.9,vn(vec2(q.x*1.6,q.y*.12)));al*=mix(1.,.5,run*.8)*(.7+.6*gr);al=mix(al,al*vec3(1.05,.74,.54),smoothstep(.5,.8,vn(q*.4+20.))*.4);ro=mix(ro,.07,wet*.8);
     float fd=smoothstep(140.,20.,d);N=normalize(mix(G,N,fd));if(dot(N,V)<.02)N=normalize(N+V*(.03-dot(N,V)));
     vec3 E=vL.rgb;c=al*(E*(1.+.6*(dot(N,G)-1.))+lamps(vP,N)*1.2);
     float f=.045+.955*pow(1.-max(dot(N,V),0.),5.);if(vM>.5)f=max(f,.35*(vM<1.5?.4:1.));vec3 R=reflect(-V,N);
     vec3 sp=ringLight(vP,R,ro)+E*.45;for(int i=0;i<6;i++){if(uL[i].w>0.){vec3 w=uL[i].xyz-vP;float k=max(dot(R,w),0.),z=length(w-R*k),o=1.+k*(ro*.5+.02);sp+=uLC[i]*exp(-z*z/(o*o))*3./(o);}}
     c+=sp*f*(1.-ro*.6);}
    // the daylight that comes in at both ends
    gl_FragColor=vec4(haze(c,vP,vP.z-30.),1.);}`});
 const mesh=new T.Mesh(g,m);mesh.frustumCulled=false;
 // the sea: waves as relief only, the sky and the burning path of the sun on them
 const t=W.track.at(7400),sea=t.z-68,sm=new T.ShaderMaterial({uniforms:{...U,...skyU},vertexShader:'varying vec3 vP;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
  fragmentShader:COMMON+/*glsl*/`uniform sampler2D t;uniform float rot,g;varying vec3 vP;
   vec3 sky(vec3 v){float u=fract(.5-(atan(v.y,v.x)+rot)/6.2831853),w=(.5-asin(v.z)/3.14159265)*16./9.;vec3 c=textureLod(t,vec2(u,1.-min(w,.93)),0.).rgb;return c*c*12.*g*vec3(.78,.86,1.);}
   void main(){vec3 V=uCam-vP;float d=length(V);V/=d;vec2 p=vP.xy;vec2 s=vec2(0.);float amp=.10,fr=.03;vec2 dir=vec2(.8,.6);float px=d*d*.0016/max(uCam.z-vP.z,1.);
    for(int i=0;i<9;i++){float k=smoothstep(3.,.8,px*fr);vec2 q=p*fr+dir*uTime*.55*sqrt(fr)*3.;float e=.35;if(i<2)k*=.45;float a=vn(q),b=vn(q+vec2(e,0.)),c=vn(q+vec2(0.,e));s+=vec2(b-a,c-a)/e*amp*k;p=mat2(.8,.6,-.6,.8)*p+3.7;fr*=1.9;amp*=.86;dir=vec2(-dir.y,dir.x);}
    vec3 N=normalize(vec3(-s,1.));if(dot(N,V)<.02)N=normalize(N+V*(.03-dot(N,V)));float f=.02+.98*pow(1.-max(dot(N,V),0.),5.);f*=.62;vec3 R=reflect(-V,N);R.z=abs(R.z)+.01;
    float var=.0009+.02*smoothstep(200.,4000.,d);vec3 H=normalize(V+uSun);float nh=max(dot(N,H),1e-3),tn=(1.-nh*nh)/(nh*nh);vec3 sun=vec3(1.,.6,.3)*22.*exp(-tn/(2.*var*8.))*.9;
    vec3 c=mix(vec3(.012,.035,.045)+vec3(.02,.05,.05)*smoothstep(.1,.5,length(s)),sky(normalize(R)),f)+sun*f*1.4+lamps(vP,N)*.12;
    gl_FragColor=vec4(haze(c,vP,vP.z),1.);}`});
 const sg=new T.PlaneGeometry(24000,24000),sea3=new T.Mesh(sg,sm);sea3.position.set(t.x,t.y,sea);sea3.frustumCulled=false;
 // stacks of rock standing in the water, the same scan
 const k=W.kinds.find(x=>!x.small),stacks=new T.Group(),src=k.lods[0].geometry,rg=new T.BufferGeometry();for(const n of['position','normal','uv'])rg.setAttribute(n,src.attributes[n]);rg.setIndex(src.index);
 const rm=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{...U,...W.sand,tD:{value:tex('mountainside_diff',1)},tN:{value:tex('mountainside_nor_gl')}},vertexShader:'varying vec3 vP,vN;varying vec2 vUv;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=mat3(modelMatrix)*normal;vUv=uv;gl_Position=projectionMatrix*viewMatrix*w;}',
  fragmentShader:COMMON+`uniform sampler2D tD,tN;varying vec3 vP,vN;varying vec2 vUv;void main(){vec3 N=bumpN(normalize(vN),vP,vUv,texture2D(tN,vUv).xyz*2.-1.),a=stone(texture2D(tD,vUv).rgb,vec3(1.2,.95,.8));a*=mix(.35,1.,smoothstep(1.,9.,vP.z-(${sea.toFixed(1)})));vec3 c=a*(vec3(.26,.3,.42)*(.6+.4*N.z)+uSunCol*max(dot(N,uSun),0.));gl_FragColor=vec4(haze(c,vP,${sea.toFixed(1)}),1.);}`});
 let sd=5;const rn=()=>(sd=(sd*16807)%2147483647)/2147483647;for(const [s,u,z] of[[7950,-190,95],[8150,240,120],[8700,-330,150],[8900,150,80],[9500,420,170],[9700,-210,110],[10500,-520,190],[10400,330,120]]){const a=W.track.at(s);for(let i=0;i<4;i++){const h=z*(.75+.4*rn()),b=new T.Mesh(rg,rm);b.scale.setScalar(h/10.5);b.position.set(a.x+a.nx*u,a.y+a.ny*u,sea-h*.12);b.rotation.set(0,0,i*Math.PI/2+rn()*.5);b.translateY(-h*.13);stacks.add(b)}}
 const group=new T.Group();group.add(mesh,sea3,stacks);
 return{group,J,sea,update(s){mesh.visible=s>3300&&s<7600;sea3.visible=stacks.visible=s>5600;if(mesh.visible){const i=Math.max(0,Math.min(J.cut.length-2,Math.floor((s-60-J.s0)/50))),e=Math.max(1,Math.min(J.cut.length-1,Math.ceil((s+1700-J.s0)/50)));g.setDrawRange(J.cut[i]*3,(J.cut[e]-J.cut[i])*3)}}}
}
