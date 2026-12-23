"""The tunnel: plated walls, ribs, pipes, lamps and girders, s 4800 to 7400, its light traced on the graphics card.
python build/tunnel.py [rays]. Place = (s, angle, distance from the axis); the axis runs 17 m above the track."""
import sys, os, json, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{R}/build/pylib')
import numpy as np, warp as wp
RAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 192
K = json.load(open(f'{R}/build/track.json')); P = np.array(K['p']); DS = K['ds']; S0, S1, RAD = 4800., 7400., 22.
rng = np.random.default_rng(3); T = np.gradient(P, axis=0); T[:, 2] = 0; T /= np.linalg.norm(T, axis=1)[:, None]
def world(s, a, r):
    x = np.clip(np.asarray(s, float)/DS, 0, len(P)-2); i = x.astype(int); f = (x-i)[..., None]; p = P[i]*(1-f)+P[i+1]*f; t = T[i]*(1-f)+T[i+1]*f
    u, h = r*np.cos(a), r*np.sin(a); return np.stack([p[..., 0]+t[..., 1]*u, p[..., 1]-t[..., 0]*u, p[..., 2]+17+h], -1)
def octo(a):      # eight-sided, a little flat below
    k = np.pi/4; m = (a+k/2) % k-k/2; r = RAD*np.cos(k/2)/np.cos(m); return np.minimum(r, 17.5/np.maximum(-np.sin(a), 1e-3))
V, M, F, base = [], [], [], 0
def patch(s, a, r, mat):        # grids (n, m) of places -> quads
    global base
    n, m = s.shape; i = np.arange(n*m).reshape(n, m)+base; V.append(np.stack([s, a, r], -1).reshape(-1, 3)); M.append(np.full(n*m, mat)); base += n*m
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); F.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))
def box(s0, s1, a0, a1, r0, r1, mat, ns=2, na=2, top=None):   # a plate on the wall: r1 nearer the axis; r as a function of the wall
    s, a = np.linspace(s0, s1, ns), np.linspace(a0, a1, na); S, A = np.meshgrid(s, a, indexing='ij'); w = octo(A); patch(S, A, w-r1, mat if top is None else top)
    for e in (s0, s1): A2, Q = np.meshgrid(a, [r0, r1], indexing='ij'); patch(np.full_like(A2, e), A2, octo(A2)-Q, mat)
    for e in (a0, a1): S2, Q = np.meshgrid(s, [r0, r1], indexing='ij'); patch(S2, np.full_like(S2, e), octo(np.full_like(S2, e))-Q, mat)
# mat: 0 concrete plate, 1 dark metal, 2 bare pipe, 3 white lamp, 4 amber lamp, 5 hazard paint
s = S0; row = 0; NA = 24
while s < S1:
    L = 8.
    for j in range(NA):
        a0, a1 = 2*np.pi*j/NA, 2*np.pi*(j+1)/NA; d = rng.choice([0, .25, .5, .9], p=[.3, .3, .25, .15]); g = .006
        box(s+.12, s+L-.12, a0+g, a1-g, -.5, d, int(rng.random() < .3), 5, 3)
        if rng.random() < .35:       # boxes and vents on the plate
            for _ in range(rng.integers(1, 5)):
                c, b = s+rng.uniform(1, L-2), a0+rng.uniform(.03, .2); box(c, c+rng.uniform(.5, 2), b, b+rng.uniform(.02, .06), d-.05, d+rng.uniform(.2, .8), int(rng.integers(1, 3)))
    if row % 3 == 0:                 # rib, with lamps let into every second one
        for j in range(NA*2): box(s-.9, s+.9, 2*np.pi*j/NA/2, 2*np.pi*(j+1)/NA/2, 0, 2.1, 1)
        if row % 6 == 0:
            am = (row//6) % 5 == 4
            for a in (np.pi/2, np.pi/2+.95, np.pi/2-.95, np.pi+.2, -.2): box(s-.35, s+.35, a-.17, a+.17, 2.0, 2.3, 4 if am else 3, 2, 5)
    s += L; row += 1
for z0, z1 in ((S0-11, S0+1), (S1-1, S1+9)):       # collars of concrete at both mouths
    for j in range(48):
        a0, a1 = 2*np.pi*j/48, 2*np.pi*(j+1)/48; box(z0, z1, a0, a1, -9, .6, 0, 5, 3); S2, A2 = np.meshgrid(np.linspace(z0, z1, 5), np.linspace(a0, a1, 3), indexing='ij'); patch(S2, A2, octo(A2)+9, 0)
        if j % 4 == 1: box(z0-.5, z0+.3, a0+.01, a1-.01, -5, -3.6, 1, 2, 2); box(z0-.55, z0-.4, a0+.03, a1-.03, -4.7, -3.9, 4, 2, 2)
ss = np.arange(S0, S1+1, 4.)
for a, r, off in ((.62, .75, 1.9), (.70, .4, 1.5), (2.45, .9, 2.1), (2.56, .45, 1.6), (-.62, .6, 1.8), (3.75, 1.0, 2.2), (3.9, .4, 1.5), (1.25, .5, 1.6), (1.32, .3, 1.3)):
    q = np.linspace(0, 2*np.pi, 9); SS, QQ = np.meshgrid(ss, q, indexing='ij'); c = octo(np.array([a]))[0]-off; u, h = c*np.cos(a)+r*np.cos(QQ), c*np.sin(a)+r*np.sin(QQ); patch(SS, np.arctan2(h, u), np.hypot(u, h), 2)
gird = []                             # girders to dodge: (s, turn, shift from the axis, half thickness)
for k, s in enumerate(np.arange(S0+330, S1-260, 215)):
    t, sh, th = rng.uniform(0, np.pi), rng.uniform(-9, 9), rng.uniform(1.5, 2.6); gird.append([round(float(s), 2), round(float(t), 4), round(float(sh), 3), round(float(th), 3)])
    def bar(l0, l1, w0, w1, s0, s1, mat, n=30):
        l = np.linspace(l0, l1, n); c, z = np.cos(t), np.sin(t)
        for (wa, sa), (wb, sb) in zip(((w0, s0), (w1, s0), (w1, s1), (w0, s1)), ((w1, s0), (w1, s1), (w0, s1), (w0, s0))):
            Lg = np.stack([l, l], 1); W = np.stack([np.full(n, wa), np.full(n, wb)], 1); u, h = Lg*c-W*z, Lg*z+W*c; patch(np.stack([np.full(n, sa), np.full(n, sb)], 1), np.arctan2(h, u), np.hypot(u, h), mat)
    e = np.sqrt(max(RAD**2-sh**2, 1)); bar(-e, e, sh-th, sh-th*.45, s-1.8, s+1.8, 1); bar(-e, e, sh+th*.45, sh+th, s-1.8, s+1.8, 1); bar(-e, e, sh-th*.5, sh+th*.5, s-.4, s+.4, 5)
    for l in np.linspace(-e+3, e-3, 5): bar(l-.7, l+.7, sh-.25, sh+.25, s-2.0, s-1.8, 4, 2)
Q = np.concatenate(V); M = np.concatenate(M).astype(np.uint8); F = np.concatenate(F); X = world(Q[:, 0], Q[:, 1], Q[:, 2])
n = np.cross(X[F[:, 1]]-X[F[:, 0]], X[F[:, 2]]-X[F[:, 0]]); N = np.zeros_like(X); [np.add.at(N, F[:, i], n) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
ax = world(Q[:, 0], np.zeros(len(Q)), np.zeros(len(Q))); 
pipe = M == 2
# plates look at the axis, and sides look out of their plate: both sides are tried when the light is traced, the open one wins
flip = (N*(ax-X)).sum(1) < -.02; N[flip & ~np.isin(M, (5,))] *= -1
print('tunnel', len(X), 'points', len(F), 'tris', len(gird), 'girders', flush=True)
wp.init(); D = 'cuda:0'; t0 = time.time(); EM = np.zeros((len(M), 3), np.float32); EM[M == 3] = (16, 19, 23); EM[M == 4] = (26, 9, 1.6)
AL = np.array([[.23, .22, .21], [.10, .10, .105], [.2, .19, .18], [.5, .5, .5], [.5, .4, .3], [.42, .27, .05]], np.float32)[M]
sun = json.load(open(f'{R}/build/shapes.json'))['sun']; mesh = wp.Mesh(wp.array(X.astype(np.float32), dtype=wp.vec3, device=D), wp.array(F.ravel().astype(np.int32), dtype=int, device=D))
f0 = F[:, 0]
@wp.kernel
def trace(m: wp.uint64, P: wp.array(dtype=wp.vec3), N: wp.array(dtype=wp.vec3), A: wp.array(dtype=wp.vec3), E: wp.array(dtype=wp.vec3), sd: wp.vec3, rays: int, seed: int, out: wp.array(dtype=wp.vec3), openw: wp.array(dtype=float)):
    i = wp.tid(); r = wp.rand_init(seed, i); n = N[i]; s = wp.vec3(0., 0., 0.); w = float(0.)
    for k in range(rays):
        o = P[i]+n*.03; d = wp.normalize(n*1.0001+wp.sample_unit_sphere_surface(r)); t = wp.vec3(1., 1., 1.)
        for b in range(5):
            q = wp.mesh_query_ray(m, o, d, 1500.)
            if not q.result:
                g = wp.max(wp.dot(d, sd), 0.); s += wp.cw_mul(t, wp.vec3(.8, .75, .8)+wp.vec3(30., 17., 9.)*wp.pow(g, 24.)); break
            if b == 0: w += wp.min(1., q.t/4.)
            s += wp.cw_mul(t, E[q.face]); t = wp.cw_mul(t, A[q.face]); g2 = wp.normalize(q.normal)
            if wp.dot(g2, d) > 0.: g2 = -g2
            o = o+d*q.t+g2*.03; d = wp.normalize(g2*1.0001+wp.sample_unit_sphere_surface(r))
    out[i] = out[i]+s; openw[i] = openw[i]+w
ar = lambda a: wp.array(a.astype(np.float32), dtype=wp.vec3, device=D)
def run(N, rays, seed):
    o = wp.zeros(len(X), dtype=wp.vec3, device=D); w = wp.zeros(len(X), dtype=float, device=D); k = 0
    while k < rays: wp.launch(trace, len(X), inputs=[mesh.id, ar(X), ar(N), ar(AL[f0]), ar(EM[f0]), wp.vec3(*sun['dir']), 16, seed+k, o, w], device=D); wp.synchronize(); k += 16
    return o.numpy()/k, w.numpy()/k
_, w1 = run(N, 16, 1); _, w2 = run(-N, 16, 1); N[w2 > w1+.08] *= -1
L, _ = run(N, RAYS, 50); RANGE = 12.
print('traced', round(time.time()-t0, 1), 's mean', L.mean(0).round(3), 'p99', np.percentile(L, 99).round(2), 'turned', int((w2 > w1+.08).sum()))
blob = bytearray()
def push(a):
    while len(blob) % 4: blob.append(0)
    at = len(blob); blob.extend(np.ascontiguousarray(a).tobytes()); return [at, int(a.size)]
order = np.argsort(Q[F[:, 0], 0], kind='stable'); F = F[order]; cut = np.searchsorted(Q[F[:, 0], 0], np.arange(S0, S1+51, 50.))
meta = {'s0': S0, 's1': S1, 'rad': RAD, 'range': RANGE, 'girders': gird, 'cut': cut.tolist(), 'n': len(X), 'pos': push(X.astype(np.float32)), 'nor': push(np.round(N*127).astype(np.int8)), 'tc': push(Q.astype(np.float32)), 'mat': push(M), 'light': push(np.concatenate([np.round(np.sqrt(np.clip(L/RANGE, 0, 1))*255), np.full((len(L), 1), 255)], 1).astype(np.uint8)), 'idx': push(F.astype(np.uint32))}
open(f'{R}/game/public/world/tunnel.bin', 'wb').write(blob); json.dump(meta, open(f'{R}/game/public/world/tunnel.json', 'w')); print(round(len(blob)/1e6, 1), 'MB')
