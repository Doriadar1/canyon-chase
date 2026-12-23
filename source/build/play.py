"""Three whole runs on autopilot, one per tab at the same time, plus fight close-ups. python build/play.py"""
import io, sys
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    g = b.new_page(viewport={'width': 1280, 'height': 600}); g.on('console', lambda m: print('PAGE', m.type, m.text[:900]) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: print('ERR', str(e)[:600]))
    g.goto('http://localhost:5188/?still&auto&hold=3&dpr=1'); g.wait_for_function('window.GAME&&GAME.ready||!document.getElementById("msg").hidden&&document.getElementById("msg").textContent.indexOf("Loading")<0', timeout=25000)
    def run(what): return g.evaluate("""w=>{GAME.auto=w==='perfect'||w==='never shoots';GAME.begin();const G=GAME.g,K=GAME.key,log=[];let next=0,gs=0,n=0,see=[],hits=0;for(let i=0;i<120*110&&G.mode==='ride';i++){
      if(w==='never shoots')G.cool=9;if(w==='average'){see.push([G.e.u,G.e.h]);if(see.length>34)see.shift();const inn=G.s>4600&&G.s<7400;let t=see[0];if(inn){t=[0,17];for(const [q,a,sh,th] of GAME.TU.J.girders)if(q>G.s&&q<G.s+130){const k=(sh>0?-1:1)*Math.max(8,th+7)+sh;t=[-Math.sin(a)*Math.max(-13,Math.min(13,k)),17+Math.cos(a)*Math.max(-13,Math.min(13,k))]}}
        if(i%14===0){const dx=t[0]*.85-G.u-G.vu*.22+(Math.random()-.5)*7,dy=t[1]-G.h-G.vh*.22+(Math.random()-.5)*7;K.KeyD=dx>2.5;K.KeyA=dx<-2.5;K.KeyW=dy>2.5;K.KeyS=dy<-2.5;K.Space=Math.abs(G.e.u-G.u)<11&&Math.abs(G.e.h-G.h)<11;K.ShiftLeft=G.e.s-G.s>95}}
      GAME.step(1/120);gs+=G.e.s-G.s;n++;if(G.s>next){log.push([Math.round(G.s),+G.shield.toFixed(2),+G.e.hp.toFixed(2),Math.round(G.e.s-G.s)]);next+=1200}}for(const k in K)K[k]=false;return G.mode+' at '+Math.round(G.s)+' m, '+G.t.toFixed(0)+' s, shield '+G.shield.toFixed(2)+', enemy '+G.e.hp.toFixed(2)+', mean gap '+Math.round(gs/n)+' '+JSON.stringify(log)}""", what)
    for w in ['perfect', 'never shoots', 'hands off']+['average']*5: print(w, '->', run(w))
    im = []
    def snap(js): g.evaluate(js); im.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
    g.evaluate("GAME.auto=true")
    snap("()=>{GAME.goto(4470);for(let i=0;i<60;i++){GAME.g.cool=9;GAME.tick(1/60)}}"); g.wait_for_timeout(700)
    snap("()=>{GAME.goto(1250,48);GAME.g.t=9;for(let i=0;i<44;i++){GAME.g.e.s=GAME.g.s+48;GAME.tick(1/60)}}")
    snap("()=>{GAME.goto(5560,60);GAME.g.t=9;for(let i=0;i<40;i++){GAME.g.e.s=GAME.g.s+55;GAME.tick(1/60)}}")
    snap("()=>{GAME.goto(8000,60);GAME.g.t=9;GAME.g.e.hp=.1;for(let i=0;i<75&&!GAME.g.e.dead;i++){GAME.g.e.s=GAME.g.s+55;GAME.tick(1/60)}for(let i=0;i<9;i++)GAME.tick(1/60)}")
    b.close()
W = Image.new('RGB', (1280, 600*len(im))); [W.paste(x, (0, 600*i)) for i, x in enumerate(im)]; W.save('review/fight.png')
