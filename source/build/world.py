"""Builds the canyon: track, terrain ribbon, scanned cliffs. Saves world.blend + track.json and renders look-target stills.
blender --background --python world.py -- [still s-values ...]
Units metres, Z up. s = distance along the track, u = sideways (right positive)."""
import bpy, os, sys, json, math
import numpy as np
from mathutils import Vector, Matrix
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
STILLS = [float(a) for a in argv]
rng = np.random.default_rng(7)
CANYON = 4800.
SUN_AZ, SUN_EL = math.radians(24), math.radians(17)   # azimuth left of +Y

# ---------- noise
def vnoise(x, y, seed):
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - xi, y - yi
    fx, fy = fx*fx*fx*(fx*(fx*6-15)+10), fy*fy*fy*(fy*(fy*6-15)+10)
    def h(a, b):
        n = (a*374761393 + b*668265263 + seed*1274126177) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
        return ((n ^ (n >> 16)) & 0xffff) / 65535.
    return (h(xi, yi)*(1-fx)+h(xi+1, yi)*fx)*(1-fy) + (h(xi, yi+1)*(1-fx)+h(xi+1, yi+1)*fx)*fy
def fbm(x, y, seed, o=5):
    a, t, s = .5, 0, 0
    for i in range(o):
        t = t + a*(vnoise(x, y, seed+i)*2-1); s += a; x, y, a = x*2.03, y*2.03, a*.5
    return t/s

# ---------- track: heading as a sum of sines, tightest bend about 300 m
DS = 2.
END = 11000.     # canyon to 4800, tunnel to 7400, then the open sea
S = np.arange(0, END, DS)
psi = .45*np.sin(2*np.pi*S/1500) + .2*np.sin(2*np.pi*S/870+1)
_k = np.clip((S-6500)/850, 0, 1); _k = _k*_k*(3-2*_k); psi = psi*(1-_k)+SUN_AZ*_k     # the way out points at the sun
P = np.stack([np.cumsum(-np.sin(psi))*DS, np.cumsum(np.cos(psi))*DS, 14*np.sin(S/610)+8*np.sin(S/270+2)-S*.012], 1)
T = np.stack([-np.sin(psi), np.cos(psi)], 1)
N = np.stack([T[:, 1], -T[:, 0]], 1)          # right
def at(s):
    i = np.clip(np.asarray(s)/DS, 0, len(S)-2); k = i.astype(int); f = (i-k)[..., None]
    g = lambda A: A[k]*(1-f)+A[k+1]*f
    return g(P), g(T), g(N)
def half(s, side):   # half width of the floor: narrows and opens
    return 30 + 13*fbm(np.asarray(s)/330., np.full(np.shape(s), side*9.7), 11, 3)
def rim(s, side):    # height of the walls
    return 135 + 60*fbm(np.asarray(s)/420., np.full(np.shape(s), side*5.1), 23, 3)
json.dump({'ds': DS, 'canyon': CANYON, 'p': P.round(3).tolist(), 'sunAz': SUN_AZ, 'sunEl': SUN_EL}, open(f'{R}/build/track.json', 'w'))

# ---------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 5; sc.view_settings.view_transform = 'AgX'
sc.view_settings.exposure = .35

# ---------- terrain ribbon: one cross-section per row, floor -> scree -> stepped wall -> plateau
rows = np.arange(0, CANYON+1, 3.)
fl = np.linspace(0, 1, 16)[1:]; sr = np.linspace(0, 1, 9)[1:]; wl = np.linspace(0, 1, 30)[1:]; pl = np.linspace(0, 1, 12)[1:]
def side_profile(s, side):
    w, h = half(s, side)[:, None], rim(s, side)[:, None]
    n = len(s); u = []; z = []
    u.append(w*fl[None]);                    z.append(1.5*fl[None]**3*np.ones((n, 1)))
    u.append(w+22*sr[None]);                 z.append(1.5+13*sr[None]**1.4*np.ones((n, 1)))
    step = wl + .035*np.sin(wl*2*np.pi*5)    # ledges
    u.append(w+22+34*step[None]);            z.append(14.5+(h-14.5)*wl[None])
    u.append(w+56+170*pl[None]**1.3);        z.append(h+10*np.sin(pl[None]*2))
    return np.concatenate(u, 1)*side, np.concatenate(z, 1)
ul, zl = side_profile(rows, -1); ur, zr = side_profile(rows, 1)
U = np.concatenate([ul[:, ::-1], np.zeros((len(rows), 1)), ur], 1)
Z = np.concatenate([zl[:, ::-1], np.zeros((len(rows), 1)), zr], 1)
p, t, nn = at(rows)
SS = np.repeat(rows[:, None], U.shape[1], 1)
steep = np.clip((np.abs(Z)-8)/25, 0, 1)
arc = np.sign(U)*(np.abs(U)+Z)               # length across the surface, so noise does not smear on walls
U = U + np.sign(U)*steep*(16*fbm(SS/70, arc/60, 31)+5*fbm(SS/17, arc/9, 41))
Z = Z + (1-steep)*(1.6*fbm(SS/24, arc/24, 51)+.5*fbm(SS/6, arc/6, 61)) + steep*6*fbm(SS/45, arc/45, 71)
X = np.stack([p[:, None, 0]+nn[:, None, 0]*U, p[:, None, 1]+nn[:, None, 1]*U, p[:, None, 2]+Z], -1)
nr, nc = U.shape
idx = np.arange(nr*nc).reshape(nr, nc)
F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
me = bpy.data.meshes.new('terrain')
me.from_pydata(X.reshape(-1, 3), [], F.tolist())
uv = me.uv_layers.new(name='uv')
luv = np.stack([arc, SS], -1).reshape(-1, 2)[F.reshape(-1)]/14.
uv.data.foreach_set('uv', luv.ravel().astype(np.float32))
me.shade_smooth()
ter = bpy.data.objects.new('terrain', me); sc.collection.objects.link(ter)

def scan_mat(name, tint, near, s1=9., s2=53.):
    """ground/rock material from a tiled scan, second scale laid over it so the tiling does not show"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .93
    d = [f for f in os.listdir(f'{R}/scans/{near}/textures')]
    pick = lambda k: bpy.data.images.load(f'{R}/scans/{near}/textures/'+next(f for f in d if k in f), check_existing=True)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    def tex(img, scale, cs):
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,)*3
        nt.links.new(geo.outputs['Position'], mp.inputs[0])
        x = nt.nodes.new('ShaderNodeTexImage'); x.image = img; x.projection = 'BOX'; x.projection_blend = .3
        x.image.colorspace_settings.name = cs; nt.links.new(mp.outputs[0], x.inputs[0]); return x
    a, c = tex(pick('diff'), 1/s1, 'sRGB'), tex(pick('diff'), 1/s2, 'sRGB')
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = .45
    nt.links.new(a.outputs[0], mx.inputs[6]); nt.links.new(c.outputs[0], mx.inputs[7])
    tn = nt.nodes.new('ShaderNodeMix'); tn.data_type = 'RGBA'; tn.blend_type = 'MULTIPLY'; tn.inputs[0].default_value = 1
    tn.inputs[7].default_value = (*tint, 1); nt.links.new(mx.outputs[2], tn.inputs[6])
    nt.links.new(tn.outputs[2], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .7; bp.inputs['Distance'].default_value = .6
    nt.links.new(a.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
me.materials.append(scan_mat('ground', (1.3, .92, .68), 'dry_riverbed_rock', 7., 41.))
me.materials.append(scan_mat('wall', (1.3, .9, .68), 'cliff_side', 16., 67.))
mid = np.abs(Z).reshape(-1)[F].mean(1)
me.polygons.foreach_set('material_index', (mid > 9).astype(np.int32))

# ---------- scans, thinned, base at the origin
def load(n, tris, tint):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{R}/scans/{n}/{n}.gltf')
    new = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in new if o.type == 'MESH']
    o = max(ms, key=lambda q: len(q.data.polygons))
    bpy.context.view_layer.update()
    mesh = o.data.copy(); mesh.transform(o.matrix_world)
    for q in new: bpy.data.objects.remove(q)
    ob = bpy.data.objects.new('src_'+n, mesh); sc.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, tris/len(mesh.polygons))
    lean = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    c = np.empty(len(lean.vertices)*3, np.float32); lean.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
    lo, hi = c.min(0), c.max(0)
    lean.transform(Matrix.Translation(-Vector(((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]))))
    lean.name = n; lean.shade_smooth()
    for m in lean.materials:      # one stone colour for the whole canyon
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF') or next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
        l = b.inputs['Base Color'].links
        if l:
            tn = nt.nodes.new('ShaderNodeMix'); tn.data_type = 'RGBA'; tn.blend_type = 'MULTIPLY'; tn.inputs[0].default_value = 1
            tn.inputs[7].default_value = (*tint, 1); nt.links.new(l[0].from_socket, tn.inputs[6]); nt.links.new(tn.outputs[2], b.inputs['Base Color'])
    print('SCAN', n, len(lean.polygons), 'tris', [round(float(v), 1) for v in hi-lo], flush=True)
    return lean, hi-lo
LIB = {
    'mountainside': load('mountainside', 14000, (1.35, .93, .72)),
    'namaqualand_cliff_01': load('namaqualand_cliff_01', 10000, (1.25, .85, .66)),
    'namaqualand_cliff_02': load('namaqualand_cliff_02', 14000, (1.25, .85, .66)),
    'namaqualand_boulder_02': load('namaqualand_boulder_02', 4000, (1.1, .85, .7)),
    'namaqualand_boulder_03': load('namaqualand_boulder_03', 4000, (.95, .72, .58)),
}
placed = []
def put(n, s, u, z, size, face, lean=0., roll=0., sink=0.):
    """size: metres tall; face: +1 looks right, -1 looks left"""
    mesh, dim = LIB[n]; k = size/dim[2]
    p, t, nn = at(np.array([s])); p, t, nn = p[0], t[0], nn[0]
    front = Vector((nn[0]*face, nn[1]*face, 0)); up = Vector((0, 0, 1)); right = front.cross(up)*-1
    rot = Matrix((right, -front, up)).transposed()      # model x, y (its front is -y), z
    rot = rot @ Matrix.Rotation(-lean, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y')
    mid_ = Vector((0, 0, size/2)); shift = mid_ - rot @ mid_
    loc = Vector((p[0]+nn[0]*u, p[1]+nn[1]*u, p[2]+z-sink*size)) + shift
    M = Matrix.Translation(loc) @ rot.to_4x4() @ Matrix.Diagonal((k, k, k, 1))
    o = bpy.data.objects.new(n, mesh); o.matrix_world = M; sc.collection.objects.link(o)
    placed.append({'n': n, 's': round(float(s), 1), 'm': [round(v, 5) for r in M for v in r]})
def wall_u(z, w, h):      # where the terrain wall stands at height z
    return w+22+34*np.clip((z-14.5)/(h-14.5), 0, 1.15) if z > 14.5 else w+22*max(z-1.5, 0)/13
for side in (-1, 1):
    for z0 in (-6, 30, 66, 102, 138):
        s = rng.uniform(0, 30)
        while s < CANYON:
            w, h = float(half(np.array([s]), side)[0]), float(rim(np.array([s]), side)[0])
            size = rng.uniform(50, 74)
            if z0+size*.62 < h+6:
                k = size/LIB['mountainside'][1][2]; zc = z0+size/2
                put('mountainside', s, side*(wall_u(zc, w, h)+k*rng.uniform(-1.0, .35)), z0+rng.uniform(-5, 5), size, -side, rng.uniform(.2, .34), rng.uniform(-.12, .12)+(math.pi if rng.random() < .4 else 0))
            s += size*.97*rng.uniform(.42, .6)
    for _ in range(330):          # fallen rock at the foot of the walls, never in the flight line
        s = rng.uniform(0, CANYON); w = float(half(np.array([s]), side)[0])
        n = rng.choice(['namaqualand_boulder_02', 'namaqualand_boulder_03'])
        size = 1.2+9*rng.random()**3
        if s > CANYON-60: continue
        put(n, s, side*(w+rng.uniform(-9, 14)), 1, size, rng.choice([-1, 1]), rng.uniform(-.2, .2), rng.uniform(-.3, .3), .25)
# the end of the canyon: a wall of rock with the tunnel's mouth in it, 17 m up, 22 m wide each way
pe, te, ne = (a[0] for a in at(np.array([CANYON])))
ga, gr = np.linspace(0, 2*np.pi, 73), 23.5+300*np.linspace(0, 1, 40)**1.5
GA, GR = np.meshgrid(ga, gr); bul = np.clip((GR-24)/20, 0, 1)
hx, hz = GR*np.cos(GA), GR*np.sin(GA); back = bul*(-9+9*fbm(hx/40, hz/40, 91)+3*fbm(hx/11, hz/11, 92))-hz*.12*bul
HV = np.stack([pe[0]+ne[0]*hx+te[0]*back*-1, pe[1]+ne[1]*hx+te[1]*back*-1, pe[2]+17+hz], -1).reshape(-1, 3)
hi_ = np.arange(HV.shape[0]).reshape(GA.shape); HF = np.stack([hi_[:-1, :-1], hi_[:-1, 1:], hi_[1:, 1:], hi_[1:, :-1]], -1).reshape(-1, 4)
hm = bpy.data.meshes.new('head'); hm.from_pydata(HV, [], HF.tolist()); hm.shade_smooth(); hm.materials.append(me.materials[1]); hm.uv_layers.new(name='uv')
sc.collection.objects.link(bpy.data.objects.new('head', hm))
mesh, dim = LIB['mountainside']
for rad, cnt in ((57, 9), (98, 13), (142, 16)):
    for i in range(cnt):
        a = math.pi*(i+.5)/cnt*1.16-.25+rng.uniform(-.06, .06); size = rng.uniform(50, 62); k = size/dim[2]; hh = 17+rad*math.sin(a)
        rot = Matrix(((ne[0], te[0], 0), (ne[1], te[1], 0), (0, 0, 1))) @ Matrix.Rotation(-rng.uniform(.06, .2), 3, 'X') @ Matrix.Rotation(rng.uniform(-.3, .3)+(math.pi if rng.random() < .4 else 0), 3, 'Y')
        loc = Vector((pe[0]+ne[0]*rad*math.cos(a)-te[0]*(6-k*1.2), pe[1]+ne[1]*rad*math.cos(a)-te[1]*(6-k*1.2), pe[2]+hh)) - rot @ Vector((0, 0, size/2))
        o = bpy.data.objects.new('mountainside', mesh); o.matrix_world = Matrix.Translation(loc) @ rot.to_4x4() @ Matrix.Diagonal((k, k, k, 1)); sc.collection.objects.link(o)
# rocks to fly around, and boulders jammed between the walls overhead: things that rush past close by
SP = []
def raw(n, s, u, z, S, R3):
    p, t, nn = (a[0] for a in at(np.array([s]))); base = Matrix(((nn[0], t[0], 0), (nn[1], t[1], 0), (0, 0, 1)))
    c = Vector(LIB[n][1])*.5; c.x = c.y = 0
    M = Matrix.Translation(Vector((p[0]+nn[0]*u, p[1]+nn[1]*u, p[2]+z))) @ (base @ R3).to_4x4() @ Matrix.Diagonal((*S, 1)) @ Matrix.Translation(-c)
    o = bpy.data.objects.new(n, LIB[n][0]); o.matrix_world = M; sc.collection.objects.link(o)
for i, s in enumerate((820, 1130, 1420, 1790, 2060, 2480, 2790, 3130, 3420, 3830, 4130)):
    u = (-1)**i*rng.uniform(9, 16); hh = rng.uniform(46, 62)
    raw('namaqualand_boulder_03', s, u, hh/2-7, (rng.uniform(6.2, 7.6), hh/3.07, rng.uniform(8.5, 10.5)), Matrix.Rotation(rng.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(math.pi/2+rng.uniform(-.1, .1), 3, 'X'))
    raw('namaqualand_boulder_02', s-4, u*1.5, 2, (6, 7, 6), Matrix.Rotation(rng.uniform(0, 6), 3, 'Z')); SP.append([s, round(u, 2), 10.5, round(hh-9, 1)])
for s in (980, 1620, 2290, 2960, 3640, 4350):
    wd = float(half(np.array([s]), -1)[0]+half(np.array([s]), 1)[0])+84
    raw('namaqualand_boulder_02', s, 0, rng.uniform(76, 84), (wd/2.53, wd*.2, wd*.17), Matrix.Rotation(rng.uniform(-.25, .25), 3, 'Z') @ Matrix.Rotation(rng.uniform(-.16, .16), 3, 'Y'))
json.dump({'ds': DS, 'canyon': CANYON, 'p': P.round(5).tolist(), 'sunAz': SUN_AZ, 'sunEl': SUN_EL, 'spires': SP}, open(f'{R}/build/track.json', 'w'))
json.dump(placed, open(f'{R}/build/placed.json', 'w'))
print('PLACED', len(placed), 'terrain verts', nr*nc, flush=True)

# ---------- light: the sky scan turned so that its sun sits where ours does, its own sun disc capped, a lamp instead
img = bpy.data.images.load(f'{R}/scans/sky/qwantani_sunset_puresky.hdr')
iw, ih = img.size; px = np.empty(iw*ih*4, np.float32); img.pixels.foreach_get(px); px = px.reshape(ih, iw, 4)
lum = px[..., :3].sum(-1); iy, ix = np.unravel_index(lum.argmax(), lum.shape)
sky_dir = (ix+.5)/iw*2*np.pi - np.pi      # Blender: centre of the picture is +X, turning clockwise seen from above
print('SKY SUN elevation', round(((iy+.5)/ih-.5)*180, 1), 'peak', float(lum.max()), flush=True)
px[..., :3] = np.minimum(px[..., :3], 12.); img.pixels.foreach_set(px.ravel()); img.update(); img.pack()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img
mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
have = math.pi - sky_dir - math.pi                      # angle of the sky's sun from +X, counter-clockwise
want = math.pi/2 + SUN_AZ
mp.inputs['Rotation'].default_value = (0, 0, have-want)
nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0]); nt.links.new(env.outputs[0], nt.nodes['Background'].inputs[0])
nt.nodes['Background'].inputs[1].default_value = 2.2
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 13; sun.data.color = (1, .66, .38); sun.data.angle = math.radians(.6)
d = Vector((-math.sin(SUN_AZ)*math.cos(SUN_EL), math.cos(SUN_AZ)*math.cos(SUN_EL), math.sin(SUN_EL)))
sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()

# ---------- stills from the height a chase camera would have
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 24; cam.data.clip_end = 20000
bpy.ops.wm.save_as_mainfile(filepath=f'{R}/build/world.blend', compress=False)
sc.render.resolution_x, sc.render.resolution_y = 1280, 540
for s in STILLS:
    a, b = at(np.array([s]))[0][0], at(np.array([s+140]))[0][0]
    cam.location = (a[0], a[1], a[2]+17)
    cam.rotation_euler = (Vector((b[0], b[1], b[2]+24))-cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{R}/review/target_{int(s)}.png'; bpy.ops.render.render(write_still=True); print('STILL', s, flush=True)
