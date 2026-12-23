import {phone} from './phone.js';
// files come from the server, or from inside the page itself in the one-file copy (build/pack.py)
const inn=n=>{const e=document.getElementById('f:'+n);return e?'data:'+e.dataset.t+';base64,'+e.textContent:null};
// text to bytes by hand: fetching a data: address is blocked on claude.ai pages
const bytes=t=>{const a=atob(t),b=new Uint8Array(a.length);for(let i=0;i<a.length;i++)b[i]=a.charCodeAt(i);return b.buffer};
// how much has arrived. build/pack.py writes the real file sizes into the page
const SIZES=window.SIZES||{},mine=n=>!n.startsWith('tex/')||n.startsWith('tex/m/')===phone,all=Object.keys(SIZES).filter(mine).reduce((a,n)=>a+SIZES[n],0),have={};
export const got=(n,b=SIZES[n]||0)=>{have[n]=b;const v=Object.values(have);window.bar?.(all?.02+.96*v.reduce((a,x)=>a+x,0)/all:v.length/24)};
const get=async(f,n)=>{const r=await fetch(f);if(!r.ok)throw new Error('Could not load '+f+' ('+r.status+')');if(!r.body||!SIZES[n]){const b=await r.arrayBuffer();got(n);return b}
 const rd=r.body.getReader(),P=[];let k=0;for(;;){const {done,value}=await rd.read();if(done)break;P.push(value);k+=value.length;got(n,Math.min(k,SIZES[n]))}const o=new Uint8Array(k);k=0;for(const p of P){o.set(p,k);k+=p.length}got(n);return o.buffer};
const text=b=>new TextDecoder().decode(b),pull=async n=>{const e=document.getElementById('f:'+n);if(e){const b=bytes(e.textContent);got(n);return b}
 return import.meta.env.PROD&&n.endsWith('.bin')?bytes(JSON.parse(text(await get(n.replace('.bin','.b64.json'),n)))):get(n,n)};
// a picture's address once all of it is here, so the bar can count it piece by piece
export const picture=async n=>{const e=inn(n);if(e){got(n);return e}return URL.createObjectURL(new Blob([await get(n,n)],{type:'image/webp'}))};
// the big files all start at once, not one after the other
const early={};if(import.meta.env.PROD)for(const n of['world/canyon.bin','world/tunnel.bin','world/ships.bin'])early[n]=pull(n);
export async function data(n){const b=await(early[n]||pull(n));delete early[n];const h=new Uint8Array(b,0,2);
 return h[0]===31&&h[1]===139?new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():b}
export const json=async n=>JSON.parse(text(await data(n)));
