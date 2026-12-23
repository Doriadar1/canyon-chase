"""After vite build: drops unused pictures, squeezes the data in dist, and writes the one-file copy to send."""
import os, re, gzip, base64, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = f'{R}/game/dist'
src = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(f'{R}/game/src/*.js')); used = set(re.findall(r"tex\('(\w+)'", src)) | {f'{n}_{k}' for n in ('mountainside', 'namaqualand_boulder_02', 'namaqualand_boulder_03') for k in ('diff', 'nor_gl')}
for f in glob.glob(f'{D}/tex/*.webp'):
    if os.path.basename(f)[:-5] not in used: os.remove(f)
for f in glob.glob(f'{D}/world/*'):
    b = open(f, 'rb').read()
    if f.endswith('.bin') and b[:2] != b'\x1f\x8b': open(f, 'wb').write(gzip.compress(b, 9))
h = open(f'{D}/index.html', encoding='utf-8').read(); m = re.search(r'<script type="module"[^>]*src="([^"]+)"[^>]*></script>', h); js = open(os.path.join(D, m[1]), encoding='utf-8').read().replace('</script', '<\\/script')
h = h.replace(m[0], ''); t = {'webp': 'image/webp'}; pack = ''
for f in sorted(glob.glob(f'{D}/tex/*.webp')+glob.glob(f'{D}/tex/m/*.webp')+glob.glob(f'{D}/world/*')):
    n = os.path.relpath(f, D).replace(os.sep, '/'); pack += f'<script type="text/plain" id="f:{n}" data-t="{t.get(n.split(".")[-1], "application/octet-stream")}">{base64.b64encode(open(f, "rb").read()).decode()}</script><script>bar({min(.9, (len(pack)+1)/7e7):.2f})</script>\n'
h = h.replace('</body>', lambda _: '', 1) if False else h
i = h.rindex('</body>'); h = h[:i]+pack+'<script type="module">'+js+'</script>'+h[i:]
o = f'{R}/Canyon Chase (one file).html'; open(o, 'w', encoding='utf-8').write(h)
# a shared web page serves text to everyone but not raw data files, so the data goes up as text
import json
for f in glob.glob(f'{D}/world/*.bin'):
    json.dump(base64.b64encode(open(f, 'rb').read()).decode(), open(f[:-4]+'.b64.json', 'w')); os.remove(f)
S = {}
for f in glob.glob(f'{D}/tex/**/*.webp', recursive=True)+glob.glob(f'{D}/world/*'): S[os.path.relpath(f, D).replace(os.sep, '/').replace('.b64.json', '.bin')] = os.path.getsize(f)
h = open(f'{D}/index.html', encoding='utf-8').read(); assert 'window.SIZES' not in h
open(f'{D}/index.html', 'w', encoding='utf-8').write(h.replace('<script type="module"', '<script>window.SIZES='+json.dumps(S, separators=(',', ':'))+'</script><script type="module"', 1))
sz = lambda f: round(os.path.getsize(f)/1e6, 1)
print('one file', sz(o), 'MB; dist', [(os.path.relpath(f, D).replace(os.sep, '/'), sz(f)) for f in glob.glob(f'{D}/**/*', recursive=True) if os.path.isfile(f)])
