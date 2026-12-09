# Generic RTX-style graphics cards on a display shelf, built from primitives (no logos, no downloads).
import bpy, math, os
OUT = r"C:\aiorbust-motion\previs\rtx-gpus"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.frame_start, sc.frame_end = 1, 144
sc.render.fps = 24
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'

def mat(name, col, metal=0.0, rough=0.5, emit=None, strength=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m

SHROUD = mat("shroud", (0.03, 0.03, 0.035), 0.7, 0.3)
ALU    = mat("alu", (0.55, 0.56, 0.58), 1.0, 0.25)
FINS   = mat("fins", (0.3, 0.3, 0.32), 1.0, 0.4)
PCB    = mat("pcb", (0.02, 0.08, 0.03), 0.0, 0.6)
GOLD   = mat("gold", (0.9, 0.65, 0.2), 1.0, 0.3)
BLADE  = mat("blade", (0.03, 0.03, 0.03), 0.0, 0.5)
GREEN  = mat("rgb", (0.1, 1, 0.2), 0, 0.5, (0.3, 1.0, 0.2), 12)
FLOOR  = mat("floor", (0.01, 0.01, 0.012), 0.0, 0.15)
SHELF  = mat("shelf", (0.08, 0.08, 0.09), 0.3, 0.3)

def box(name, size, loc, m, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    bev = o.modifiers.new("bev", 'BEVEL'); bev.width = min(size) * 0.15; bev.segments = 3
    o.data.materials.append(m)
    return o

def fan(loc, r, parent, spin):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.06, location=loc, rotation=(math.pi/2, 0, 0))
    bpy.context.object.data.materials.append(ALU)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r * 0.28, depth=0.014, location=(0, 0, 0), rotation=(math.pi/2, 0, 0))
    hub = bpy.context.object; hub.data.materials.append(SHROUD)
    bpy.ops.object.transform_apply(rotation=True)
    for i in range(9):
        a = i * 2 * math.pi / 9
        bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(a) * r * 0.6, -0.002, math.sin(a) * r * 0.6))
        bl = bpy.context.object; bl.scale = (r * 0.62, 0.003, r * 0.2)
        bl.rotation_euler = (0, -a, 0.0); bl.data.materials.append(BLADE); bl.parent = hub
    hub.location = (loc[0], loc[1] - 0.004, loc[2])
    hub.keyframe_insert("rotation_euler", frame=1)
    hub.rotation_euler[1] += spin
    hub.keyframe_insert("rotation_euler", frame=144)

def gpu(x, y, z, L=0.33, H=0.14, T=0.07, fans=3, tilt=0):
    root = None
    box("pcb", (L, 0.002, H * 0.9), (x, y + T * 0.45, z), PCB, root)
    box("fins", (L * 0.96, T * 0.55, H * 0.82), (x, y + T * 0.1, z), FINS, root)
    box("shroud", (L, 0.012, H), (x, y - T * 0.25, z), SHROUD, root)
    box("backplate", (L, 0.004, H), (x, y + T * 0.5, z), ALU, root)
    box("rgb", (L * 0.7, T * 0.5, 0.004), (x, y, z + H / 2 + 0.002), GREEN, root)
    box("bracket", (0.004, T * 1.1, H * 1.15), (x - L / 2 - 0.004, y, z + 0.005), ALU, root)
    box("pcie", (L * 0.4, 0.002, 0.012), (x - L * 0.1, y + T * 0.45, z - H / 2 - 0.005), GOLD, root)
    r = min(H * 0.42, L / (fans * 2.2))
    for i in range(fans):
        fx = x - L / 2 + L * (i + 0.5) / fans
        fan((fx, y - T * 0.25 - 0.008, z), r, root, (8 + i) * 2 * math.pi)
    return root

# floor, back wall, shelf with three cards stood upright, one hero card in front
box("floor", (6, 6, 0.02), (0, 0, -0.01), FLOOR)
box("wall", (6, 0.05, 3), (0, 1.0, 1.5), FLOOR)
box("plinth", (1.4, 0.5, 0.06), (0, 0.15, 0.03), SHELF)
for i, x in enumerate((-0.42, 0, 0.42)):
    gpu(x, 0.25, 0.06 + 0.075, fans=3 if i != 1 else 2)
hero = gpu(0, -0.25, 0.06 + 0.09, L=0.36, H=0.15, T=0.08)

# lights: soft key, green rim, warm fill
def light(kind, loc, energy, col, size=1.0, rot=(0, 0, 0)):
    d = bpy.data.lights.new(kind, kind); d.energy = energy; d.color = col
    if kind == 'AREA': d.size = size
    o = bpy.data.objects.new(kind, d); o.location = loc; o.rotation_euler = rot
    bpy.context.collection.objects.link(o)
light('AREA', (0.8, -1.4, 1.4), 70, (1, 1, 1), 1.5, (math.radians(55), 0, math.radians(30)))
light('AREA', (-1.0, 0.7, 0.8), 120, (0.3, 1, 0.4), 1.0, (math.radians(-70), 0, math.radians(-130)))
light('AREA', (0, -1.5, 0.3), 15, (1, 0.8, 0.6), 2.0, (math.radians(85), 0, 0))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.005, 0.005, 0.008, 1)

# camera: slow push-in and arc across the hero card
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam)
cam.data.lens = 35; sc.camera = cam
tgt = bpy.data.objects.new("target", None); tgt.location = (0, 0, 0.15); bpy.context.collection.objects.link(tgt)
c = cam.constraints.new('TRACK_TO'); c.target = tgt
for f, loc in ((1, (-1.1, -1.5, 0.7)), (72, (0, -1.25, 0.45)), (144, (0.8, -0.75, 0.3))):
    cam.location = loc; cam.keyframe_insert("location", frame=f)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "rtx-gpus.blend"))
for f in (1, 72, 144):
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"still-{f:03d}.png")
    bpy.ops.render.render(write_still=True)
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.filepath = os.path.join(OUT, "frames", "f")
bpy.ops.render.render(animation=True)
print("DONE")
