"""Path tracer on the graphics card (NVIDIA Warp). Light for every point of the canyon -> game/public/world/canyon.bin + .json
python build/light.py [rays per point]"""
import sys, os, json, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{R}/build/pylib')
import numpy as np, warp as wp
from PIL import Image
RAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 256
wp.init(); t0 = time.time(); D = 'cuda:0'
z = np.load(f'{R}/build/scene.npz'); meta = json.load(open(f'{R}/build/shapes.json')); blob = bytearray(open(f'{R}/build/shapes.bin', 'rb').read())
def mean(path, tint):
    a = np.asarray(Image.open(path).convert('RGB').resize((256, 256)), np.float32)/255
    c = (a**2.2).mean((0, 1))*tint; g = c @ (.3, .6, .1)
    return np.minimum((c*.7+g*.3)*1.35, .85)     # DESAT .3, LIFT 1.35: the game's shaders do the same
def diff(n): t = f'{R}/scans/{n}/textures'; return f'{t}/'+next(f for f in os.listdir(t) if 'diff' in f)
TINT = {'mountainside': (1.35, .93, .72), 'namaqualand_boulder_02': (1.1, .85, .7), 'namaqualand_boulder_03': (.95, .72, .58)}
alb = [mean(diff(n), TINT[n]) for n in meta['kinds']] + [mean(diff('dry_riverbed_rock'), (1.3, .92, .68)), mean(diff('cliff_side'), (1.3, .9, .68))]
nr = len(z['rv']); V = np.concatenate([z['rv'], z['tv']]); F = np.concatenate([z['rf'], z['tf']+nr]); NN = np.concatenate([z['rn'], z['tn']])
floor = np.zeros(len(z['tf']), np.int32)+len(alb)-2; floor[np.abs(z['tn'][z['tf']][:, :, 2]).mean(1) < .8] = len(alb)-1
FM = np.concatenate([z['rm'], floor]); FA = np.array(alb, np.float32)[FM]
print('albedo', np.round(alb, 2).tolist(), 'points', len(V), 'tris', len(F))
import subprocess
def sky():     # radiance .hdr reader is not in PIL: numpy, new-style run lengths
    f = open(f'{R}/scans/sky/qwantani_sunset_puresky.hdr', 'rb').read(); i = f.index(b'\n\n')+2; j = f.index(b'\n', i); h, w = int(f[i:j].split()[1]), int(f[i:j].split()[3]); b = np.frombuffer(f, np.uint8, offset=j+1); o = np.empty((h, 4, w), np.uint8); p = 0
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0
            while x < w:
                n = int(b[p])
                if n > 128: o[y, c, x:x+n-128] = b[p+1]; x += n-128; p += 2
                else: o[y, c, x:x+n] = b[p+1:p+1+n]; x += n; p += 1+n
    a = o.transpose(0, 2, 1).astype(np.float32); return a[..., :3]*np.exp2(a[..., 3:]-136)
S = np.minimum(sky(), 12.); S = S.reshape(S.shape[0]//16, 16, S.shape[1]//16, 16, 3).mean((1, 3)); sh, sw = S.shape[:2]
sun = meta['sun']; E3 = np.array(sun['color'])*sun['power']/np.pi
mesh = wp.Mesh(wp.array(V, dtype=wp.vec3, device=D), wp.array(F.ravel(), dtype=int, device=D))
P, N_, A, SK = wp.array(V, dtype=wp.vec3, device=D), wp.array(NN, dtype=wp.vec3, device=D), wp.array(FA, dtype=wp.vec3, device=D), wp.array(S, dtype=wp.vec3, device=D)
@wp.func
def cosdir(n: wp.vec3, r: wp.uint32):
    return wp.normalize(n*1.0001+wp.sample_unit_sphere_surface(r))
@wp.kernel
def trace(m: wp.uint64, P: wp.array(dtype=wp.vec3), N: wp.array(dtype=wp.vec3), A: wp.array(dtype=wp.vec3), sk: wp.array2d(dtype=wp.vec3), rot: float, gain: float, sd: wp.vec3, sc: wp.vec3, rays: int, seed: int, amb: wp.array(dtype=wp.vec3), vis: wp.array(dtype=float)):
    i = wp.tid(); r = wp.rand_init(seed, i); n = wp.normalize(N[i]); o0 = P[i]+n*.08; s = wp.vec3(0., 0., 0.); v = float(0.)
    for k in range(rays):
        q = wp.mesh_query_ray(m, o0+n*.1, wp.normalize(sd+wp.sample_unit_sphere(r)*.006), 4000.)
        if not q.result: v += 1.
        o = o0; d = cosdir(n, r); t = wp.vec3(1., 1., 1.)
        for b in range(4):
            q = wp.mesh_query_ray(m, o, d, 4000.)
            if not q.result:
                a = wp.atan2(d[1], d[0])+rot; u = .5-a/6.2831853; u = u-wp.floor(u); w = .5-wp.asin(wp.clamp(d[2], -1., 1.))/3.14159265
                if d[2] > -.02: s += wp.cw_mul(t, sk[wp.min(int(w*float(sk.shape[0])), sk.shape[0]-1), wp.min(int(u*float(sk.shape[1])), sk.shape[1]-1)])*gain
                break
            g = wp.normalize(q.normal)
            if wp.dot(g, d) > 0.: break                      # the back of a rock: dark
            t = wp.cw_mul(t, A[q.face]); o = o+d*q.t+g*.05
            c = wp.dot(g, sd)
            if c > 0.:
                h = wp.mesh_query_ray(m, o, sd, 4000.)
                if not h.result: s += wp.cw_mul(t, sc)*c
            d = cosdir(g, r)
    amb[i] = amb[i]+s; vis[i] = vis[i]+v
amb = wp.zeros(len(V), dtype=wp.vec3, device=D); vis = wp.zeros(len(V), dtype=float, device=D); step = 16; n = 0
while n < RAYS:
    wp.launch(trace, len(V), inputs=[mesh.id, P, N_, A, SK, float(sun['skyRot']), float(sun['sky']), wp.vec3(*sun['dir']), wp.vec3(*E3), step, 100+n, amb, vis], device=D); wp.synchronize(); n += step
    if n == step: print('first', step, 'rays', round(time.time()-t0, 1), 's', flush=True)
amb, vis = amb.numpy()/n, vis.numpy()/n
print('traced', round(time.time()-t0, 1), 's  ambient', amb.mean(0).round(3), 'p99', np.percentile(amb, 99).round(2), 'sun share', vis.mean().round(3), 'nan', int(np.isnan(amb).sum()))
L = np.round(np.concatenate([np.sqrt(np.clip(amb/meta['range'], 0, 1)), vis[:, None]], 1)*255).astype(np.uint8)
def push(a):
    while len(blob) % 4: blob.append(0)
    at = len(blob); blob.extend(a.tobytes()); return [at, int(a.size)]
meta['light'] = push(L[:nr]); meta['points'] = nr; nt = int(z['nt']); meta['terrain']['light'] = push(L[nr:nr+nt]); meta['head']['light'] = push(L[nr+nt:])
O = f'{R}/game/public/world'; os.makedirs(O, exist_ok=True)
open(f'{O}/canyon.bin', 'wb').write(blob); json.dump(meta, open(f'{O}/canyon.json', 'w')); print('packed', round(len(blob)/1e6, 1), 'MB')
