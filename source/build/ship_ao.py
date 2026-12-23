"""How open each point of a ship is to the sky around it (contact shade in every seam), then packs the ships."""
import sys, os, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{R}/build/pylib')
import numpy as np, warp as wp
wp.init(); D = 'cuda:0'; z = np.load(f'{R}/build/ships.npz'); meta = json.load(open(f'{R}/build/ships.json')); blob = bytearray(open(f'{R}/build/ships.bin', 'rb').read())
@wp.kernel
def ao(m: wp.uint64, P: wp.array(dtype=wp.vec3), N: wp.array(dtype=wp.vec3), out: wp.array(dtype=float)):
    i = wp.tid(); r = wp.rand_init(5, i); n = wp.normalize(N[i]); s = float(0.)
    for k in range(256):
        q = wp.mesh_query_ray(m, P[i]+n*.006, wp.normalize(n*1.0001+wp.sample_unit_sphere_surface(r)), 3.)
        if q.result: s += wp.min(1., q.t/3.)
        else: s += 1.
    out[i] = s/256.
for k in meta:
    V, N, I = z[k+'_V'], z[k+'_N'], z[k+'_I']; m = wp.Mesh(wp.array(V, dtype=wp.vec3, device=D), wp.array(I, dtype=int, device=D)); o = wp.zeros(len(V), dtype=float, device=D)
    wp.launch(ao, len(V), inputs=[m.id, wp.array(V, dtype=wp.vec3, device=D), wp.array(N, dtype=wp.vec3, device=D), o], device=D); a = o.numpy()
    while len(blob) % 4: blob.append(0)
    meta[k]['ao'] = [len(blob), len(a)]; blob.extend(np.round(a*255).astype(np.uint8).tobytes()); print(k, 'openness', a.mean().round(2))
open(f'{R}/game/public/world/ships.bin', 'wb').write(blob); json.dump(meta, open(f'{R}/game/public/world/ships.json', 'w')); print(round(len(blob)/1e6, 1), 'MB')
