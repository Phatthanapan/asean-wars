"""ตัวช่วยเรียก Blender (bpy): จำลองผ้า คลี่ UV ลดเหลี่ยม อบเงา และเรนเดอร์ดูตัวอย่าง"""
import bpy, numpy as np, math
from mathutils import Matrix
Z = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)   # y ขึ้น -> z ขึ้น
Y = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.cycles.device = 'CPU'
def mesh(name, v, f, uv=None, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata(Z(np.asarray(v, float)).tolist(), [], np.asarray(f).tolist()); m.update()
    if uv is not None: l = m.uv_layers.new(name='UV'); l.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    if smooth: m.polygons.foreach_set('use_smooth', [True]*len(m.polygons))
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
def get(o, ev=False):
    if ev: m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    else: m = o.data
    m.calc_loop_triangles(); v = np.empty(len(m.vertices)*3, np.float32); m.vertices.foreach_get('co', v); n = len(m.loop_triangles); f = np.empty(n*3, np.int32); m.loop_triangles.foreach_get('vertices', f); uv = None
    if m.uv_layers: l = np.empty(n*3, np.int32); m.loop_triangles.foreach_get('loops', l); u = np.empty(len(m.loops)*2, np.float32); m.uv_layers.active.data.foreach_get('uv', u); uv = u.reshape(-1, 2)[l].reshape(-1, 3, 2).astype(float)
    return Y(v.reshape(-1, 3).astype(float)), f.reshape(-1, 3), uv
def act(o):
    bpy.context.view_layer.update()
    for x in bpy.context.view_layer.objects:
        if x: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
def unwrap(o, cls):
    """คลี่ผ้าโดยตัดตะเข็บตรงรอยต่อของ cls (เลขกลุ่มต่อหน้า)"""
    m = o.data; E = {}
    for p in m.polygons:
        for k in p.edge_keys: E.setdefault(k, []).append(cls[p.index])
    for e in m.edges: c = E.get(tuple(sorted(e.vertices)), [0]); e.use_seam = len(set(c)) > 1
    if not m.uv_layers: m.uv_layers.new(name='UV')
    act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
def cloth(o, col, pin, frames=40, grow=.08, thick=.004, stiff=8, bend=.15, self_col=True):
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames
    for c in col:
        if 'Collision' not in c.modifiers: act(c); bpy.ops.object.modifier_add(type='COLLISION'); c.collision.thickness_outer = .003; c.collision.cloth_friction = 12
    g = o.vertex_groups.new(name='pin')
    for i, w in enumerate(pin):
        if w > 0: g.add([i], float(w), 'REPLACE')
    act(o); bpy.ops.object.modifier_add(type='CLOTH'); M = o.modifiers[-1]; s = M.settings; s.quality = 7; s.mass = .25; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff*.5; s.bending_stiffness = bend; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1; s.shrink_min = -grow; s.air_damping = 2
    c = M.collision_settings; c.collision_quality = 3; c.distance_min = thick; c.use_self_collision = self_col; c.self_distance_min = .003; M.point_cache.frame_start = 1; M.point_cache.frame_end = frames
    for f in range(1, frames+1): sc.frame_set(f); bpy.context.view_layer.update()
    return get(o, True)
def subdiv(v, f, uv, lv=1):
    o = mesh('sd', v, f, uv); m = o.modifiers.new('s', 'SUBSURF'); m.levels = lv; r = get(o, True); bpy.data.objects.remove(o); return r
def decimate(v, f, uv, tris, keep=None):
    if len(f) <= tris: return v, f, uv
    o = mesh('dc', v, f, uv); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris/len(f)
    if keep is not None:
        g = o.vertex_groups.new(name='k'); [g.add([i], float(1-.8*w), 'REPLACE') for i, w in enumerate(keep)]; m.vertex_group = 'k'; m.vertex_group_factor = .6
    r = get(o, True); bpy.data.objects.remove(o); return r
def ao_bake(v, f, uv, size, samples=48, dist=.35, out='/tmp/ao.png'):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = dist
    o = mesh('ao', v, f, uv); im = bpy.data.images.new('ao', size, size, float_buffer=True); mt = bpy.data.materials.new('ao'); mt.use_nodes = True; n = mt.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; mt.node_tree.nodes.active = n; o.data.materials.append(mt); act(o)
    sc.render.bake.margin = 6; bpy.ops.object.bake(type='AO', use_clear=True); a = np.empty(size*size*4, np.float32); im.pixels.foreach_get(a); bpy.data.objects.remove(o); return a.reshape(size, size, 4)[..., 0]  # แถวแรก = v 0
def preview(items, path, cam=(1.6, 1.3, 2.6), look=(0, .85, 0), fov=32, size=(700, 900), samples=24):
    """items: [(v,f,rgb)]"""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; obs = []
    for i, (v, f, c) in enumerate(items):
        o = mesh('pv', v, f); mt = bpy.data.materials.new('p'); mt.use_nodes = True; b = [n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .7; o.data.materials.append(mt); obs.append(o)
    L = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); L.data.energy = 3; L.data.angle = .1; L.rotation_euler = (.8, -.5, .3); sc.collection.objects.link(L); obs.append(L)
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND']; 
    if bg: bg[0].inputs[0].default_value = (.5, .55, .6, 1); bg[0].inputs[1].default_value = .6
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); obs.append(c); p = Z(np.array([cam, look], float)); from mathutils import Vector; c.location = p[0]; c.rotation_euler = (Vector(p[1])-Vector(p[0])).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = math.radians(fov); sc.camera = c
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    for o in obs: bpy.data.objects.remove(o)
