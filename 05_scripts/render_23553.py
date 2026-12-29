"""render_23553.py — 5 张静帧 + 40 帧跑循环序列

用法：
  blender.exe -b 23553_athlete_expert.blend --python render_23553.py -- stills
  blender.exe -b 23553_athlete_expert.blend --python render_23553.py -- anim
"""
import bpy
import bmesh
import os
import sys
import math
from mathutils import Vector, Matrix

WIN_ROOT = r"C:\Users\Administrator\gt23553"
OUT_DIR = os.path.join(WIN_ROOT, "renders")
FRAMES_DIR = os.path.join(WIN_ROOT, "frames")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)

MODE = "stills"
if "--" in sys.argv:
    rest = sys.argv[sys.argv.index("--") + 1:]
    if rest:
        MODE = rest[0]

scene = bpy.context.scene
cam = bpy.data.objects["Athlete23553_Camera"]
arm = bpy.data.objects["Athlete23553_Armature"]
tgt = bpy.data.objects["Athlete23553_CamTarget"]

scene.render.engine = 'BLENDER_EEVEE'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.film_transparent = False
try:
    scene.eevee.taa_render_samples = 24
except Exception as e:
    print("eevee samples warn:", e, flush=True)
try:
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
except Exception as e:
    print("view transform warn:", e, flush=True)

cam.data.lens = 40.0


def shoot(path, loc, frame, res=(960, 540)):
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.frame_set(frame)
    cam.location = loc
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path, os.path.getsize(path) if os.path.exists(path) else -1, flush=True)


def rest_pose(on):
    if on:
        arm.animation_data.action = None
        for pb in arm.pose.bones:
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (0.0, 0.0, 0.0)
            pb.location = (0.0, 0.0, 0.0)
        scene.frame_set(1)
    else:
        act = bpy.data.actions["RunCycle_23553"]
        arm.animation_data.action = act
        try:
            if getattr(arm.animation_data, "action_slot", None) is None and len(act.slots):
                arm.animation_data.action_slot = act.slots[0]
        except Exception as e:
            print("slot warn:", e, flush=True)


if MODE == "stills":
    # ---- 01 front / 02 side（静立姿）----
    gtl = bpy.data.objects["Athlete23553_GNTail"]
    gtl.hide_render = True          # 01/02/03/04 不显示拖尾（只在 05 展示 GN 输出）
    rest_pose(True)
    bpy.context.view_layer.update()
    shoot(os.path.join(OUT_DIR, "01_front.png"), (0.0, -4.75, 1.10), 1)
    shoot(os.path.join(OUT_DIR, "02_side.png"), (4.75, 0.0, 1.10), 1)

    # ---- 03 跑姿（恢复动画，取第 6 帧）----
    rest_pose(False)
    scene.frame_set(6)
    bpy.context.view_layer.update()
    pb = arm.pose.bones["thigh.L"]
    print("POSE_CHECK frame6 thigh.L euler=", tuple(round(v, 3) for v in pb.rotation_euler), flush=True)
    shoot(os.path.join(OUT_DIR, "03_runpose.png"), (-2.95, -3.55, 1.70), 6)

    # ---- 04 Rig 骨架可见（骨架体块 + 半透明身体）----
    scene.frame_set(20)
    bpy.context.view_layer.update()
    ghost = bpy.data.materials.new("GhostBody")
    ghost.use_nodes = True
    gb = ghost.node_tree.nodes["Principled BSDF"]
    gb.inputs["Base Color"].default_value = (0.55, 0.62, 0.72, 1.0)
    gb.inputs["Roughness"].default_value = 0.35
    gb.inputs["Alpha"].default_value = 0.20
    try:
        ghost.surface_render_method = 'BLENDED'
    except Exception:
        try:
            ghost.blend_method = 'BLEND'
        except Exception:
            pass
    orig_mats = {}
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name not in ("Athlete23553_Stage",):
            orig_mats[o.name] = [m for m in o.data.materials]
            for i in range(len(o.data.materials)):
                o.data.materials[i] = ghost
    bpy.data.objects["Athlete23553_GNTail"].hide_render = True

    # 骨架体块
    viz_me = bpy.data.meshes.new("RigVizMesh")
    bm = bmesh.new()
    for pb in arm.pose.bones:
        h = pb.head.copy()
        t = pb.tail.copy()
        d = t - h
        L = d.length
        if L < 1e-4:
            continue
        q = d.to_track_quat('Z', 'Y')
        M = Matrix.Translation((h + t) * 0.5) @ q.to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8,
                              radius1=0.018, radius2=0.004, depth=L, matrix=M)
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.024,
                                  matrix=Matrix.Translation(h))
    bm.to_mesh(viz_me)
    bm.free()
    viz = bpy.data.objects.new("RigViz", viz_me)
    scene.collection.objects.link(viz)
    rm = bpy.data.materials.new("RigVizMat")
    rm.use_nodes = True
    rb = rm.node_tree.nodes["Principled BSDF"]
    rb.inputs["Base Color"].default_value = (1.0, 0.45, 0.05, 1.0)
    if "Emission Color" in rb.inputs:
        rb.inputs["Emission Color"].default_value = (1.0, 0.42, 0.05, 1.0)
        rb.inputs["Emission Strength"].default_value = 2.2
    viz_me.materials.append(rm)
    print("RIGVIZ bones=%d" % len(arm.pose.bones), flush=True)
    shoot(os.path.join(OUT_DIR, "04_rig.png"), (-1.72, -4.20, 1.35), 20)

    # ---- 05 GN 拖尾（前侧 3/4 视角；先恢复原材质，ghost 不能留在 05）----
    for n, mats in orig_mats.items():
        o = bpy.data.objects[n]
        for i, m in enumerate(mats):
            o.data.materials[i] = m
    bpy.data.objects["Athlete23553_GNTail"].hide_render = False
    viz.hide_render = True
    shoot(os.path.join(OUT_DIR, "05_gn_trail.png"), (-3.05, -2.55, 1.90), 6)

elif MODE == "anim":
    scene.render.resolution_x = 640
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    cam.location = (0.45, -4.45, 1.30)
    bpy.data.objects["Athlete23553_GNTail"].hide_render = True   # 跑循环干赛片：不带速度线（GN 见 05_gn_trail.png）
    for f in range(1, 41):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(FRAMES_DIR, "f_%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        if f % 10 == 0:
            print("ANIM_FRAME", f, os.path.getsize(scene.render.filepath), flush=True)
    print("ANIM_DONE", len(os.listdir(FRAMES_DIR)), flush=True)

print("RENDER_SCRIPT_DONE", MODE, flush=True)
