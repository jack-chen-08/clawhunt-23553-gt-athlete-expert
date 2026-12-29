import bpy, math, sys, os

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND = argv[0]
OUTDIR = argv[1]
MODE = argv[2] if len(argv) > 2 else "stills"
FR = int(argv[3]) if len(argv) > 3 else 5

bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene

# ---------- render settings ----------
try:
    sc.render.engine = "BLENDER_EEVEE"
except Exception:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
import os as _os
if _os.environ.get("GT_CYCLES") == "1":
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.cycles.device = "CPU"
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
sc.render.film_transparent = False
try:
    sc.eevee.taa_render_samples = 48
except Exception:
    pass
try:
    sc.eevee.use_raytracing = True
    sc.eevee.ray_tracing_options.use_denoise = True
except Exception:
    pass

world = bpy.data.worlds.new("GT_World")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.62, 0.65, 0.68, 1)
bg.inputs[1].default_value = 0.24
sc.world = world


def area(name, loc, energy, size, rot):
    l = bpy.data.lights.new(name, "AREA")
    l.energy = energy
    l.size = size
    o = bpy.data.objects.new(name, l)
    o.location = loc
    o.rotation_euler = tuple(math.radians(v) for v in rot)
    sc.collection.objects.link(o)
    return o


area("GT_Key", (2.0, -2.4, 2.4), 210, 1.6, (58, 0, 38))
area("GT_Fill", (-2.4, -1.8, 1.5), 45, 2.4, (72, 0, -52))
area("GT_Rim", (-1.2, 2.4, 2.2), 320, 1.2, (118, 0, -155))

_sun = bpy.data.lights.new("GT_Sun", "SUN")
_sun.energy = 3.4
_sun.angle = math.radians(3.5)
_so = bpy.data.objects.new("GT_Sun", _sun)
_so.rotation_euler = (math.radians(50), 0, math.radians(-70))
sc.collection.objects.link(_so)

_s2 = bpy.data.lights.new("GT_Sun2", "SUN")
_s2.energy = 3.0
_s2.angle = math.radians(2.0)
_s2o = bpy.data.objects.new("GT_Sun2", _s2)
_s2o.rotation_euler = (math.radians(12), 0, math.radians(-8))
sc.collection.objects.link(_s2o)

# --- eye light: small point light in front of the eyes -> corneal catchlight ---
_eye = bpy.data.lights.new("GT_EyeLight", "POINT")
_eye.energy = 7.0
_eye.shadow_soft_size = 0.004
_eye.use_shadow = False
_eye_tint = bpy.data.objects.new("GT_EyeLight", _eye)
_eye_tint.location = (0.14, -1.05, 1.52)
sc.collection.objects.link(_eye_tint)

# ground
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = "GT_Ground"
gm = bpy.data.materials.new("GT_GroundMat")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.29, 0.31, 1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.7
ground.data.materials.append(gm)

target = bpy.data.objects.new("GT_Target", None)
target.location = (0, 0, 0.92)
sc.collection.objects.link(target)

cam_data = bpy.data.cameras.new("GT_Cam")
cam_data.lens = 62
cam = bpy.data.objects.new("GT_Cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
con = cam.constraints.new("TRACK_TO")
con.target = target
con.track_axis = "TRACK_NEGATIVE_Z"
con.up_axis = "UP_Y"



# ---------- soft contact shadow blob under the support foot ----------
def add_blob():
    dg = bpy.context.evaluated_depsgraph_get()
    sh = bpy.data.objects.get("Athlete23553_Shoes")
    if sh is None:
        return
    ev = sh.evaluated_get(dg); me = ev.to_mesh(); mw = ev.matrix_world
    pts = [mw @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    low = min(p.z for p in pts)
    near = [p for p in pts if p.z < low + 0.03]
    cx = sum(p.x for p in near) / len(near)
    cy = sum(p.y for p in near) / len(near)
    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(cx, cy, 0.0015))
    o = bpy.context.active_object
    o.name = "GT_Blob"
    o.scale = (0.34, 0.26, 1)
    m = bpy.data.materials.new("GT_BlobMat")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.02, 0.02, 0.025, 1)
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.55, 0.55, 0.55, 1)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1)
    nt.links.new(tc.outputs["Object"], grad.inputs[0])
    nt.links.new(grad.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    m.blend_method = "BLEND"
    o.data.materials.append(m)


def shot(angle_deg, dist, z, frame, path, res=(900, 1200), tz=None, ctr=None):
    a = math.radians(angle_deg)
    cx, cy, cz = ctr if ctr else (0.0, 0.0, 0.92 if tz is None else tz)
    cam.location = (cx + math.sin(a) * dist, cy - math.cos(a) * dist, z)
    target.location = (cx, cy, cz)
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    old = bpy.data.objects.get("GT_Blob")
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("SHOT", path, os.path.getsize(path), flush=True)


if MODE == "stills":
    shot(0, 4.4, 0.95, FR, os.path.join(OUTDIR, "01_front.png"))
    shot(38, 4.4, 0.95, FR, os.path.join(OUTDIR, "02_three_quarter.png"))
    shot(90, 4.4, 0.95, FR, os.path.join(OUTDIR, "03_side.png"))
    shot(180, 4.4, 0.95, FR, os.path.join(OUTDIR, "04_back.png"))
    dg = bpy.context.evaluated_depsgraph_get()
    _ey = bpy.data.objects["Athlete23553_Eyes"].evaluated_get(dg)
    _me = _ey.to_mesh()
    _zs = [(_ey.matrix_world @ v.co).z for v in _me.vertices]
    _ys = [(_ey.matrix_world @ v.co).y for v in _me.vertices]
    _xs = [(_ey.matrix_world @ v.co).x for v in _me.vertices]
    _ey.to_mesh_clear()
    hc = ((min(_xs) + max(_xs)) / 2, (min(_ys) + max(_ys)) / 2, (min(_zs) + max(_zs)) / 2)
    print("HEADCENTER", hc, flush=True)
    shot(14, 0.46, hc[2] + 0.045, FR, os.path.join(OUTDIR, "05_head_closeup.png"), res=(900, 900), ctr=(hc[0], hc[1], hc[2] + 0.01))
    shot(38, 4.4, 0.95, FR + 12, os.path.join(OUTDIR, "06_run_pose.png"))

elif MODE == "anim":
    sc.render.resolution_x, sc.render.resolution_y = 720, 540
    sc.frame_start, sc.frame_end = 1, 32
    sc.render.fps = 24
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = os.path.join(OUTDIR, "f_")
    bpy.ops.render.render(animation=True)
    print("ANIM_DONE", len([f for f in os.listdir(OUTDIR) if f.startswith("f_")]), flush=True)
