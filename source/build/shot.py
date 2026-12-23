"""Pictures from the running game, autopilot flying. python build/shot.py out.png s1 s2 ...   (vite on 5188)"""
import sys, time, io, base64
from playwright.sync_api import sync_playwright
from PIL import Image
out, ss = sys.argv[1], [float(x) for x in sys.argv[2:]]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    g = b.new_page(viewport={'width': 1280, 'height': 600}); g.on('console', lambda m: print('PAGE', m.type, m.text[:1500]) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: print('ERR', str(e)[:600]))
    g.goto('http://localhost:5188/?still&auto&hold=99&dpr=1'); g.wait_for_function('window.GAME&&GAME.ready||!document.getElementById("msg").hidden&&document.getElementById("msg").textContent.indexOf("Loading")<0', timeout=25000); time.sleep(.5); im = []
    for s in ss:
        g.evaluate("s=>{GAME.goto(s);for(let i=0;i<50;i++)GAME.tick(1/60)}", s); im.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
        r = g.evaluate("""()=>{const x=GAME.r.getContext(),px=new Uint8Array(4),rd=()=>x.readPixels(0,0,1,1,x.RGBA,x.UNSIGNED_BYTE,px);rd();const t=performance.now();for(let i=0;i<40;i++)GAME.tick(1/600);rd();return [(performance.now()-t)/40,GAME.g.s,GAME.g.shield,GAME.r.info.render.calls,GAME.r.info.render.triangles]}"""); print(int(s), 'ms', round(r[0], 1), 's', round(r[1]), 'shield', round(r[2], 2), 'calls', r[3], 'tris', r[4])
    b.close()
W = Image.new('RGB', (1280, 600*len(im))); [W.paste(x, (0, 600*i)) for i, x in enumerate(im)]; W.save(out)
