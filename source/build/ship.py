"""Two original ships, built from cross-sections. Nose +Y, right +X, up +Z, metres. blender --background --python build/ship.py
colour attribute 'mat': 0 hull paint, 1 accent paint, 2 dark machinery, 3 glass, 4 engine glow, 5 bare metal"""
import bpy, bmesh, os, math, json, random
import numpy as np
from mathutils import Vector, Matrix
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
parts = []
def finish(bm, mat, bevel=.03, seg=2, angle=28):
    me = bpy.data.meshes.new('p'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('p', me); sc.collection.objects.link(o); o['mat'] = mat
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(angle); b.harden_normals = True
    me.shade_smooth(); parts.append(o); return o
def ring(kind, w, h, n, top=1., flat=.0):
    """superellipse section: kind = squareness 2 (round) .. 6 (boxy); top scales the upper half"""
    p = []
    for i in range(n):
        a = 2*math.pi*(i+.5)/n; c, s = math.cos(a), math.sin(a)
        x = math.copysign(abs(c)**(2/kind), c)*w; z = math.copysign(abs(s)**(2/kind), s)*h*(top if s > 0 else 1)
        p.append((x, z))
    return p
def loft(secs, mat, n=24, caps=True, **k):
    """secs: (y, centre x, centre z, half width, half height, squareness, top)"""
    bm = bmesh.new(); rs = []
    for y, cx, cz, w, h, q, t in secs: rs.append([bm.verts.new((cx+x, y, cz+z)) for x, z in ring(q, w, h, n, t)])
    for a, b in zip(rs, rs[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    if caps: bm.faces.new(rs[0]); bm.faces.new(rs[-1])
    return finish(bm, mat, **k)
def slab(pts, z0, z1, mat, tip=1., M=None, **k):
    """plan outline (x, y) between two heights"""
    bm = bmesh.new(); a = [bm.verts.new((x, y, z0)) for x, y in pts]; b = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    bm.faces.new(a); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    if M is not None: bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    return finish(bm, mat, **k)
def wing(root, tip, mat, th=(.28, .09), **k):
    """root, tip: (x, z, leading y, trailing y). a lens-shaped blade"""
    bm = bmesh.new(); rs = []
    for (x, z, l, t), h in zip((root, tip), th):
        d = Vector((tip[0]-root[0], 0, tip[1]-root[1])).normalized(); up = Vector((-d.z, 0, d.x)); c = []
        for f, g in ((0, 0), (.12, .7), (.4, 1), (.8, .55), (1, .12)): c.append(Vector((x, l+(t-l)*f, z))+up*h*g)
        for f, g in ((1, .12), (.8, .55), (.4, 1), (.12, .7)): c.append(Vector((x, l+(t-l)*f, z))-up*h*g)
        rs.append([bm.verts.new(v) for v in c])
    n = len(rs[0])
    for i in range(n): bm.faces.new((rs[0][i], rs[0][(i+1) % n], rs[1][(i+1) % n], rs[1][i]))
    bm.faces.new(rs[0]); bm.faces.new(rs[1]); return finish(bm, mat, **k)
def tube(c, r0, r1, y0, y1, mat, inner=None, n=36, **k):
    bm = bmesh.new(); f = lambda r, y: [bm.verts.new((c[0]+r*math.cos(2*math.pi*i/n), y, c[1]+r*math.sin(2*math.pi*i/n))) for i in range(n)]
    rs = [f(r0, y0), f(r1, y1)]
    if inner: rs += [f(inner[1], y1), f(inner[0], y0)]; rs.append(rs[0])
    for a, b in zip(rs, rs[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    if not inner: bm.faces.new(rs[0]); bm.faces.new(rs[1])
    return finish(bm, mat, **k)
def disc(c, r, y, mat, n=36):
    bm = bmesh.new(); bm.faces.new([bm.verts.new((c[0]+r*math.cos(2*math.pi*i/n), y, c[1]+r*math.sin(2*math.pi*i/n))) for i in range(n)]); return finish(bm, mat, bevel=0)
def greeble(box, n, mat, seed, size=(.08, .4), h=(.03, .16)):
    """small machinery on top of (or under) a patch: box = x0, x1, y0, y1, z, direction"""
    rnd = random.Random(seed); x0, x1, y0, y1, z, up = box
    for i in range(n):
        w, l, t = rnd.uniform(*size)*.6, rnd.uniform(*size), rnd.uniform(*h); x, y = rnd.uniform(x0+w, x1-w), rnd.uniform(y0+l, y1-l)
        slab([(x-w, y-l), (x+w, y-l), (x+w, y+l), (x-w, y+l)], z-.05*up, z+t*up, rnd.choice([mat, mat, 5]), bevel=.012, seg=1)
def both(f): f(1); f(-1)

def hero():
    # hull: long flat nose, broad shoulders, cut off at the engines
    loft([(8.6, 0, -.12, .16, .07, 2.6, 1), (7.4, 0, -.1, .42, .17, 3, 1), (5.2, 0, -.04, .78, .33, 3.4, 1.05), (3, 0, .02, 1.05, .5, 3.6, 1.1), (.6, 0, .08, 1.3, .62, 3.8, 1.1), (-2.4, 0, .1, 1.36, .66, 4, 1.05), (-5, 0, .1, 1.14, .56, 4, 1), (-6.2, 0, .1, .9, .42, 4, 1)], 0, n=40, bevel=.02)
    loft([(3.7, 0, .42, .1, .05, 2.2, 1), (3, 0, .5, .42, .16, 2.3, 1.9), (1.9, 0, .56, .56, .2, 2.4, 2.5), (.6, 0, .62, .54, .2, 2.5, 2.3), (-.5, 0, .7, .42, .12, 2.6, 1.8)], 3, n=32, bevel=0)
    for y in (2.55, 1.35, .15): loft([(y+.045, 0, .57, .575, .21, 2.4, 2.48), (y-.045, 0, .57, .575, .21, 2.4, 2.48)], 2, n=32, bevel=.012)
    loft([(-.35, 0, .72, .46, .16, 3, 1.9), (-2.2, 0, .74, .42, .15, 3.4, 1.5), (-5.6, 0, .55, .22, .08, 3.4, 1)], 1, n=28, bevel=.02)
    slab([(-.62, 4.9), (.62, 4.9), (.84, 3.2), (-.84, 3.2)], -.52, -.36, 2, bevel=.03)
    greeble((-.7, .7, -5.6, -2.6, -.55, -1), 46, 2, 3); greeble((-.95, -.45, -5.4, -2.4, .74, 1), 26, 2, 4); greeble((.45, .95, -5.4, -2.4, .74, 1), 26, 2, 5)
    def side(m):
        c = (m*2.45, .0)
        # engine: intake lip, body, cooling ribs, nozzle petals, glow
        tube(c, .78, .86, 2.5, 2.2, 5, inner=(.66, .66), bevel=.03); tube(c, .66, .3, 2.2, 1.2, 2, bevel=0); tube(c, .12, .3, 2.75, 1.7, 5, bevel=.02)
        for i in range(14):
            a = i*2*math.pi/14; slab([(-.018, 1.75), (.018, 1.75), (.018, 2.2), (-.018, 2.2)], .1, .67, 2, M=Matrix.Translation((c[0], 0, c[1])) @ Matrix.Rotation(a, 4, 'Y'), bevel=0)
        loft([(2.2, c[0], 0, .86, .86, 2.1, 1), (.8, c[0], 0, .98, .94, 2.5, 1), (-2.2, c[0], 0, .98, .92, 2.7, 1), (-3.6, c[0], 0, .84, .82, 2.3, 1)], 0, n=40, bevel=.02)
        loft([(1.4, c[0], 0, 1.0, .965, 2.5, 1), (.9, c[0], 0, 1.01, .97, 2.5, 1)], 1, n=40, bevel=.015)
        for k in range(7): tube(c, .82-.01*k, .82-.01*k, -3.6-k*.14, -3.69-k*.14, 2 if k % 2 else 5, bevel=.015)
        tube(c, .6, .8, -5.5, -4.5, 5, inner=(.52, .7), bevel=.02); disc(c, .66, -4.75, 4); tube(c, .1, .2, -5.35, -4.7, 2, bevel=.02)
        for i in range(12):
            a = i*2*math.pi/12+.13; slab([(-.13, -5.62), (.13, -5.62), (.19, -4.4), (-.19, -4.4)], .70, .775, 2, M=Matrix.Translation((c[0], 0, c[1])) @ Matrix.Rotation(a, 4, 'Y'), bevel=.012, seg=1)
        greeble(sorted((c[0]-.45, c[0]+.45))+[-3.2, -.6, .86, 1], 30, 2, 9+m, size=(.07, .3)); greeble(sorted((c[0]-.45, c[0]+.45))+[-3.2, .4, -.86, -1], 34, 2, 19+m, size=(.07, .3))
        loft([(1.3, m*1.45, .02, .5, .2, 3, 1), (-2.8, m*1.45, .02, .5, .26, 3, 1)], 2, n=20, bevel=.02)
        # wing sweeps forward, drops at the tip, gun along the tip
        wing((m*3.2, -.05, .9, -2.9), (m*6.3, -.75, 1.5, -.5), 0, th=(.2, .08), bevel=.012); wing((m*4.6, -.33, 1.23, -.95), (m*5.1, -.45, 1.32, -.75), 1, th=(.158, .142), bevel=.006)
        loft([(2.2, m*6.35, -.77, .1, .1, 2, 1), (1.6, m*6.35, -.77, .19, .17, 2.6, 1), (-.7, m*6.35, -.77, .2, .18, 2.6, 1), (-1.3, m*6.35, -.77, .1, .1, 2.4, 1)], 0, n=20, bevel=.012)
        tube((m*6.35, -.77), .05, .05, 4.1, 2.1, 5, bevel=0, n=14); tube((m*6.35, -.77), .085, .085, 4.2, 3.8, 2, bevel=.01, n=14); tube((m*6.35, -.77), .08, .08, 2.9, 2.6, 2, bevel=.01, n=14)
        wing((m*2.75, .75, -2, -4.2), (m*3.5, 2.5, -3.7, -4.9), 0, th=(.11, .045), bevel=.01); wing((m*3.29, 2.02, -3.24, -4.71), (m*3.5, 2.5, -3.7, -4.9), 1, th=(.063, .05), bevel=.005)
        slab([(m*.5, 6.4), (m*.72, 5.2), (m*1.5, 4.6), (m*1.42, 5.0)], -.09, -.03, 1, bevel=.015)
    both(side)
def shrike():
    # the prey: a blade-nosed core with three long black fins around one big engine
    loft([(6.4, 0, 0, .07, .16, 2.4, 1), (4.6, 0, 0, .4, .48, 2.4, 1), (2, 0, 0, .8, .82, 2.8, 1), (-1.4, 0, 0, 1.12, 1.08, 3, 1), (-3.6, 0, 0, 1.0, 1.0, 2.4, 1)], 0, n=36, bevel=.02)
    loft([(4.3, 0, .36, .1, .06, 2.2, 1), (3.3, 0, .5, .32, .16, 2.4, 1.8), (1.7, 0, .74, .3, .12, 2.6, 1.5)], 3, n=24, bevel=0)
    for k in range(6): tube((0, 0), 1.04-.03*k, 1.04-.03*k, -3.6-k*.17, -3.71-k*.17, 2 if k % 2 else 5, bevel=.015)
    tube((0, 0), .85, 1.02, -5.7, -4.5, 5, inner=(.76, .9), bevel=.02); disc((0, 0), .86, -4.8, 4); tube((0, 0), .1, .3, -5.5, -4.75, 2, bevel=.02)
    for a in (90, 210, 330):
        M = Matrix.Rotation(math.radians(a-90), 4, 'Y'); n0 = len(parts)
        wing((0, .9, 1.2, -3.4), (0, 5.2, -3.6, -6.4), 0, th=(.2, .06), bevel=.012); wing((0, 2.9, -1.05, -4.8), (0, 3.3, -1.5, -5.1), 1, th=(.137, .124), bevel=.006)
        loft([(-3.2, 0, 5.25, .06, .06, 2, 1), (-4, 0, 5.25, .13, .16, 2.4, 1), (-6.6, 0, 5.25, .1, .12, 2.4, 1)], 2, n=16, bevel=.01); disc((0, 5.25), .09, -6.61, 4, n=14)
        for o in parts[n0:]: o.matrix_world = M @ o.matrix_world
    greeble((-.5, .5, -3.4, -.6, 1.03, 1), 40, 2, 31); greeble((-.55, .55, -3.4, .4, -1.03, -1), 50, 2, 32)
meta = {}; blob = bytearray()
def push(a):
    while len(blob) % 4: blob.append(0)
    at = len(blob); blob.extend(np.ascontiguousarray(a).tobytes()); return [at, int(a.size)]
dg = lambda: bpy.context.evaluated_depsgraph_get()
kept = {}
for name, f in (('hero', hero), ('shrike', shrike)):
    parts.clear(); f(); bpy.context.view_layer.update(); PV, PN, PM, PI, PP = [], [], [], [], []; base = 0
    for j, o in enumerate(parts):
        e = o.evaluated_get(dg()); me = e.to_mesh(); me.calc_loop_triangles(); n = len(me.loops); mw = np.array(o.matrix_world)
        vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ mw[:3, :3].T+mw[:3, 3]
        no = np.array([c.vector[:] for c in me.corner_normals]) @ mw[:3, :3].T; tr = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('loops', tr)
        key = np.concatenate([vi[:, None], np.round(no*200).astype(int)], 1); _, a, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        PV.append(co[vi[a]]); PN.append(no[a]); PM.append(np.full(len(a), o['mat'])); PP.append(np.full(len(a), j % 251)); PI.append(inv.reshape(-1)[tr]+base); base += len(a); e.to_mesh_clear()
    V, N, M, I, Pn = map(np.concatenate, (PV, PN, PM, PI, PP)); kept[name] = (V, N, I)
    meta[name] = {'pos': push(V.astype(np.float32)), 'nor': push(np.round(N*127).astype(np.int8)), 'mat': push(M.astype(np.uint8)), 'part': push(Pn.astype(np.uint8)), 'idx': push(I.astype(np.uint32)), 'n': len(V)}
    print('SHIP', name, len(parts), 'parts', len(I)//3, 'tris', len(V), 'points', V.min(0).round(1), V.max(0).round(1), flush=True)
    for o in parts: o.name = name; bpy.data.objects.remove(o)
np.savez(f'{R}/build/ships.npz', **{f'{k}_{x}': a for k, v in kept.items() for x, a in zip('VNI', v)})
open(f'{R}/build/ships.bin', 'wb').write(blob); json.dump(meta, open(f'{R}/build/ships.json', 'w'))
