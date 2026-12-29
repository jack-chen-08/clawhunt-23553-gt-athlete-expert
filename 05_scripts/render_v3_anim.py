"""render_v3_anim.py — 用 v3（MPFB + AI 贴图）资产重出跑循环序列帧

v3 blend 没有相机/灯光（渲染件由 render_ab.py 临时注入），本脚本照 render_ab.py 的
布光与相机方案注入后，渲 640x480 的 1..32 帧（Human.rigAction 一整个循环）到
frames_v3/f_0001.png ...

用法:
  blender.exe -b 23553_athlete_expert_tex_v3.blend --python render_v3_anim.py -- <outdir>
"""
import bpy
import math
import os
import sys

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTDIR = argv[0] if argv else r"C:\Users\Administrator\gt23553\frames_v3"
os.makedirs(OUTDIR, exist_ok=True)

sc = bpy.context.scene

# ---------- render settings ----------
try:
    sc.render.engine = "BLENDER_EEVEE"
except Exception:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
sc.render.film_transparent = False
try:
    sc.eevee.taa_render_samples = 32
except Exception:
    pass
try:
    sc.eevee.use_raytracing = True
    sc.eevee.ray_tracing_options.use_denoise = True
except Exception:
    pass
sc.render.fps = 24
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"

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

_eye = bpy.data.lights.new("GT_EyeLight", "POINT")
_eye.energy = 7.0
_eye.shadow_soft_size = 0.004
_eye.use_shadow = False
_eye_tint = bpy.data.objects.new("GT_EyeLight", _eye)
_eye_tint.location = (0.14, -1.05, 1.52)
sc.collection.objects.link(_eye_tint)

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
cam_data.lens = 50
cam = bpy.data.objects.new("GT_Cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = (0.35, -4.60, 1.15)
con = cam.constraints.new("TRACK_TO")
con.target = target
con.track_axis = "TRACK_NEGATIVE_Z"
con.up_axis = "UP_Y"

sc.render.resolution_x, sc.render.resolution_y = 640, 480
sc.render.resolution_percentage = 100

for f in range(1, 33):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUTDIR, "f_%04d.png" % f)
    bpy.ops.render.render(write_still=True)
    print("ANIM_FRAME", f, os.path.getsize(sc.render.filepath), flush=True)

print("ANIM_DONE", len([f for f in os.listdir(OUTDIR) if f.startswith("f_")]), flush=True)
