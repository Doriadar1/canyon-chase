"""Plays on a pretend phone with real touches: start by tap, steer, fire, boost. Pictures to review/phone_*.png.  python build/phone.py [url]"""
import sys, time
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:5188/'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name, w, h in (('side', 844, 390), ('up', 390, 844)):
        c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=3, is_mobile=True, has_touch=True); g = c.new_page(); errs = []; big = [0]
        g.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: errs.append(str(e)[:300]))
        g.on('requestfinished', lambda r: big.append(r.url.split('/')[-2] + '/' + r.url.split('/')[-1]))
        g.goto(url); g.wait_for_function('window.GAME&&GAME.ready', timeout=90000); g.wait_for_timeout(700); g.screenshot(path=f'review/phone_{name}_menu.png')
        g.touchscreen.tap(w*.5, h*.5); g.wait_for_timeout(1500); t = c.new_cdp_session(g)
        print(name, 'mode', g.evaluate('GAME.g.mode'), 'sound', g.evaluate("GAME.snd&&GAME.snd.x&&GAME.snd.x.state"))
        box = lambda i: g.evaluate("i=>{const r=document.getElementById(i).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}", i)
        f, o = box('bfire'), box('bboost'); P = lambda x, y, i: {'x': x, 'y': y, 'id': i}
        u0 = g.evaluate('[GAME.g.u,GAME.g.h]'); L = (100, h-100)
        t.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [P(*L, 1)]}); t.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [P(*L, 1), P(*f, 2)]})
        t.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [P(L[0]+26, L[1]-34, 1), P(*f, 2)]}); g.wait_for_timeout(350)
        print('  steer', u0, '->', g.evaluate('[GAME.g.u,GAME.g.h,GAME.g.ix,GAME.g.iy,GAME.g.shots.length]')); g.screenshot(path=f'review/phone_{name}_fly.png')
        # the browser driver cannot lift one finger of two, so the lift is sent to the page by hand
        g.evaluate("()=>{const z=document.getElementById('zone'),b=document.getElementById('nub');for(let i=0;i<60;i++)z.dispatchEvent(new PointerEvent('pointerup',{pointerId:i,bubbles:true}))}"); g.wait_for_timeout(500); print('  still firing', g.evaluate("document.getElementById('bfire').className")); print('  left thumb up: stick', g.evaluate('[GAME.g.ix,GAME.g.iy].map(v=>+v.toFixed(2))'))
        t.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); t.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [P(*o, 3)]}); g.wait_for_timeout(600); print('  boost', g.evaluate('GAME.g.b')); t.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        g.evaluate("GAME.goto(5560,60)"); g.wait_for_timeout(500); g.screenshot(path=f'review/phone_{name}_tunnel.png')
        print('  quality step', g.evaluate('GAME.lv'), 'canvas', g.evaluate("[c.width,c.height]"), 'small pictures', sum('m/' == str(x)[:2] for x in big), 'problems', errs); c.close()
    b.close()
