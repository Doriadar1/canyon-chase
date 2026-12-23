// Phone play: tilt to fly, boost under the left thumb, fire under the right. Where tilt is blocked, a thumb stick takes over. On a computer all of this stays off.
const Q=new URLSearchParams(location.search);
export const phone=Q.has('phone')||(!Q.has('desktop')&&(matchMedia('(hover:none) and (pointer:coarse)').matches||/Android|iPhone|iPod/.test(navigator.userAgent)));
export const pad={x:0,y:0,fire:false,boost:false};
export function touch(){
 if(!phone)return;document.body.classList.add('phone');
 const $=i=>document.getElementById(i),zone=$('zone'),base=$('stick'),nub=$('nub'),RAD=52;let id=null,cx=0,cy=0;
 const put=e=>{let dx=e.clientX-cx,dy=e.clientY-cy;const l=Math.hypot(dx,dy);
  // the stick follows a thumb that slides too far, so it never runs out of reach
  if(l>RAD){cx+=dx*(1-RAD/l);cy+=dy*(1-RAD/l);dx*=RAD/l;dy*=RAD/l;base.style.left=cx+'px';base.style.top=cy+'px'}
  const q=Math.min(1,l/RAD),k=q<.1?0:Math.pow((q-.1)/.9,1.25)/Math.max(q,1e-3);pad.x=dx/RAD*k;pad.y=-dy/RAD*k;nub.style.transform=`translate(${dx}px,${dy}px)`};
 const rest=()=>{id=null;pad.x=pad.y=0;base.classList.remove('on');base.style.left=base.style.top='';nub.style.transform=''};
 zone.addEventListener('pointerdown',e=>{if(id!==null)return;id=e.pointerId;zone.setPointerCapture(id);cx=e.clientX;cy=e.clientY;base.style.left=cx+'px';base.style.top=cy+'px';base.classList.add('on');put(e)});
 zone.addEventListener('pointermove',e=>{if(e.pointerId===id)put(e)});
 for(const n of['pointerup','pointercancel','lostpointercapture'])zone.addEventListener(n,e=>{if(e.pointerId===id)rest()});
 const offs=[rest];
 for(const k of['fire','boost']){const b=$('b'+k);let p=null;const off=()=>{p=null;pad[k]=false;b.classList.remove('on')};offs.push(off);
  b.addEventListener('pointerdown',e=>{p=e.pointerId;b.setPointerCapture(p);pad[k]=true;b.classList.add('on')});for(const n of['pointerup','pointercancel','lostpointercapture'])b.addEventListener(n,e=>{if(e.pointerId===p)off()})}
 const all=()=>offs.forEach(f=>f());addEventListener('blur',all);document.addEventListener('visibilitychange',all);
 for(const n of['touchmove','gesturestart','contextmenu','dblclick'])document.addEventListener(n,e=>e.preventDefault(),{passive:false});
}

// ---- tilt. The sensor gives the phone's angles; from them comes which way is up, seen from the screen as it is held now.
// Left/right is always measured from level. Up/down is measured from how the phone was held when the run began.
const FULL={x:34,y:24},DEAD=2,deg=57.29578;let zero=null,since=0,on=false,hears=null,wide=null,turn=0;
export function level(){zero=null;since=0;pad.x=pad.y=0}
const curve=(d,f)=>{const a=Math.max(0,Math.abs(d)-DEAD)/(f-DEAD);return Math.sign(d)*Math.pow(Math.min(1,a),1.35)};
// which way the screen is turned: the picture is always upright for the player, so gravity settles it. What the phone reports is only a fallback.
function side(ux,uy){const w=innerWidth>innerHeight,k=w?ux:uy;if(Math.abs(k)>.3)return w?(k>0?90:-90):(k>0?0:180);const o=window.orientation??screen.orientation?.angle??0,a=o===270?-90:o;return w?(Math.abs(a)===90?a:90):(a===180?180:0)}
function sense(e){if(e.beta==null||e.gamma==null)return;const b=e.beta/deg,g=e.gamma/deg,ux=-Math.cos(b)*Math.sin(g),uy=Math.sin(b),uz=Math.cos(b)*Math.cos(g),now=performance.now();
 if(!on){on=true;document.body.classList.add('tilt')}hears?.(true);
 const w=innerWidth>innerHeight;if(w!==wide){wide=w;level()}
 if(zero===null)turn=side(ux,uy);const t=turn/deg,c=Math.cos(t),s=Math.sin(t),roll=Math.asin(Math.max(-1,Math.min(1,uy*s-ux*c)))*deg,pitch=Math.atan2(uz,ux*s+uy*c)*deg;
 // "straight" is taken only once the phone is really held the way the screen is, and has been for a moment
 if(zero===null){pad.x=pad.y=0;pad.wait=Math.abs(roll)>30;if(pad.wait){since=0;return}if(!since)since=now;if(now-since>400)zero=pitch;return}
 const d=((pitch-zero+540)%360)-180;pad.x=curve(roll,FULL.x);pad.y=curve(-d,FULL.y)}
// must be called from a tap: iPhones ask the player for permission
export async function tilt(){if(on)return true;const D=window.DeviceOrientationEvent;if(!D)return false;
 try{if(D.requestPermission&&await D.requestPermission()!=='granted')return false}catch{return false}
 return new Promise(r=>{hears=v=>{hears=null;r(v)};addEventListener('deviceorientation',sense);setTimeout(()=>hears?.(false),900)})}
