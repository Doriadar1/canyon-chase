"""Start with the phone upright, turn it sideways after the tap, hold it straight: the ship must fly straight. python build/turn.py url"""
import sys, re
from playwright.sync_api import sync_playwright
src = open('build/tilt.py', encoding='utf-8').read(); exec(src[src.index('import sys, math'):src.index('with sync_playwright')].replace('part = sys.argv[2]', ''))
JS = "a=>{window.A=a;window.AI=window.AI||setInterval(()=>dispatchEvent(new DeviceOrientationEvent('deviceorientation',{alpha:20,beta:A[0]+Math.random()*.2,gamma:A[1]+Math.random()*.2})),16)}"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name, turn, says in (('turned left', 90, 90), ('turned right', -90, -90), ('phone reports no turn', 90, 0), ('phone reports the wrong side', 90, -90)):
        c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); g = c.new_page(); g.on('pageerror', lambda e: print('ERR', e))
        g.add_init_script("window.TT=0;Object.defineProperty(window,'orientation',{get:()=>window.TT})"); g.goto(url); g.wait_for_function('window.GAME&&GAME.ready', timeout=60000)
        g.evaluate(JS, list(angles(0, 45, 0))); g.touchscreen.tap(195, 400); g.wait_for_timeout(250)
        g.set_viewport_size({'width': 844, 'height': 390}); g.evaluate('v=>{window.TT=v}', says); g.wait_for_timeout(900)   # the screen flips first, the hands follow
        for r in (-60, -30, 0) if turn > 0 else (60, 30, 0): g.evaluate(JS, list(angles(r, 45, turn))); g.wait_for_timeout(120)
        g.wait_for_timeout(1000); out = []
        for what, r, q in (('straight', 0, 45), ('10 right', 10, 45), ('10 left', -10, 45), ('25 right', 25, 45), ('10 toward', 0, 35), ('10 away', 0, 55), ('straight', 0, 45)):
            g.evaluate("()=>{GAME.g.u=0;GAME.g.h=28;GAME.g.shield=1}"); g.evaluate(JS, list(angles(r, q, turn))); g.wait_for_timeout(450); out.append('%s x%+.2f y%+.2f' % (what, *g.evaluate('[GAME.g.ix,GAME.g.iy]')))
        print(name, '|', ' | '.join(out)); c.close()
    b.close()
