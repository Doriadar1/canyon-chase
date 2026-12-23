"""Consecutive frames while firing, and the kill. python build/fire.py"""
import io
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1280, 'height': 640}); g.on('pageerror', lambda e: print('ERR', str(e)[:400]))
    g.goto('http://localhost:5188/?still&auto&hold=0&dpr=1'); g.wait_for_function('window.GAME&&GAME.ready', timeout=15000); im = []
    def snap(js): g.evaluate(js); im.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
    g.evaluate("document.getElementById('card').style.display='none'")
    snap("()=>{GAME.auto=true;GAME.goto(1500,95);GAME.g.t=9;for(let i=0;i<48;i++){GAME.g.e.s=GAME.g.s+95;GAME.tick(1/60)}}")
    for _ in range(3): snap("()=>{GAME.g.e.s=GAME.g.s+95;GAME.tick(1/60)}")
    snap("()=>{GAME.goto(5900,75);GAME.g.t=9;for(let i=0;i<44;i++){GAME.g.e.s=GAME.g.s+75;GAME.tick(1/60)}}")
    snap("()=>{GAME.goto(5700,65);GAME.g.t=9;GAME.g.e.hp=.05;for(let i=0;i<200&&!GAME.g.e.dead;i++){GAME.g.e.s=GAME.g.s+65;GAME.tick(1/60)}for(let i=0;i<8;i++)GAME.tick(1/60)}")
    for k in (16, 24): snap("()=>{for(let i=0;i<%d;i++)GAME.tick(1/60)}" % k)
    b.close()
W = Image.new('RGB', (2560, 640*4)); [W.paste(x, ((i % 2)*1280, 640*(i//2))) for i, x in enumerate(im)]; W.thumbnail((2000, 2000)); W.save('review/fire.png')
