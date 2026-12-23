// What a camera adds: movement blur, glow, light shafts, film colours, grain
import * as T from 'three';
import {phone} from './phone.js';
const VS='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Post{
 constructor(r,U){this.r=r;this.U=U;this.q=new T.Mesh(new T.PlaneGeometry(2,2));this.q.frustumCulled=false;this.s=new T.Scene();this.s.add(this.q);this.c=new T.Camera();
  const m=(u,f)=>new T.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:f,depthTest:false,depthWrite:false});const t=()=>({value:null});
  this.blur=m({t:t(),d:t(),uInv:{value:new T.Matrix4()},uPrev:{value:new T.Matrix4()},uAmt:{value:.5},uRad:{value:0},uTime:U.uTime},/*glsl*/`uniform sampler2D t,d;uniform mat4 uInv,uPrev;uniform float uAmt,uRad,uTime;varying vec2 v;
   void main(){float z=texture2D(d,v).r;vec4 w=uInv*vec4(v*2.-1.,z*2.-1.,1.);w/=w.w;vec4 p=uPrev*w;vec2 m=(v-(p.xy/p.w*.5+.5))*uAmt;m*=min(1.,(.026+.02*uRad)/max(length(m),1e-5));vec2 e=v-.5;m+=e*dot(e,e)*uRad*.22;
    float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))+uTime*7.));vec3 c=vec3(0.);float n=0.;vec4 o=texture2D(t,v);if(o.a<.5){gl_FragColor=vec4(min(o.rgb,vec3(60.)),1.);return;}
    for(int i=0;i<${phone?7:12};i++){vec2 q=v-m*((float(i)+j)/${phone?7:12}.-.5);vec4 s=textureLod(t,q,0.);float k=step(.5,s.a)+1e-3;c+=min(s.rgb,vec3(60.))*k;n+=k;}gl_FragColor=vec4(c/max(n,1e-3),1.);}`);
  this.down=m({t:t(),px:{value:new T.Vector2()},first:{value:0}},/*glsl*/`uniform sampler2D t;uniform vec2 px;uniform float first;varying vec2 v;vec3 s(float x,float y){vec3 c=texture2D(t,v+px*vec2(x,y)).rgb;return first>.5?min(c,vec3(30.))/(1.+dot(min(c,vec3(30.)),vec3(.1))):c;}
   void main(){vec3 c=s(0.,0.)*.125+(s(-2.,-2.)+s(2.,-2.)+s(-2.,2.)+s(2.,2.))*.03125+(s(-2.,0.)+s(2.,0.)+s(0.,-2.)+s(0.,2.))*.0625+(s(-1.,-1.)+s(1.,-1.)+s(-1.,1.)+s(1.,1.))*.125;gl_FragColor=vec4(c,1.);}`);
  this.up=m({t:t(),b:t(),px:{value:new T.Vector2()}},/*glsl*/`uniform sampler2D t,b;uniform vec2 px;varying vec2 v;void main(){vec3 c=vec3(0.);for(int y=-1;y<2;y++)for(int x=-1;x<2;x++)c+=texture2D(t,v+px*vec2(x,y)).rgb*float((2-abs(x))*(2-abs(y)))/16.;gl_FragColor=vec4(mix(texture2D(b,v).rgb,c,.62),1.);}`);
  this.rays=m({t:t(),d:t(),uS:{value:new T.Vector3()},uTime:U.uTime},/*glsl*/`uniform sampler2D t,d;uniform vec3 uS;uniform float uTime;varying vec2 v;void main(){vec3 c=vec3(0.);if(uS.z>0.){vec2 s=(uS.xy-v)/${phone?18:40}.;float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));vec2 q=v+s*j;float w=1.;for(int i=0;i<${phone?18:40};i++){if(texture2D(d,q).r>=.99999)c+=clamp(texture2D(t,q).rgb-vec3(2.2),vec3(0.),vec3(9.))*w;w*=${phone?.924:.965};q+=s;}}gl_FragColor=vec4(c/${phone?18:40}.*uS.z,1.);}`);
  this.fin=m({t:t(),b:t(),g:t(),uTime:U.uTime,uExp:{value:1.55},uFade:{value:0},uCA:{value:0},res:{value:new T.Vector2()}},/*glsl*/`uniform sampler2D t,b,g;uniform float uTime,uExp,uFade,uCA;uniform vec2 res;varying vec2 v;
   vec3 agx(vec3 c){const mat3 A=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);
    c=A*c;c=clamp(log2(max(c,1e-10)),-12.47393,4.026069);c=(c+12.47393)/16.5;vec3 x2=c*c,x4=x2*x2;c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;return c;}
   vec3 look(vec3 c){float l=dot(c,vec3(.2126,.7152,.0722));c=pow(max(c,0.),vec3(1.46,1.43,1.38));l=dot(c,vec3(.2126,.7152,.0722));return l+(c-l)*1.36;}
   vec3 eotf(vec3 c){const mat3 I=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116);return I*c;}
   void main(){vec2 o=v-.5;float r2=dot(o,o);vec2 ca=o*r2*(.006+.035*uCA);vec3 c=vec3(texture2D(t,v-ca).r,texture2D(t,v).g,texture2D(t,v+ca).b);
    c=mix(c,texture2D(b,v).rgb*1.5,.085)+texture2D(g,v).rgb*vec3(.15,.11,.07);c*=uExp*(1.-.55*r2);c=eotf(look(agx(c)));
    float l=dot(c,vec3(.33));c=mix(c*vec3(.95,1.,1.07),c*vec3(1.03,1.,.95),smoothstep(.1,.6,l));
    vec2 p=gl_FragCoord.xy;float n=fract(sin(dot(p+fract(uTime)*91.7,vec2(12.9898,78.233)))*43758.5453)-.5;c+=n*.028*(1.-.6*l);gl_FragColor=vec4(mix(c,vec3(1.,.95,.85),uFade),1.);}`);
  this.prev=new T.Matrix4();this.has=false}
 size(w,h,samples=4){const o={type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false,depthBuffer:false};for(const x of[this.A,this.B,this.G,...(this.D||[]),...(this.Up||[])])x?.dispose();
  this.A=new T.WebGLRenderTarget(w,h,{...o,depthBuffer:true,samples});this.A.depthTexture=new T.DepthTexture(w,h,T.FloatType);this.B=new T.WebGLRenderTarget(w,h,o);this.G=new T.WebGLRenderTarget(w>>2,h>>2,o);this.D=[];this.Up=[];
  for(let i=0,a=w>>1,b=h>>1;i<7&&b>3;i++,a>>=1,b>>=1){this.D.push(new T.WebGLRenderTarget(a,b,o));this.Up.push(new T.WebGLRenderTarget(a,b,o))}this.fin.uniforms.res.value.set(w,h);this.has=false}
 pass(m,to){this.q.material=m;this.r.setRenderTarget(to);this.r.render(this.s,this.c)}
 render(scene,cam,shutter=.5){const r=this.r;r.setRenderTarget(this.A);r.clear();r.render(scene,cam);
  const vp=new T.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse),b=this.blur.uniforms;if(!this.has){this.prev.copy(vp);this.has=true}
  b.t.value=this.A.texture;b.d.value=this.A.depthTexture;b.uInv.value.copy(vp).invert();b.uPrev.value.copy(this.prev);b.uAmt.value=shutter;this.pass(this.blur,this.B);this.prev.copy(vp);
  const s=this.U.uSun.value.clone().multiplyScalar(5000).add(cam.position).applyMatrix4(cam.matrixWorldInverse),z=s.z;s.applyMatrix4(cam.projectionMatrix);const g=this.rays.uniforms;g.t.value=this.A.texture;g.d.value=this.A.depthTexture;
  const off=Math.max(Math.abs(s.x),Math.abs(s.y));g.uS.value.set(s.x*.5+.5,s.y*.5+.5,z<0?Math.max(0,1.6-off*.8):0);if(g.uS.value.z>1)g.uS.value.z=1;this.pass(this.rays,this.G);
  let t=this.B;const d=this.down.uniforms;this.D.forEach((D,i)=>{d.t.value=t.texture;d.px.value.set(1/t.width,1/t.height);d.first.value=i?0:1;this.pass(this.down,D);t=D});
  const u=this.up.uniforms;for(let i=this.D.length-2;i>=0;i--){u.t.value=t.texture;u.b.value=this.D[i].texture;u.px.value.set(1/t.width,1/t.height);this.pass(this.up,this.Up[i]);t=this.Up[i]}
  const f=this.fin.uniforms;f.t.value=this.B.texture;f.b.value=t.texture;f.g.value=this.G.texture;this.pass(this.fin,null)}
}
