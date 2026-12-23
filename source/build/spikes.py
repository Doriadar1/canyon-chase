"""Finds single-frame jumps in the picture and prints what was happening. python build/spikes.py"""
from playwright.sync_api import sync_playwright
JS="""([s0,n])=>{const G=GAME,K=G.key;G.auto=false;G.goto(s0,110);const P=[],R=[];
 for(let i=0;i<n;i++){K.KeyD=(i%90)<22;K.KeyA=(i%90)>=45&&(i%90)<67;K.Space=true;const g=G.g;g.shield=1;g.e.hp=1;g.boost=1;const u0=g.u,vu0=g.vu,h0=g.h;G.tick(1/60);const v=g=>g.position.clone().project(G.cam),a=v(G.S.hero.g),b=v({position:G.S.hero.g.position.clone().addScaledVector(G.cam.getWorldDirection(G.cam.position.clone()),400)});P.push([a.x*960,a.y*540,b.x*960,b.y*540]);
  const j=P.length;if(j>2){const d=(k)=>Math.hypot(P[j-1][k]-2*P[j-2][k]+P[j-3][k],P[j-1][k+1]-2*P[j-2][k+1]+P[j-3][k+1]);R.push([i,Math.round(g.s),+d(0).toFixed(1),+d(2).toFixed(1),+(g.u-u0).toFixed(2),+g.vu.toFixed(1),+(g.h-h0).toFixed(2),+g.shake.toFixed(2),+g.kick.toFixed(2),+g.ts.toFixed(2)])}}
 for(const k in K)K[k]=false;const o=R.slice(20).map(r=>r[2]).sort((a,b)=>a-b);return{med:o[o.length>>1],p95:o[o.length*.95|0],top:R.slice(20).sort((a,b)=>b[2]-a[2]).slice(0,14)}}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']); g=b.new_page(viewport={'width':1920,'height':1080}); g.goto('http://localhost:5188/?still&dpr=1'); g.wait_for_function('window.GAME&&GAME.ready',timeout=20000)
    for s in ((1200,300),(5000,300),(2300,300)):
        r=g.evaluate(JS,list(s)); print(s,'median',r['med'],'p95',r['p95']); print(' frame, s, ship jerk px, view jerk, du, vu, dh, shake, kick, ts'); [print('  ',t) for t in r['top']]
    b.close()
