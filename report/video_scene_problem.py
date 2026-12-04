# Blender 4.5 — 15 s concept clip for the CAE "problem definition" slide.
# run: blender -b -P scene_problem.py -- <out_dir> <res_pct> [frame_list|all]
#   frame_list example: 60,200,300,420   (test stills)   |  all  (full animation frames)
import bpy, bmesh, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(__file__), "frames")
PCT = int(argv[1]) if len(argv) > 1 else 50
FRAMES = argv[2] if len(argv) > 2 else "60,200,300,420"
os.makedirs(OUT, exist_ok=True)

FPS, F_END = 30, 450
# timeline (frames)
HEAT_START, HEAT_FULL = 130, 215      # motor glows
GROW_START, GROW_END = 250, 330       # fins grow, motor cools
WOB_START = 350                       # tall thin fins wobble

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, F_END
sc.render.fps = FPS


# ---------------------------------------------------------------- helpers
def mat(name, color, metal=0.0, rough=0.5, alpha=1.0, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = "BLENDED"
        except Exception: m.blend_method = "BLEND"
    return m


def box(name, size, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o


def cyl(name, r, h, loc, m, parent=None, verts=48, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc
    sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def key_val(sock, frame, val):
    sock.default_value = val
    sock.keyframe_insert("default_value", frame=frame)


# ---------------------------------------------------------------- world, light
world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.20, 0.24, 0.30, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
bpy.ops.object.light_add(type="SUN", location=(2, -2, 4)); sun = bpy.context.object
sun.data.energy = 3.5; sun.rotation_euler = (math.radians(40), math.radians(10), math.radians(35))
bpy.ops.object.light_add(type="AREA", location=(-1.5, -1.0, 1.2)); fill = bpy.context.object
fill.data.energy = 120; fill.data.size = 2.0
fill.rotation_euler = (math.radians(60), 0, math.radians(-50))

ground = mat("ground", (0.16, 0.19, 0.15), rough=0.9)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -3.0)); bpy.context.object.data.materials.append(ground)

# ---------------------------------------------------------------- drone
M_BODY = mat("body", (0.12, 0.13, 0.15), metal=0.2, rough=0.4)
M_ARM = mat("arm", (0.20, 0.21, 0.24), metal=0.3, rough=0.35)
M_BOX = mat("cardboard", (0.55, 0.38, 0.20), rough=0.8)
M_STRAP = mat("strap", (0.08, 0.08, 0.08), rough=0.6)
M_PROP = mat("propdisc", (0.05, 0.05, 0.06), alpha=0.18, rough=0.3)
M_BLADE = mat("blade", (0.06, 0.06, 0.07), rough=0.3)
M_HOUSE = mat("housing", (0.10, 0.10, 0.11), metal=0.6, rough=0.35, emit=(1.0, 0.22, 0.03), emit_str=0.0)
M_SHAFT = mat("shaft", (0.75, 0.75, 0.78), metal=1.0, rough=0.2)

drone = empty("drone")
box("body", (0.34, 0.34, 0.10), (0, 0, 0), M_BODY, drone)
box("canopy", (0.22, 0.22, 0.05), (0, 0, 0.07), M_ARM, drone)
ARM = 0.62
motors = []
for k, ang in enumerate((45, 135, 225, 315)):
    a = math.radians(ang)
    tip = Vector((ARM * math.cos(a), ARM * math.sin(a), 0))
    box(f"arm{k}", (ARM, 0.035, 0.035), tip / 2, M_ARM, drone, rot=(0, 0, a))
    mot = empty(f"motor{k}", tip + Vector((0, 0, 0.035)), drone)
    motors.append(mot)
# landing legs
for sx in (-1, 1):
    box(f"leg{sx}", (0.02, 0.36, 0.02), (0.13 * sx, 0, -0.16), M_ARM, drone)
    box(f"legv{sx}a", (0.02, 0.02, 0.12), (0.13 * sx, 0.12, -0.10), M_ARM, drone)
    box(f"legv{sx}b", (0.02, 0.02, 0.12), (0.13 * sx, -0.12, -0.10), M_ARM, drone)
# payload (hangs below)
pay = box("payload", (0.40, 0.32, 0.30), (0, 0, -0.42), M_BOX, drone)
for sx in (-1, 1):
    box(f"strap{sx}", (0.012, 0.012, 0.22), (0.12 * sx, 0, -0.17), M_STRAP, drone)
bpy.ops.object.text_add(location=(0, -0.161, -0.42), rotation=(math.radians(90), 0, 0))
t = bpy.context.object; t.data.body = "25 kgf"; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
t.data.size = 0.085; t.data.extrude = 0.001; t.parent = drone
t.data.materials.append(mat("ink", (0.03, 0.03, 0.03), rough=0.7))

# ---------------------------------------------------------------- motor + fins (motor 3 = hero, front-right)
R_HOUSE, L_HOUSE = 0.0275, 0.0605
FIN_H0, FIN_T = 0.012, 0.0016
N_FIN = 24
hero = motors[3]
fins = []


def fin_mesh(name):
    me = bpy.data.meshes.new(name)
    v = [(x, y, z) for x in (0, 1.0) for y in (-FIN_T / 2, FIN_T / 2) for z in (-L_HOUSE / 2, L_HOUSE / 2)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(v, [], f); me.update()
    return me


for k, mot in enumerate(motors):
    cyl(f"house{k}", R_HOUSE, L_HOUSE, (0, 0, L_HOUSE / 2), M_HOUSE, mot)
    cyl(f"shaft{k}", 0.005, 0.03, (0, 0, L_HOUSE + 0.012), M_SHAFT, mot, verts=16)
    rot = empty(f"rotor{k}", (0, 0, L_HOUSE + 0.025), mot)
    cyl(f"disc{k}", 0.28, 0.002, (0, 0, 0), M_PROP, rot, verts=64)
    for s in (0, 1):
        box(f"blade{k}{s}", (0.27, 0.035, 0.006), (0.135 * (1 if s else -1), 0, 0.002), M_BLADE, rot)
    rot.rotation_euler = (0, 0, 0); rot.keyframe_insert("rotation_euler", frame=1)
    rot.rotation_euler = (0, 0, math.radians(37 * F_END + 13 * k)); rot.keyframe_insert("rotation_euler", frame=F_END)
    for fc in rot.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    for j in range(N_FIN):
        a = 2 * math.pi * j / N_FIN
        o = bpy.data.objects.new(f"fin{k}_{j}", fin_mesh(f"finmesh{k}_{j}"))
        sc.collection.objects.link(o); o.parent = mot
        o.data.materials.append(M_HOUSE)
        o.location = (R_HOUSE * 0.98 * math.cos(a), R_HOUSE * 0.98 * math.sin(a), L_HOUSE / 2)
        o.rotation_euler = (0, 0, a)
        o.scale = (FIN_H0, 1, 1)
        if k == 3: fins.append((o, a, j))

# heat: housing glows then cools (shared material -> all motors, hero is the one we see)
bsdf = M_HOUSE.node_tree.nodes["Principled BSDF"]
for f_, base, es in ((1, (0.10, 0.10, 0.11), 0.0), (HEAT_START, (0.10, 0.10, 0.11), 0.0),
                     (HEAT_FULL, (0.80, 0.10, 0.02), 1.6), (GROW_START, (0.80, 0.10, 0.02), 1.6),
                     (GROW_END, (0.10, 0.22, 0.55), 0.0), (F_END, (0.10, 0.22, 0.55), 0.0)):
    key_val(bsdf.inputs["Base Color"], f_, (*base, 1))
    key_val(bsdf.inputs["Emission Strength"], f_, es)

# fin growth on all motors: 12 mm -> 36 mm, thinner look kept (FIN_T fixed)
for k in range(4):
    for j in range(N_FIN):
        o = bpy.data.objects[f"fin{k}_{j}"]
        o.scale = (FIN_H0, 1, 1); o.keyframe_insert("scale", frame=GROW_START)
        o.scale = (FIN_H0 * 3.0, 1, 1); o.keyframe_insert("scale", frame=GROW_END)

# wobble (exaggerated bending of tall thin fins about the root, tip moves circumferentially)
for o, a, j in fins:
    for f_ in range(WOB_START - 1, F_END + 1):
        ramp = min(1.0, max(0.0, (f_ - WOB_START) / 25.0))
        amp = math.radians(14) * ramp
        o.rotation_euler = (0, 0, a + amp * math.sin(f_ * 0.9 + 0.35 * j))
        o.keyframe_insert("rotation_euler", frame=f_)

# hover bob of the whole drone
for f_ in range(1, F_END + 1, 6):
    drone.location = (0, 0, 0.025 * math.sin(f_ / FPS * 2 * math.pi * 0.45))
    drone.keyframe_insert("location", frame=f_)

# ---------------------------------------------------------------- camera
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 40
tgt = empty("cam_target")
con = cam.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
hero_world = Vector((ARM * math.cos(math.radians(315)), ARM * math.sin(math.radians(315)), 0.035 + L_HOUSE / 2))
shots = [  # frame, cam location, target location, lens
    (1, (2.3, -2.6, 1.15), (0, 0, -0.15), 40),
    (105, (1.9, -2.2, 0.85), (0.05, -0.05, -0.12), 40),
    (165, hero_world + Vector((0.36, -0.42, -0.02)), hero_world + Vector((-0.01, 0.01, -0.005)), 50),
    (WOB_START - 10, hero_world + Vector((0.36, -0.42, 0.02)), hero_world + Vector((-0.01, 0.01, -0.005)), 50),
    (F_END, hero_world + Vector((0.22, -0.28, 0.12)), hero_world + Vector((-0.01, 0.01, -0.01)), 50),
]
for f_, cl, tl, lens in shots:
    cam.location = cl; cam.keyframe_insert("location", frame=f_)
    tgt.location = tl; tgt.keyframe_insert("location", frame=f_)
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f_)

# ---------------------------------------------------------------- render settings
r = sc.render
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: r.engine = eng; break
    except Exception: pass
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, PCT
r.image_settings.file_format = "PNG"
try: sc.eevee.taa_render_samples = 32
except Exception: pass
try: sc.view_settings.view_transform = "Standard"
except Exception: pass
r.use_motion_blur = False

# bloom via compositor glare (glow of the hot housing)
sc.use_nodes = True
nt = sc.node_tree; nt.nodes.clear()
rl = nt.nodes.new("CompositorNodeRLayers"); comp = nt.nodes.new("CompositorNodeComposite")
gl = nt.nodes.new("CompositorNodeGlare")
try: gl.glare_type = "BLOOM"
except Exception: gl.glare_type = "FOG_GLOW"
for attr, val in (("threshold", 1.0), ("size", 6), ("quality", "MEDIUM")):
    try: setattr(gl, attr, val)
    except Exception:
        try: gl.inputs[attr.capitalize()].default_value = val
        except Exception: pass
nt.links.new(rl.outputs["Image"], gl.inputs[0]); nt.links.new(gl.outputs[0], comp.inputs["Image"])

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(OUT.rstrip("/\\")) or ".", "scene_problem.blend"))

if FRAMES == "all":
    r.filepath = os.path.join(OUT, "f_")
    bpy.ops.render.render(animation=True)
else:
    for f_ in [int(x) for x in FRAMES.split(",")]:
        sc.frame_set(f_)
        r.filepath = os.path.join(OUT, f"test_{f_:03d}.png")
        bpy.ops.render.render(write_still=True)
print("DONE", r.engine)
