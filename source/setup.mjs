// Puts the finished pictures and world data where the game looks for them, so it runs without Blender or an NVIDIA card.
import {cpSync,mkdirSync,readdirSync,readFileSync,writeFileSync} from 'node:fs';
const site=new URL('../',import.meta.url),out=new URL('./game/public/',import.meta.url);
mkdirSync(new URL('world/',out),{recursive:true});cpSync(new URL('tex/',site),new URL('tex/',out),{recursive:true});
for(const f of readdirSync(new URL('world/',site))){const b=readFileSync(new URL('world/'+f,site));
 if(f.endsWith('.b64.json'))writeFileSync(new URL('world/'+f.replace('.b64.json','.bin'),out),Buffer.from(JSON.parse(b),'base64'));else writeFileSync(new URL('world/'+f,out),b)}
console.log('Ready. Now: npm run dev');
