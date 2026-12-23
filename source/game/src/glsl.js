// shared by everything that is lit: haze, tone, small helpers. Z is up.
export const COMMON=/*glsl*/`
uniform vec3 uCam,uSun,uSunCol;uniform float uTime;uniform vec4 uL[6];uniform vec3 uLC[6];uniform vec3 uSh[2];uniform float uIn;
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
vec3 stone(vec3 c,vec3 tint){c*=tint;return min(mix(c,vec3(dot(c,vec3(.3,.6,.1))),.3)*1.35,vec3(.85));}
// dust in the air: thicker low down, blue-grey away from the sun and burning gold toward it
vec3 haze(vec3 c,vec3 P,float floorZ){
 vec3 v=P-uCam;float d=length(v);v/=d;
 float h0=max(uCam.z-floorZ,0.),h1=max(P.z-floorZ,0.);
 float dens=.00030+.00075*exp(-.5*(h0+h1)/40.);
 float f=1.-exp(-d*dens);
 float m=max(dot(v,uSun),0.);
 vec3 air=vec3(.27,.30,.40)*.62+vec3(1.,.52,.24)*(.42*pow(m,3.)+.9*pow(m,16.))*smoothstep(60.,1300.,d);air=mix(air,vec3(.055,.05,.05),uIn);f*=mix(1.,.8,uIn);
 return mix(c,air,f);}
// what moves and shines: engines, shots, blasts
vec3 lamps(vec3 P,vec3 N){vec3 c=vec3(0.);for(int i=0;i<6;i++){vec3 d=uL[i].xyz-P;float q=dot(d,d);if(uL[i].w>0.){float w=max(0.,1.-q/(uL[i].w*uL[i].w));c+=uLC[i]*w*w*max(dot(N,d*inversesqrt(q))*.8+.2,0.)*60./(q+30.);}}return c;}
// the ships' shade on what lies behind them
float shade(vec3 P){float s=1.;for(int i=0;i<2;i++){vec3 d=uSh[i]-P;float t=dot(d,uSun);if(t>0.){float e=length(d-uSun*t);s*=1.-.8*smoothstep(5.5+t*.012,2.5-min(t*.01,2.),e)*smoothstep(400.,100.,t);}}return s;}
vec3 bumpN(vec3 N,vec3 P,vec2 uv,vec3 t){ // relief from a normal map without stored tangents
 vec3 a=dFdx(P),b=dFdy(P);vec2 s=dFdx(uv),r=dFdy(uv);vec3 p=cross(b,N),q=cross(N,a);
 vec3 T=p*s.x+q*r.x,B=p*s.y+q*r.y;float k=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));return normalize(T*k*t.x+B*k*t.y+N*t.z);}
`;
