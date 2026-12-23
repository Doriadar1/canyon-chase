"""The built game under a strict page policy like claude.ai's: only its own files may be fetched. python build/strict.py"""
import time
from playwright.sync_api import sync_playwright
CSP="default-src 'self' 'unsafe-inline' data: blob:; script-src 'self' 'unsafe-inline' 'unsafe-eval'; connect-src 'self'"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']); g=b.new_page(viewport={'width':1280,'height':720}); errs=[]
    g.on('console',lambda m:errs.append(m.text[:220]) if m.type=='error' else None); g.on('pageerror',lambda e:errs.append(str(e)[:200]))
    def h(r):
        x=r.fetch(); r.fulfill(response=x,headers={**x.headers,'content-security-policy':CSP})
    g.route('http://localhost:5190/',h); g.goto('http://localhost:5190/')
    print('old method here:',g.evaluate("fetch('data:application/octet-stream;base64,AAAA').then(()=>'works',e=>String(e))"))
    try: g.wait_for_function('window.GAME&&GAME.ready',timeout=9000); g.keyboard.press('Enter'); g.keyboard.down('Space'); time.sleep(3); print('OK',g.evaluate('[GAME.g.mode,Math.round(GAME.g.s)]'))
    except Exception as e: print('FAILED, page says:',g.inner_text('#msg'))
    print('problems',errs); b.close()
