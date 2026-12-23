"""Pretend phone with a pretend motion sensor. python build/tilt.py [url] [part]"""
import sys, math
from playwright.sync_api import sync_playwright
url = sys.argv[1]; part = sys.argv[2]
def angles(roll, pitch, turn):
    # phone held facing the player: pitch 0 upright, 90 flat; roll clockwise as the player sees it; returns beta, gamma
    r, p, t = map(math.radians, (roll, pitch, turn)); sx, sy, sz = -math.sin(r), math.cos(r)*math.cos(p), math.cos(r)*math.sin(p)
    ux, uy = sx*math.cos(t)+sy*math.sin(t), -sx*math.sin(t)+sy*math.cos(t); b = math.asin(max(-1, min(1, uy))); g = math.atan2(-ux, sz)
    if g > math.pi/2: g -= math.pi; b = math.pi-b
    elif g < -math.pi/2: g += math.pi; b = math.pi-b
    b = (math.degrees(b)+180) % 360-180; return b, math.degrees(g)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    def phone(w, h, init=None):
        c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=3, is_mobile=True, has_touch=True); g = c.new_page(); g.errs = []
        g.on('console', lambda m: g.errs.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: g.errs.append(str(e)[:300]))
        if init: g.add_init_script(init)
        return c, g, c.new_cdp_session(g)
    ready = lambda g: g.wait_for_function('window.GAME&&GAME.ready', timeout=60000)
    if part == 'tilt':
        for name, w, h, turn in (('sideways left', 844, 390, 90), ('sideways right', 844, 390, -90), ('upright', 390, 844, 0)):
            c, g, t = phone(w, h, "Object.defineProperty(window,'orientation',{get:()=>%d})" % turn)
            def hold(roll, pitch):
                be, ga = angles(roll, pitch, turn); g.evaluate("a=>{window.A=a;window.AI=window.AI||setInterval(()=>dispatchEvent(new DeviceOrientationEvent('deviceorientation',{alpha:20,beta:A[0]+Math.random()*.2,gamma:A[1]+Math.random()*.2})),16)}", [be, ga])
            g.goto(url); ready(g); hold(0, 40); g.touchscreen.tap(w/2, h/2); g.wait_for_timeout(900); hold(0, 40.1); g.wait_for_timeout(600)
            res = []
            for what, r, q in (('level', 0, 40.2), ('right', 18, 40), ('left', -18, 40), ('toward you', 0, 27), ('away', 0, 53), ('level', 0, 40)):
                g.evaluate("()=>{GAME.g.u=0;GAME.g.h=28;GAME.g.shield=1}"); hold(r, q); g.wait_for_timeout(420); x, y = g.evaluate('[GAME.g.ix,GAME.g.iy]'); res.append(f'{what} x{x:+.2f} y{y:+.2f}')
            print(name, g.evaluate("[GAME.g.mode,document.body.className]"), ' | '.join(res))
            hold(12, 36); q = g.evaluate("['bfire','bboost'].map(i=>{const r=document.getElementById(i).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})")
            t.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': q[0][0], 'y': q[0][1], 'id': 1}, {'x': q[1][0], 'y': q[1][1], 'id': 2}]}); g.wait_for_timeout(500)
            print('  fire at', [round(v) for v in q[0]], 'boost at', [round(v) for v in q[1]], 'both held -> shots, boost', g.evaluate('[GAME.g.shots.length,+GAME.g.b.toFixed(2)]'), 'problems', g.errs); g.screenshot(path=f"review/tilt_{name.replace(' ', '_')}.png"); c.close()
    if part == 'refused':
        c, g, t = phone(844, 390, "DeviceOrientationEvent.requestPermission=async()=>'denied'"); g.goto(url); ready(g); g.screenshot(path='review/tilt_menu.png'); g.touchscreen.tap(422, 195); g.wait_for_timeout(1200)
        print('refused ->', g.evaluate("[GAME.g.mode,document.body.className,getComputedStyle(document.getElementById('zone')).display,document.getElementById('note').textContent]"), 'problems', g.errs); g.screenshot(path='review/tilt_refused.png'); c.close()
        c, g, t = phone(844, 390); g.goto(url); ready(g); g.touchscreen.tap(422, 195); g.wait_for_timeout(1800); print('no sensor ->', g.evaluate("[GAME.g.mode,document.body.className]"), g.errs); c.close()
    if part == 'bar':
        for who in ('phone', 'computer'):
            c, g, t = phone(844, 390) if who == 'phone' else (lambda c: (c, c.new_page(), None))(b.new_context(viewport={'width': 1280, 'height': 720}))
            t = t or c.new_cdp_session(g); t.send('Network.enable'); t.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 60, 'downloadThroughput': 3.2e6, 'uploadThroughput': 1e6}); g.goto(url, wait_until='commit'); seen = []
            for i in range(60):
                try: v = g.evaluate("[document.getElementById('pct')?.textContent,!!(window.GAME&&GAME.ready)]")
                except Exception: v = [None, False]
                seen.append(v[0])
                if v[1]: break
                if i == 5: g.screenshot(path=f'review/bar_{who}.png')
                g.wait_for_timeout(500)
            print(who, 'bar every half second:', seen)
            if who == 'computer':
                g.keyboard.press('Enter'); g.wait_for_timeout(700); print('  computer:', g.evaluate("[GAME.g.mode,document.body.className,getComputedStyle(document.getElementById('bfire')).display]"))
            c.close()
    b.close()
