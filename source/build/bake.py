"""Packs the canyon's shapes for the game and hands the whole scene to light.py, which traces the light.
blender --background world.blend --python bake.py
Light is stored per point of the thin version of each rock, for every single rock that stands in the canyon:
rgb = sky + bounced light (square root, times RANGE), a = share of the sun that gets there. The fine version looks up its three nearest thin points."""
import bpy, os, sys, json, time
import numpy as np
from mathutils.kdtree import KDTree
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SAMPLES = int(argv[0]) if argv else 128
OUT = f'{R}/game/public/world'; os.makedirs(OUT, exist_ok=True)
RANGE = 6.
THIN = {'mountainside': 3000, 'namaqualand_boulder_02': 500, 'namaqualand_boulder_03': 500}
sc = bpy.context.scene
t0 = time.time()
say = lambda *a: print('BAKE', round(time.time()-t0), 's', *a, flush=True)

def arrays(me):
    """indexed triangles with one uv per point: points are split where the uv has a seam"""
    me.calc_loop_triangles()
    nl = len(me.loops)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    no = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
    uv = np.zeros(nl*2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    tri = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('loops', tri)
    key = np.concatenate([vi[:, None], np.round(uv*8192).astype(np.int32)], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    return co[vi[first]], no[vi[first]], uv[first], inv[tri].reshape(-1, 3), vi[first], co

placed = {}
for o in list(sc.objects):
    if o.type == 'MESH' and o.data.name in THIN: placed.setdefault(o.data.name, []).append(o)
blob = bytearray(); meta = {'range': RANGE, 'kinds': {}, 'ds': 2.}
def push(a):
    while len(blob) % 4: blob.append(0)
    at = len(blob); blob.extend(np.ascontiguousarray(a).tobytes()); return [at, int(a.size)]

# ---------- thin versions, joined into one big mesh at their places
V, FC, UVL, MI, mats, base, kinds = [], [], [], [], [], 0, []
for k, (n, obs) in enumerate(placed.items()):
    me = obs[0].data
    tmp = bpy.data.objects.new('t', me.copy()); sc.collection.objects.link(tmp)
    # points that share a place but not a uv would tear when thinned: weld is not needed, glTF import keeps them joined by position here
    md = tmp.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, THIN[n]/len(me.polygons))
    thin = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp)
    thin.shade_smooth()
    p1, n1, u1, i1, v1, c1 = arrays(thin); p0, n0, u0, i0, v0, c0 = arrays(me)
    kd = KDTree(len(c1)); [kd.insert(c, i) for i, c in enumerate(c1)]; kd.balance()
    near = np.array([[(j, d) for _, j, d in kd.find_n(c, 3)] for c in c0])
    wt = 1/(near[..., 1]+1e-3*np.ptp(c1)); wt /= wt.sum(1, keepdims=True)
    M = np.array([np.array(o.matrix_world) for o in obs], np.float32)
    def lod(p, nn, u, i, li, lw):
        return {'pos': push(p.astype(np.float32)), 'nor': push(np.round(nn*127).astype(np.int8)), 'uv': push(u.astype(np.float32)), 'idx': push(i.astype(np.uint32)),
                'li': push(li.astype(np.uint16)), 'lw': push(np.round(lw*255).astype(np.uint8)), 'verts': len(p), 'tris': len(i)}
    one = np.repeat(v1[:, None], 3, 1); w1 = np.zeros((len(v1), 3)); w1[:, 0] = 1
    kinds.append((n, len(c1), len(obs), base))
    meta['kinds'][n] = {'points': len(c1), 'count': len(obs), 'first': base, 'mat': push(M.transpose(0, 2, 1)),
                        'lods': [lod(p0, n0, u0, i0, near[v0, :, 0], wt[v0]), lod(p1, n1, u1, i1, one, w1)]}
    fv = np.array([list(t.vertices) for t in thin.loop_triangles], np.int32)
    lu = np.zeros(len(thin.loops)*2, np.float32); thin.uv_layers[0].data.foreach_get('uv', lu); lu = lu.reshape(-1, 2)
    tl = np.array([list(t.loops) for t in thin.loop_triangles], np.int32)
    h = np.concatenate([c1, np.ones((len(c1), 1), np.float32)], 1)
    for m in M:
        V.append((h @ m.T)[:, :3]); FC.append(fv+base); UVL.append(lu[tl].reshape(-1, 2)); MI.append(np.full(len(fv), k, np.int32)); base += len(c1)
    mats.append(me.materials[0])
    say(n, 'x', len(obs), 'fine', len(i0), 'thin', len(i1))
V, FC, UVL, MI = map(np.concatenate, (V, FC, UVL, MI))
big = bpy.data.meshes.new('rocks')
big.vertices.add(len(V)); big.vertices.foreach_set('co', V.astype(np.float32).ravel())
big.loops.add(len(FC)*3); big.loops.foreach_set('vertex_index', FC.ravel())
big.polygons.add(len(FC)); big.polygons.foreach_set('loop_start', np.arange(len(FC), dtype=np.int32)*3)
for m in mats: big.materials.append(m)
big.polygons.foreach_set('material_index', MI)
big.uv_layers.new(name='UVMap').data.foreach_set('uv', UVL.astype(np.float32).ravel())
big.update(); big.validate(); big.shade_smooth()
for obs in placed.values():
    for o in obs: bpy.data.objects.remove(o)
for o in list(sc.objects):
    if o.type == 'MESH' and o.data.name not in ('terrain', 'head'): bpy.data.objects.remove(o)
ter = sc.objects['terrain'].data
co = np.empty(len(ter.vertices)*3, np.float32); ter.vertices.foreach_get('co', co)
tn = np.empty(len(ter.vertices)*3, np.float32); ter.vertices.foreach_get('normal', tn)
rn = np.empty(len(big.vertices)*3, np.float32); big.vertices.foreach_get('normal', rn)
ter.calc_loop_triangles(); tf = np.empty(len(ter.loop_triangles)*3, np.int32); ter.loop_triangles.foreach_get('vertices', tf)
nc = 1+2*(15+8+29+11)
meta['terrain'] = {'cols': nc, 'rows': len(ter.vertices)//nc, 'pos': push(co), 'nor': push(np.round((tn*.5+.5)*255).astype(np.uint8))}
hd = sc.objects['head'].data; hd.calc_loop_triangles()
hv = np.empty(len(hd.vertices)*3, np.float32); hd.vertices.foreach_get('co', hv); hn = np.empty(len(hv), np.float32); hd.vertices.foreach_get('normal', hn)
hf = np.empty(len(hd.loop_triangles)*3, np.int32); hd.loop_triangles.foreach_get('vertices', hf)
T_ = json.load(open(f'{R}/build/track.json'))['p']; tt = np.array(T_[2401])-np.array(T_[2399])     # which way the wall must face: back up the canyon
if (hn.reshape(-1, 3) @ tt).mean() > 0: hn = -hn; hf = hf.reshape(-1, 3)[:, ::-1].ravel()
nt_ = len(co)//3; meta['head'] = {'pos': push(hv), 'nor': push(np.round((hn*.5+.5)*255).astype(np.uint8)), 'idx': push(hf.astype(np.uint32))}
sun = sc.objects['sun']; d = np.array(sun.matrix_world.to_3x3() @ __import__('mathutils').Vector((0, 0, 1)), np.float32)
rot = next(n for n in sc.world.node_tree.nodes if n.type == 'MAPPING').inputs['Rotation'].default_value[2]
meta['sun'] = {'dir': d.tolist(), 'color': list(sun.data.color), 'power': sun.data.energy, 'sky': sc.world.node_tree.nodes['Background'].inputs[1].default_value, 'skyRot': rot}
np.savez(f'{R}/build/scene.npz', rv=V.astype(np.float32), rf=FC, rm=MI, rn=rn.reshape(-1, 3), tv=np.concatenate([co, hv]).reshape(-1, 3), tf=np.concatenate([tf, hf+nt_]).reshape(-1, 3), tn=np.concatenate([tn, hn]).reshape(-1, 3), nt=nt_)
open(f'{R}/build/shapes.bin', 'wb').write(blob); json.dump(meta, open(f'{R}/build/shapes.json', 'w'))
say('shapes', round(len(blob)/1e6, 1), 'MB')
