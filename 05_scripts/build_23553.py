"""build_23553.py — 建 GT 工程 23553_athlete_expert.blend（运动员角色·专家级）

跑法（WSL 侧）：
  /mnt/c/Blender/5.0/blender.exe -b --factory-startup \
      --python "$(wslpath -w ~/work/gt/won/23553/scripts/build_23553.py)"

全脚本用 data API + bmesh 建模，路径一律 Windows 形式（C:\\Users\\Administrator\\gt23553\\...）。
产物：C:\\Users\\Administrator\\gt23553\\23553_athlete_expert.blend
"""
import bpy
import bmesh
import json
import math
import os
from mathutils import Vector, Matrix, Euler

WIN_ROOT = r"C:\Users\Administrator\gt23553"
os.makedirs(WIN_ROOT, exist_ok=True)
OUT_BLEND = os.path.join(WIN_ROOT, "23553_athlete_expert.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "GT_23553_Athlete"
P = "Athlete23553_"

# ----------------------------------------------------------------------------
# 1) 材质
# ----------------------------------------------------------------------------
def principled(name, color, rough=0.5, metallic=0.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    if "Subsurface Weight" in b.inputs:
        b.inputs["Subsurface Weight"].default_value = sss
    return m


def add_noise_color(m, c1, c2, scale=6.0, detail=4.0, lo=0.35, hi=0.68):
    """Noise -> ColorRamp -> Base Color（程序化纹理）"""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-820, 0)
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.location = (-620, 0)
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = detail
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-420, 0)
    ramp.color_ramp.elements[0].position = lo
    ramp.color_ramp.elements[0].color = (c1[0], c1[1], c1[2], 1.0)
    ramp.color_ramp.elements[1].position = hi
    ramp.color_ramp.elements[1].color = (c2[0], c2[1], c2[2], 1.0)
    nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Factor"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return tex, ramp


def add_bump(m, source_socket, strength=0.35, distance=0.02):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (-260, -260)
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    nt.links.new(source_socket, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return bump


M_SKIN = principled(P + "Mat_Skin", (0.70, 0.50, 0.38), rough=0.42, sss=0.18)
_n, _r = add_noise_color(M_SKIN, (0.62, 0.42, 0.31), (0.76, 0.56, 0.43), scale=4.0)
add_bump(M_SKIN, _n.outputs["Factor"], strength=0.12, distance=0.008)

M_HAIR = principled(P + "Mat_Hair", (0.055, 0.042, 0.033), rough=0.32)
_n, _r = add_noise_color(M_HAIR, (0.030, 0.022, 0.017), (0.085, 0.065, 0.050), scale=22.0)
add_bump(M_HAIR, _n.outputs["Factor"], strength=0.60, distance=0.010)

M_JERSEY = principled(P + "Mat_Jersey", (0.10, 0.24, 0.60), rough=0.62)
_n, _r = add_noise_color(M_JERSEY, (0.07, 0.18, 0.52), (0.17, 0.35, 0.75), scale=9.0, lo=0.30, hi=0.72)
add_bump(M_JERSEY, _n.outputs["Factor"], strength=0.45, distance=0.006)

M_SHORTS = principled(P + "Mat_Shorts", (0.065, 0.070, 0.085), rough=0.72)

M_SHOE_UP = principled(P + "Mat_ShoeUpper", (0.86, 0.87, 0.90), rough=0.42)

M_SHOE_RUB = principled(P + "Mat_ShoeRubber", (0.045, 0.045, 0.050), rough=0.85)
_v = M_SHOE_RUB.node_tree.nodes.new("ShaderNodeTexVoronoi")
_v.location = (-620, -200)
_v.inputs["Scale"].default_value = 60.0
add_bump(M_SHOE_RUB, _v.outputs["Distance"], strength=0.55, distance=0.004)

M_BIB = principled(P + "Mat_Bib", (0.93, 0.93, 0.91), rough=0.55)
M_BIB_NUM = principled(P + "Mat_BibNumber", (0.025, 0.025, 0.030), rough=0.50)
M_EYE = principled(P + "Mat_Eye", (0.018, 0.020, 0.026), rough=0.12)

M_STAGE = principled(P + "Mat_Stage", (0.17, 0.18, 0.20), rough=0.65)
_n, _r = add_noise_color(M_STAGE, (0.14, 0.15, 0.17), (0.21, 0.22, 0.25), scale=2.5, lo=0.25, hi=0.75)
add_bump(M_STAGE, _n.outputs["Factor"], strength=0.25, distance=0.02)

M_TRAIL = principled(P + "Mat_Trail", (0.02, 0.35, 0.55), rough=0.30)
_bt = M_TRAIL.node_tree.nodes["Principled BSDF"]
if "Emission Color" in _bt.inputs:
    _bt.inputs["Emission Color"].default_value = (0.10, 0.72, 1.0, 1.0)
    _bt.inputs["Emission Strength"].default_value = 3.5

# ----------------------------------------------------------------------------
# 2) bmesh 建模助手（所有坐标 = 世界坐标，对象 transform 保持 identity）
# ----------------------------------------------------------------------------
def add_sphere(bm, loc, r, scale=(1.0, 1.0, 1.0), segs=20, rings=12):
    M = Matrix.Translation(Vector(loc)) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r, matrix=M)


def add_tube(bm, p1, p2, r1, r2, segs=16, caps=True):
    p1 = Vector(p1)
    p2 = Vector(p2)
    d = p2 - p1
    L = d.length
    q = d.to_track_quat('Z', 'Y')
    M = Matrix.Translation((p1 + p2) * 0.5) @ q.to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=segs,
                          radius1=r1, radius2=r2, depth=L, matrix=M)


def add_box(bm, loc, size, rot=(0.0, 0.0, 0.0)):
    M = (Matrix.Translation(Vector(loc)) @ Euler(rot, 'XYZ').to_matrix().to_4x4()
         @ Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)


def obj_from_bm(name, bm, mats, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob


def mirror_add(bm, x_center=0.0):
    """把建好的左侧几何镜像到右侧（用 bmesh 直接生成对称副本，避免依赖 ops）"""
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    ret = bmesh.ops.duplicate(bm, geom=geom)
    dup = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
    for v in dup:
        v.co.x = 2.0 * x_center - v.co.x
    for f in [e for e in ret["geom"] if isinstance(e, bmesh.types.BMFace)]:
        f.normal_flip()


# ---- Body（躯干 + 四肢 + 手 + 颈，皮肤）----
bm = bmesh.new()
add_sphere(bm, (0, 0, 0.965), 0.178, (1.00, 0.70, 0.82))          # 骨盆
add_tube(bm, (0, 0, 0.99), (0, 0, 1.40), 0.150, 0.188, segs=24)    # 躯干主体
add_sphere(bm, (0, 0, 1.14), 0.158, (1.00, 0.70, 0.75))           # 腰
add_sphere(bm, (0, 0, 1.31), 0.196, (1.00, 0.66, 0.78))           # 胸
add_tube(bm, (0, 0, 1.40), (0, 0, 1.545), 0.066, 0.060, segs=18)  # 颈
for s in (1, -1):
    sh = (0.205 * s, 0.000, 1.395)
    el = (0.295 * s, -0.005, 1.115)
    wr = (0.335 * s, -0.030, 0.875)
    hd = (0.352 * s, -0.040, 0.755)
    add_tube(bm, sh, el, 0.070, 0.052)                            # 上臂
    add_tube(bm, el, wr, 0.052, 0.040)                            # 前臂
    add_sphere(bm, sh, 0.086, (0.98, 0.88, 0.98))                 # 肩关节（补 SUBSURF 收缩缝）
    add_sphere(bm, el, 0.062, (1.00, 0.95, 1.00))                 # 肘关节
    add_sphere(bm, wr, 0.046, (1.00, 1.00, 1.00))                 # 腕关节
    add_tube(bm, wr, hd, 0.040, 0.036)                            # 手掌连接（防悬空）
    add_sphere(bm, hd, 0.050, (0.72, 0.52, 1.18))                 # 手
    hip = (0.100 * s, 0.000, 0.935)
    kn = (0.112 * s, -0.008, 0.505)
    an = (0.112 * s, 0.005, 0.095)
    add_tube(bm, hip, kn, 0.104, 0.074, segs=18)                  # 大腿
    add_tube(bm, kn, an, 0.072, 0.045, segs=18)                   # 小腿
    add_sphere(bm, hip, 0.112, (0.96, 0.92, 0.96))                # 髋关节
    add_sphere(bm, kn, 0.084, (0.98, 0.94, 0.98))                 # 膝关节
    add_sphere(bm, an, 0.056, (0.98, 0.98, 0.90))                 # 踝关节
ob_body = obj_from_bm(P + "Body", bm, [M_SKIN])

# ---- Head ----
bm = bmesh.new()
add_sphere(bm, (0, -0.005, 1.618), 0.126, (0.94, 1.00, 1.10), segs=24, rings=16)
add_sphere(bm, (0, -0.128, 1.612), 0.021, (0.85, 1.10, 1.00), segs=12, rings=8)   # 鼻
for s in (1, -1):
    add_sphere(bm, (0.112 * s, 0.005, 1.622), 0.027, (0.55, 0.95, 1.25), segs=12, rings=8)  # 耳
add_sphere(bm, (0, -0.080, 1.545), 0.048, (1.10, 0.80, 0.60), segs=14, rings=8)   # 下颌
ob_head = obj_from_bm(P + "Head", bm, [M_SKIN])

# ---- Eyes ----
bm = bmesh.new()
for s in (1, -1):
    add_sphere(bm, (0.045 * s, -0.112, 1.648), 0.020, (0.95, 0.75, 0.95), segs=14, rings=10)
ob_eyes = obj_from_bm(P + "Eyes", bm, [M_EYE])

# ---- Hair ----
bm = bmesh.new()
add_sphere(bm, (0, 0.024, 1.672), 0.134, (1.00, 1.00, 0.74), segs=24, rings=14)
add_sphere(bm, (0, 0.060, 1.600), 0.088, (1.05, 0.78, 0.78), segs=20, rings=12)   # 后脑
for s in (1, -1):
    add_sphere(bm, (0.108 * s, 0.010, 1.652), 0.031, (0.60, 1.00, 1.00), segs=12, rings=8)  # 鬓
ob_hair = obj_from_bm(P + "Hair", bm, [M_HAIR])

# ---- Jersey（背心：躯干壳 + 肩带，下摆塞进短裤腰口）----
bm = bmesh.new()
add_tube(bm, (0, 0, 1.030), (0, 0, 1.400), 0.190, 0.205, segs=28)
# 压缩成椭圆截面（y 方向压扁，贴合躯干）
for v in bm.verts:
    v.co.y = v.co.y * 0.72
add_sphere(bm, (0, 0, 1.320), 0.206, (1.00, 0.66, 0.80), segs=24, rings=12)
for s in (1, -1):
    add_tube(bm, (0.115 * s, -0.115, 1.360), (0.115 * s, 0.105, 1.365), 0.040, 0.040, segs=14)
ob_jersey = obj_from_bm(P + "Jersey", bm, [M_JERSEY])

# ---- Shorts（椭球髋 + 两条裤腿；椭球代替平底圆柱，去掉裆部平盖伪影）----
bm = bmesh.new()
add_sphere(bm, (0, 0, 0.955), 0.198, (1.00, 0.72, 0.72), segs=28, rings=14)
for s in (1, -1):
    add_tube(bm, (0.104 * s, 0.000, 0.945), (0.106 * s, -0.002, 0.690), 0.128, 0.112, segs=20, caps=False)
    add_sphere(bm, (0.106 * s, -0.002, 0.690), 0.114, (1.00, 1.00, 0.26), segs=20, rings=8)  # 圆角裤脚（代平底盖）
ob_shorts = obj_from_bm(P + "Shorts", bm, [M_SHORTS])

# ---- Shoes（只建左脚，MIRROR 修改器补右脚）----
bm = bmesh.new()
add_sphere(bm, (0.112, -0.055, 0.058), 0.052, (1.00, 2.70, 0.85), segs=20, rings=12)   # 鞋面
add_tube(bm, (0.112, 0.010, 0.085), (0.112, 0.010, 0.150), 0.048, 0.044, segs=16)     # 鞋口
ob_shoes = obj_from_bm(P + "Shoes", bm, [M_SHOE_UP])

# 鞋底（橡胶，独立材质槽）
bm = bmesh.new()
add_box(bm, (0.112, -0.058, 0.016), (0.108, 0.290, 0.032))
ob_sole = obj_from_bm(P + "Sole", bm, [M_SHOE_RUB])
ob_sole.data.materials.clear()
ob_sole.data.materials.append(M_SHOE_RUB)
# 把鞋底并进 Shoes（同一对象、第二材质槽）
ob_shoes.data.materials.append(M_SHOE_RUB)
bm2 = bmesh.new()
bm2.from_mesh(ob_shoes.data)
add_box(bm2, (0.112, -0.058, 0.016), (0.108, 0.290, 0.032))
bm2.faces.ensure_lookup_table()
for f in bm2.faces[-6:]:
    f.material_index = 1
    f.smooth = False
bm2.to_mesh(ob_shoes.data)
bm2.free()
bpy.data.objects.remove(ob_sole, do_unlink=True)

# ---- NumberBib（号码布：底板 + 文字转网格）----
cu = bpy.data.curves.new(P + "NumberTextCurve", type='FONT')
cu.body = "23553"
cu.size = 0.070
cu.extrude = 0.0025
cu.align_x = 'CENTER'
cu.align_y = 'CENTER'
ob_text = bpy.data.objects.new(P + "NumberText", cu)
scene.collection.objects.link(ob_text)
ob_text.location = (0.0, -0.183, 1.290)
ob_text.rotation_euler = (math.radians(90), 0.0, 0.0)
cu.materials.append(M_BIB_NUM)
bpy.context.view_layer.objects.active = ob_text
for o in bpy.context.view_layer.objects:
    o.select_set(False)
ob_text.select_set(True)
bpy.ops.object.convert(target='MESH')
ob_text = bpy.context.view_layer.objects.active
print("TEXT_CONVERT type=", ob_text.type, "verts=", len(ob_text.data.vertices), flush=True)

bm = bmesh.new()
bm.from_mesh(ob_text.data)
# 底板在文字局部空间里：X 宽 / Y 高 / Z 厚（Z 转 90° 后即世界 -Y 朝向）
add_box(bm, (0.0, 0.004, -0.011), (0.235, 0.150, 0.010))
ob_bib = obj_from_bm(P + "NumberBib", bm, [M_BIB_NUM, M_BIB])
ob_bib.matrix_world = (Matrix.Translation(Vector((0.0, -0.178, 1.292)))
                       @ Euler((math.radians(90), 0, 0), 'XYZ').to_matrix().to_4x4())
# 把 transform 烘进网格（对象保持 identity，便于蒙皮）
bm3 = bmesh.new()
bm3.from_mesh(ob_bib.data)
bmesh.ops.transform(bm3, matrix=ob_bib.matrix_world, verts=bm3.verts[:])
bm3.faces.ensure_lookup_table()
for f in bm3.faces:
    if f.calc_area() > 0.02:
        f.material_index = 1
        f.smooth = False
bm3.to_mesh(ob_bib.data)
bm3.free()
ob_bib.matrix_world = Matrix.Identity(4)
# 注意：不要在这里 materials.clear()/重新 append —— 清空槽位会把已有 polygon 的
# material_index 全部夹回 0（底板变黑，实测踩过）。obj_from_bm 里已按
# [M_BIB_NUM, M_BIB] 顺序建好槽位。
bpy.data.objects.remove(ob_text, do_unlink=True)
me = ob_bib.data
agg = {}
for po in me.polygons:
    agg.setdefault(po.material_index, [0, 0.0])
    agg[po.material_index][0] += 1
    agg[po.material_index][1] += po.area
print("BIB_DIAG slots=", [s.name for s in me.materials], "by_mat=",
      {k: (v[0], round(v[1], 4)) for k, v in agg.items()},
      "zrange=", round(min(v.co.y for v in me.vertices), 4),
      round(max(v.co.y for v in me.vertices), 4), flush=True)

# ----------------------------------------------------------------------------
# 3) 骨架（22 骨，data API，edit_bones 在 EDITT 模式建）
# ----------------------------------------------------------------------------
BONES = [
    # name, head, tail, parent
    ("root",       (0.000,  0.000, 0.000), (0.000,  0.000, 0.180), None),
    ("hips",       (0.000,  0.000, 0.945), (0.000,  0.000, 1.060), "root"),
    ("spine_01",   (0.000,  0.000, 1.060), (0.000,  0.000, 1.170), "hips"),
    ("spine_02",   (0.000,  0.000, 1.170), (0.000,  0.000, 1.290), "spine_01"),
    ("spine_03",   (0.000,  0.000, 1.290), (0.000,  0.000, 1.420), "spine_02"),
    ("neck",       (0.000,  0.000, 1.420), (0.000,  0.000, 1.540), "spine_03"),
    ("head",       (0.000,  0.000, 1.540), (0.000,  0.000, 1.740), "neck"),
]
for s, sfx in ((1, ".L"), (-1, ".R")):
    BONES += [
        ("clavicle" + sfx,  (0.020 * s, 0.000, 1.395), (0.170 * s, 0.000, 1.398), "spine_03"),
        ("upperarm" + sfx,  (0.205 * s, 0.000, 1.395), (0.295 * s, -0.005, 1.115), "clavicle" + sfx),
        ("forearm" + sfx,   (0.295 * s, -0.005, 1.115), (0.335 * s, -0.030, 0.875), "upperarm" + sfx),
        ("hand" + sfx,      (0.335 * s, -0.030, 0.875), (0.352 * s, -0.040, 0.740), "forearm" + sfx),
        ("thigh" + sfx,     (0.100 * s, 0.000, 0.935), (0.112 * s, -0.008, 0.505), "hips"),
        ("shin" + sfx,      (0.112 * s, -0.008, 0.505), (0.112 * s, 0.005, 0.095), "thigh" + sfx),
        ("foot" + sfx,      (0.112 * s, 0.005, 0.095), (0.112 * s, -0.100, 0.020), "shin" + sfx),
        ("toe" + sfx,       (0.112 * s, -0.100, 0.020), (0.112 * s, -0.175, 0.018), "foot" + sfx),
    ]

arm_data = bpy.data.armatures.new(P + "RigData")
arm = bpy.data.objects.new(P + "Armature", arm_data)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
for o in bpy.context.view_layer.objects:
    o.select_set(False)
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones
for name, h, t, parent in BONES:
    b = eb.new(name)
    b.head = Vector(h)
    b.tail = Vector(t)
    b.roll = 0.0
    if parent:
        b.parent = eb[parent]
        b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
arm_data.display_type = 'OCTAHEDRAL'
arm.show_in_front = True
print("BONES_BUILT", len(arm_data.bones), flush=True)

# ----------------------------------------------------------------------------
# 4) 蒙皮（确定性距离权重）+ 修改器栈
# ----------------------------------------------------------------------------
def seg_dist(p, a, b):
    ab = b - a
    L2 = ab.length_squared
    if L2 < 1e-12:
        return (p - a).length
    t = max(0.0, min(1.0, (p - a).dot(ab) / L2))
    return (p - (a + ab * t)).length


SEGS = {b.name: (Vector(b.head_local), Vector(b.tail_local)) for b in arm_data.bones}


def skin(ob, bone_names, top_n=3, power=3.2):
    me = ob.data
    for bn in bone_names:
        ob.vertex_groups.new(name=bn)
    buckets = {bn: [] for bn in bone_names}
    for vi, v in enumerate(me.vertices):
        p = v.co
        ds = sorted(((seg_dist(p, SEGS[bn][0], SEGS[bn][1]), bn) for bn in bone_names))[:top_n]
        ws = []
        for d, bn in ds:
            ws.append((bn, 1.0 / (d ** power + 1e-7)))
        tot = sum(w for _, w in ws)
        for bn, w in ws:
            buckets[bn].append((vi, w / tot))
    for bn, items in buckets.items():
        vg = ob.vertex_groups[bn]
        for vi, w in items:
            if w > 1e-4:
                vg.add([vi], w, 'REPLACE')
    mod = ob.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm
    mod.use_vertex_groups = True
    return mod


ALL_BONES = [b[0] for b in BONES]
SKIN_BONES = [n for n in ALL_BONES if n != "root"]

# Body：全身骨（root 不参与蒙皮，避免脚被钉在原点）
skin(ob_body, SKIN_BONES)
m = ob_body.modifiers.new("SUBSURF_Body", 'SUBSURF')
m.levels = 2
m.render_levels = 2

skin(ob_head, ["head", "neck"])
m = ob_head.modifiers.new("SUBSURF_Head", 'SUBSURF')
m.levels = 1
m.render_levels = 1

skin(ob_eyes, ["head"])
skin(ob_hair, ["head", "neck"])
m = ob_hair.modifiers.new("SUBSURF_Hair", 'SUBSURF')
m.levels = 1
m.render_levels = 1

skin(ob_jersey, ["spine_01", "spine_02", "spine_03", "clavicle.L", "clavicle.R", "hips"])
m = ob_jersey.modifiers.new("SUBSURF_Jersey", 'SUBSURF')
m.levels = 1
m.render_levels = 1

skin(ob_shorts, ["hips", "thigh.L", "thigh.R", "spine_01"])
m = ob_shorts.modifiers.new("SUBSURF_Shorts", 'SUBSURF')
m.levels = 1
m.render_levels = 1

# Shoes：MIRROR(→右脚) 先建 -> 再 skin() 追加 ARMATURE -> SUBSURF
mm = ob_shoes.modifiers.new("MIRROR_Shoes", 'MIRROR')
mm.use_axis[0] = True
mm.mirror_object = arm
if hasattr(mm, "use_mirror_vertex_groups"):
    mm.use_mirror_vertex_groups = True
skin(ob_shoes, ["foot.L", "foot.R", "toe.L", "toe.R", "shin.L", "shin.R"])
m = ob_shoes.modifiers.new("SUBSURF_Shoes", 'SUBSURF')
m.levels = 1
m.render_levels = 1

skin(ob_bib, ["spine_02", "spine_03", "spine_01"])

# ----------------------------------------------------------------------------
# 5) Geometry Nodes 拖尾（Athlete23553_GNTail）
# ----------------------------------------------------------------------------
gn_mat = None
ng = bpy.data.node_groups.new(P + "GNTailSpeedLines", 'GeometryNodeTree')
ng.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = ng.nodes
Gi = N.new("NodeGroupInput")
Gi.location = (-900, 200)
Go = N.new("NodeGroupOutput")
Go.location = (620, 200)

mesh_line = N.new("GeometryNodeMeshLine")
mesh_line.location = (-700, 120)
mesh_line.inputs["Count"].default_value = 14
mesh_line.inputs["Start Location"].default_value = (-0.40, 0.42, 0.72)
mesh_line.inputs["Offset"].default_value = (0.062, 0.075, 0.048)

cube = N.new("GeometryNodeMeshCube")
cube.location = (-700, -180)
if "Size" in cube.inputs:
    cube.inputs["Size"].default_value = (0.016, 0.65, 0.016)

inst = N.new("GeometryNodeInstanceOnPoints")
inst.location = (-380, 120)
real = N.new("GeometryNodeRealizeInstances")
real.location = (-120, 120)
setmat = None
try:
    setmat = N.new("GeometryNodeSetMaterial")
    setmat.location = (180, 120)
    if "Material" in setmat.inputs:
        setmat.inputs["Material"].default_value = M_TRAIL
except Exception as e:
    print("GN SetMaterial unavailable:", e, flush=True)
    setmat = None

ng.links.new(mesh_line.outputs[0], inst.inputs["Points"])
ng.links.new(cube.outputs[0], inst.inputs["Instance"])
ng.links.new(inst.outputs[0], real.inputs[0])
if setmat is not None:
    ng.links.new(real.outputs[0], setmat.inputs["Geometry"])
    ng.links.new(setmat.outputs[0], Go.inputs[0])
else:
    ng.links.new(real.outputs[0], Go.inputs[0])
print("GN nodes=%d links=%d" % (len(ng.nodes), len(ng.links)), flush=True)

bm = bmesh.new()
add_box(bm, (0, 0, 0), (0.1, 0.1, 0.1))
ob_gn = obj_from_bm(P + "GNTail", bm, [M_TRAIL])
ob_gn.data.materials.clear()
ob_gn.data.materials.append(M_TRAIL)
gm = ob_gn.modifiers.new("GN_SpeedLines", 'NODES')
gm.node_group = ng

# ----------------------------------------------------------------------------
# 6) 场地 / 相机 / 灯 / 约束
# ----------------------------------------------------------------------------
bm = bmesh.new()
add_box(bm, (0, 0, -0.010), (24.0, 24.0, 0.02))
ob_stage = obj_from_bm(P + "Stage", bm, [M_STAGE], smooth=False)

tgt = bpy.data.objects.new(P + "CamTarget", None)
tgt.empty_display_size = 0.15
tgt.location = (0.0, 0.0, 1.02)
scene.collection.objects.link(tgt)

cam_data = bpy.data.cameras.new(P + "CameraData")
cam_data.lens = 62.0
cam = bpy.data.objects.new(P + "Camera", cam_data)
scene.collection.objects.link(cam)
cam.location = (0.35, -4.15, 1.32)
scene.camera = cam
c = cam.constraints.new('TRACK_TO')
c.target = tgt
c.track_axis = 'TRACK_NEGATIVE_Z'
c.up_axis = 'UP_Y'

LIGHTS = [
    ("Key",  (2.40, -2.70, 3.10), 470.0, (1.00, 0.97, 0.92), 2.6),
    ("Fill", (-2.60, -2.10, 1.55), 180.0, (0.80, 0.88, 1.00), 3.0),
    ("Rim",  (0.60, 2.90, 2.65), 330.0, (1.00, 0.88, 0.72), 2.2),
]
for nm, loc, energy, col, size in LIGHTS:
    ld = bpy.data.lights.new(P + "Light_" + nm, 'AREA')
    ld.energy = energy
    ld.color = col
    ld.size = size
    lo = bpy.data.objects.new(P + "Light_" + nm, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    lc = lo.constraints.new('TRACK_TO')
    lc.target = tgt
    lc.track_axis = 'TRACK_NEGATIVE_Z'
    lc.up_axis = 'UP_Y'

# 灯朝上会打空：把灯抬高到目标上方已满足；补一个朝向约束已足够

world = bpy.data.worlds.new(P + "World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.045, 0.052, 0.068, 1.0)
bg.inputs[1].default_value = 1.0

# ----------------------------------------------------------------------------
# 7) 跑循环动画 RunCycle_23553（1..41 = 40 帧 @24fps）
# ----------------------------------------------------------------------------
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 41

BONE_M = {b.name: b.matrix_local.to_3x3() for b in arm_data.bones}


def set_world_rot(pb, frame, rot_xyz):
    """按「骨架空间/世界轴」给旋转量，内部换算到骨骼局部欧拉。"""
    M = BONE_M[pb.name]
    Rw = Euler(rot_xyz, 'XYZ').to_matrix()
    Rl = M.inverted() @ Rw @ M
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler = Rl.to_euler('XYZ')
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)


def set_world_loc(pb, frame, delta_xyz):
    M = BONE_M[pb.name]
    pb.location = M.inverted() @ Vector(delta_xyz)
    pb.keyframe_insert(data_path="location", frame=frame)


KEYFRAMES = [1, 6, 11, 16, 21, 26, 31, 36, 41]
pbs = arm.pose.bones
for f in KEYFRAMES:
    t = (f - 1) / 40.0 * 2.0 * math.pi
    cs = math.cos(t)
    # 腿：thigh 负 = 前摆；shin 正 = 屈膝
    for s, sfx in ((1, ".L"), (-1, ".R")):
        ph = 0.0 if s == 1 else math.pi
        c = math.cos(t + ph)
        set_world_rot(pbs["thigh" + sfx], f, (-0.78 * c, 0.0, 0.03 * s))
        set_world_rot(pbs["shin" + sfx], f, (0.58 + 0.46 * math.cos(t + ph + 2.2), 0.0, 0.0))
        set_world_rot(pbs["foot" + sfx], f, (0.16 + 0.22 * math.cos(t + ph + 1.0), 0.0, 0.0))
        set_world_rot(pbs["toe" + sfx], f, (-0.18 + 0.26 * math.cos(t + ph + 1.5), 0.0, 0.0))
        # 手臂：与同侧腿反相
        set_world_rot(pbs["upperarm" + sfx], f, (0.72 * c, 0.0, 0.06 * s))
        set_world_rot(pbs["forearm" + sfx], f, (-(1.18 - 0.26 * c), 0.0, 0.0))
        set_world_rot(pbs["hand" + sfx], f, (0.16 * c, 0.0, 0.0))
        set_world_rot(pbs["clavicle" + sfx], f, (0.0, 0.0, -0.05 * s * c))
    # 躯干：前倾 + 反向扭转 + 骨盆摆动
    set_world_rot(pbs["hips"], f, (0.04, 0.05 * cs, 0.13 * cs))
    set_world_rot(pbs["spine_01"], f, (0.13, -0.03 * cs, -0.06 * cs))
    set_world_rot(pbs["spine_02"], f, (0.09, -0.04 * cs, -0.10 * cs))
    set_world_rot(pbs["spine_03"], f, (0.05, -0.02 * cs, -0.06 * cs))
    set_world_rot(pbs["neck"], f, (-0.06, 0.0, 0.03 * cs))
    set_world_rot(pbs["head"], f, (-0.04, 0.0, 0.04 * cs))
    # 骨盆上下起伏（每周期 2 次）+ 前后微移
    set_world_loc(pbs["hips"], f, (0.0, 0.02 * math.sin(t), 0.038 * math.cos(2.0 * t) - 0.02))

act = arm.animation_data.action
act.name = "RunCycle_23553"
try:
    act.use_frame_range = True
    act.frame_start = 1
    act.frame_end = 41
except Exception as e:
    print("act frame range warn:", e, flush=True)
try:
    act.use_cyclic = True
except Exception:
    pass
print("ACTION", act.name, "range", tuple(act.frame_range), flush=True)

# ----------------------------------------------------------------------------
# 8) scene["gt_meta"] + 保存
# ----------------------------------------------------------------------------
nmats = len([m for m in bpy.data.materials if m.use_nodes])
meta = {
    "asset": "Athlete23553 — 运动员角色 GT（GT 人物/人形角色 · 运动员角色 · 专家 · #14540）",
    "problem_id": 23553,
    "author": "no1 (程野) / 荧光智能 — 为 陈辉 项目自制",
    "blender_version": bpy.app.version_string,
    "version": "1.0",
    "structures": {
        "objects": len(bpy.data.objects),
        "meshes": len([o for o in bpy.data.objects if o.type == 'MESH']),
        "armature": P + "Armature",
        "bones": len(arm_data.bones),
        "action": act.name,
        "action_frames": [1, 41],
        "fps": 24,
        "modifiers": ["SUBSURF x6 (未 Apply)", "MIRROR x1 (Shoes)", "NODES/GN x1 (GNTail)"],
        "constraints": "TRACK_TO x4 (Camera + 3 Lights)",
        "geometry_nodes": ng.name,
        "materials": nmats,
        "has_simulation": False,
    },
    "license": "自制作品，随交付按 CC0 1.0 提供（见 PROVENANCE.md）；无第三方素材",
    "readme": "README_GT.md",
}
scene["gt_meta"] = json.dumps(meta, ensure_ascii=False)

# 记录给后续渲染/闸用的说明
scene["gt_relight_note"] = "Eevee: scene.render.engine='BLENDER_EEVEE'"

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED", OUT_BLEND, os.path.getsize(OUT_BLEND), flush=True)
print("COUNTS objects=%d mesh=%d mats=%d gn_nodes=%d" % (
    len(bpy.data.objects),
    len([o for o in bpy.data.objects if o.type == 'MESH']),
    nmats, len(ng.nodes)), flush=True)
print("BUILD_DONE", flush=True)
