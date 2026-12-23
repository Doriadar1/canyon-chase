"""Textures for the game: rock and ground scans, the sky (square root, top 9/16 of the sphere, dithered against banding)."""
import os, sys, re, numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = f'{R}/game/public/tex'; os.makedirs(O, exist_ok=True)
for n in ('mountainside', 'namaqualand_boulder_02', 'namaqualand_boulder_03', 'dry_riverbed_rock', 'cliff_side', 'aerial_rocks_02', 'concrete_wall_008', 'blue_metal_plate'):
    t = f'{R}/scans/{n}/textures'
    for k in ('diff', 'nor_gl', 'arm', 'rough'):
        f = [x for x in os.listdir(t) if k in x and x.endswith(('jpg', 'png'))]
        if f and not (k == 'rough' and any('arm' in x for x in os.listdir(t))): Image.open(f'{t}/{f[0]}').convert('RGB').save(f'{O}/{n}_{k}.webp', quality=90, method=4)
src = open(f'{R}/build/light.py').read(); ns = {'R': R, 'np': np}
exec(src[src.index('def sky():'):src.index('S = np.minimum(sky()')], ns)
S = np.minimum(ns['sky'](), 12.); h = S.shape[0]; S = S[:h*9//16]
v = np.sqrt(S/12)*255+np.random.default_rng(1).uniform(-.5, .5, S.shape)
Image.fromarray(np.clip(np.round(v), 0, 255).astype(np.uint8)).save(f'{O}/sky.webp', quality=95, method=4)
print(sum(os.path.getsize(f'{O}/{f}') for f in os.listdir(O))/1e6, 'MB', sorted(os.listdir(O)))

# half-size pictures for phones
os.makedirs(f'{O}/m', exist_ok=True)
for f in os.listdir(O):
    if f.endswith('.webp'):
        m = Image.open(f'{O}/{f}'); m.resize((m.width//2, m.height//2), Image.LANCZOS).save(f'{O}/m/{f}', quality=86, method=4)
