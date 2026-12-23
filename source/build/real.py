"""The built game, in real time with real key presses."""
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']); g = b.new_page(viewport={'width': 1920, 'height': 1080}); errs = []
    g.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: errs.append(str(e)[:300])); g.on('requestfailed', lambda q: errs.append('failed '+q.url)); t = time.time(); g.goto('http://localhost:5190/'); g.wait_for_function('window.GAME&&GAME.ready', timeout=25000); print('loaded in', round(time.time()-t, 1), 's'); time.sleep(1.5); g.screenshot(path='review/title.png')
    g.keyboard.press('Enter'); time.sleep(.3); st = lambda: g.evaluate("[GAME.g.mode,GAME.g.s,GAME.g.u,GAME.g.h,GAME.g.v,GAME.g.shots.length].map(x=>typeof x==='number'?Math.round(x):x)"); print('start', st())
    g.keyboard.down('d'); time.sleep(.6); print('right', st()); g.keyboard.up('d'); g.keyboard.down('ArrowUp'); time.sleep(.5); print('up', st()); g.keyboard.up('ArrowUp'); g.keyboard.down('Shift'); g.keyboard.down('Space'); time.sleep(1.2); print('boost+fire', st()); g.screenshot(path='review/real.png'); g.keyboard.up('Space'); g.keyboard.up('Shift')
    print('frames per second', g.evaluate("new Promise(r=>{let n=0,t=performance.now(),w=0,l=t;const f=x=>{w=Math.max(w,x-l);l=x;if(++n<240)requestAnimationFrame(f);else r([Math.round(n/(performance.now()-t)*1000),'worst ms',Math.round(w)])};requestAnimationFrame(f)})")); print('quality step', g.evaluate('GAME.lv')); print('problems', errs); b.close()
