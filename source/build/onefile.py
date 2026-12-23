"""The one-file copy, opened from disk like a double-click, offline."""
import time, pathlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); c = b.new_context(viewport={'width': 1600, 'height': 900}, offline=True); g = c.new_page(); errs = []
    g.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: errs.append(str(e)[:300])); t = time.time()
    g.goto((pathlib.Path(__file__).resolve().parent.parent/'Canyon Chase (one file).html').as_uri()); g.wait_for_function('window.GAME&&GAME.ready', timeout=40000); print('opened in', round(time.time()-t, 1), 's')
    g.keyboard.press('Enter'); g.keyboard.down("Space"); time.sleep(4); g.screenshot(path='review/onefile.png'); print(g.evaluate('[GAME.g.mode,Math.round(GAME.g.s)]'), 'problems', errs); b.close()
