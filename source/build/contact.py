"""Contact sheet: every rock scan under each candidate sunset sky, so the picks are made by eye.
blender --background --python contact.py"""
import bpy, os, math
from mathutils import Vector
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROCKS = ['namaqualand_cliff_01', 'namaqualand_cliff_02', 'mountainside', 'namaqualand_boulder_02',
         'namaqualand_boulder_03', 'namaqualand_boulder_05', 'namaqualand_boulders_01', 'namaqualand_rocks_01']
SKIES = ['belfast_sunset_puresky', 'qwantani_sunset_puresky', 'industrial_sunset_02_puresky', 'rosendal_park_sunset_puresky']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type = 'OPTIX'
pr.get_devices()
for d in pr.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'

# rocks in a row of two, each scaled to 8 m wide
for i, n in enumerate(ROCKS):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{R}/scans/{n}/{n}.gltf')
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
    lo = Vector([min(p[k] for p in pts) for k in range(3)])
    hi = Vector([max(p[k] for p in pts) for k in range(3)])
    print('SIZE', n, [round(v, 1) for v in hi - lo], 'meshes', sum(o.type == 'MESH' for o in new))
    e = bpy.data.objects.new(n, None)
    sc.collection.objects.link(e)
    for o in new:
        if o.parent is None:
            o.parent = e
    s = 8 / max(hi.x - lo.x, hi.y - lo.y)
    e.scale = (s, s, s)
    x, y = (i % 4) * 10 - 15, (i // 4) * -11
    e.location = Vector((x, y, 0)) - s * Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
bpy.ops.mesh.primitive_plane_add(size=400)
m = bpy.data.materials.new('ground')
m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.32, .2, .12, 1)
bpy.context.object.data.materials.append(m)

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 32
cam.location = (0, -36, 12)
cam.rotation_euler = (Vector((0, -4, 3)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x, sc.render.resolution_y = 1600, 800
w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
nt = w.node_tree
env = nt.nodes.new('ShaderNodeTexEnvironment')
nt.links.new(env.outputs[0], nt.nodes['Background'].inputs[0])
for n in SKIES:
    env.image = bpy.data.images.load(f'{R}/scans/sky/{n}.hdr')
    sc.render.filepath = f'{R}/review/contact_{n}.png'
    bpy.ops.render.render(write_still=True)
    print('DONE', n)
