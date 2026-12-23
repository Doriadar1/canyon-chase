// renders the sounds to files and measures them. node build/hear.mjs
import {make} from '../game/src/sound.js';import fs from 'fs';
const sr=48000,S=make(sr);fs.mkdirSync('review/sound',{recursive:true});
for(const k in S){const d=S[k][0],b=Buffer.alloc(44+d.length*2);b.write('RIFF');b.writeUInt32LE(36+d.length*2,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(sr,24);b.writeUInt32LE(sr*2,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(d.length*2,40);d.forEach((v,i)=>b.writeInt16LE(v*32000,44+i*2));fs.writeFileSync(`review/sound/${k}.wav`,b);
 let lo=0,a=0,all=0;const c=1-Math.exp(-6.283*200/sr);let bad=0;for(const v of d){if(!isFinite(v))bad++;a+=(v-a)*c;lo+=a*a;all+=v*v}console.log(k,(d.length/sr).toFixed(2)+'s','loudness',Math.sqrt(all/d.length).toFixed(3),'share below 200 Hz',(lo/all).toFixed(2),'bad',bad)}
