"""gt_gate_23553.py — 23553 GT 交付包的机器闸（在 Blender 里跑）

用法：
  /mnt/c/Blender/5.0/blender.exe -b <abs_win_path>/23553_athlete_expert.blend \
      --python gt_gate_23553.py

逐条打印 CHECK <name> PASS/FAIL <detail>，末尾 SUMMARY pass=N fail=M；有 FAIL 时 os._exit(1)。
不修改 .blend（只读检查）。
"""
import os
import sys
import bpy

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append((name, bool(ok), str(detail)))
    print("CHECK %-24s %s  %s" % (name, "PASS" if ok else "FAIL", detail), flush=True)


def fcurve_count(action):
    """Blender 5.0 slotted actions：fcurves 挂在 layer/strip/channelbag 上。"""
    n = 0
    try:
        for layer in action.layers:
            for strip in layer.strips:
                for slot in action.slots:
                    cb = strip.channelbag(slot)
                    if cb:
                        n += len(cb.fcurves)
    except Exception:
        try:
            n = len(action.fcurves)
        except Exception:
            n = 0
    return n


def frame_span(action):
    lo, hi = None, None
    try:
        rng = action.frame_range
        lo, hi = float(rng[0]), float(rng[1])
    except Exception:
        pass
    return lo, hi


objs = list(bpy.data.objects)
meshes = [o for o in objs if o.type == "MESH"]
arms = [o for o in objs if o.type == "ARMATURE"]
cams = [o for o in objs if o.type == "CAMERA"]
lights = [o for o in objs if o.type == "LIGHT"]

chk("obj_total", len(objs) >= 14, "objects=%d" % len(objs))
chk("mesh_objects", len(meshes) >= 6, "mesh=%d" % len(meshes))
chk("armature_present", len(arms) >= 1, "armature=%d" % len(arms))
chk("camera_light", len(cams) >= 1 and len(lights) >= 1,
    "cameras=%d lights=%d" % (len(cams), len(lights)))

bones = sum(len(a.data.bones) for a in arms)
chk("bone_count", bones >= 20, "bones=%d" % bones)

# 蒙皮：至少 2 个 mesh 带 ARMATURE modifier 且有权重组
skinned = []
for o in meshes:
    if any(m.type == "ARMATURE" and m.object is not None for m in o.modifiers) and len(o.vertex_groups) >= 6:
        skinned.append(o.name)
chk("skinned_meshes", len(skinned) >= 2, "skinned=%d %s" % (len(skinned), skinned[:4]))

# 未 Apply 的原生结构
subsurf = [o.name for o in meshes if any(m.type == "SUBSURF" for m in o.modifiers)]
chk("subsurf_kept", len(subsurf) >= 2, "subsurf=%d" % len(subsurf))

gn = []
for o in objs:
    for m in getattr(o, "modifiers", []):
        if m.type == "NODES" and getattr(m, "node_group", None) is not None:
            gn.append((o.name, m.node_group.name, len(m.node_group.nodes)))
chk("geometry_nodes", len(gn) >= 1, "gn=%s" % (gn[:3],))

cons = []
for o in objs:
    for c in getattr(o, "constraints", []):
        cons.append((o.name, c.type))
chk("constraints", len(cons) >= 3, "constraints=%d %s" % (len(cons), cons[:4]))

acts = list(bpy.data.actions)
fcs = sum(fcurve_count(a) for a in acts)
span = 0.0
for a in acts:
    lo, hi = frame_span(a)
    if lo is not None and hi is not None:
        span = max(span, hi - lo)
chk("actions", len(acts) >= 1, "actions=%d" % len(acts))
chk("keyframes", fcs >= 60, "fcurve_points=%d" % fcs)
chk("anim_length", span >= 24, "max_span_frames=%.1f" % span)

# 材质：数量 + Principled + 至少一个程序化纹理节点
procedural = {"TEX_NOISE", "TEX_VORONOI", "TEX_WAVE", "VALTORGB", "ATTRIBUTE", "TEX_BRICK", "TEX_CHECKER"}
good_mat, proc_mats = [], []
for m in bpy.data.materials:
    if not m.use_nodes or not m.node_tree:
        continue
    types = {n.type for n in m.node_tree.nodes}
    if "BSDF_PRINCIPLED" in types:
        good_mat.append(m.name)
        if types & procedural:
            proc_mats.append(m.name)
chk("materials_pbr", len(good_mat) >= 5, "principled_mats=%d" % len(good_mat))
chk("procedural_tex", len(proc_mats) >= 2, "procedural_mats=%d %s" % (len(proc_mats), proc_mats[:4]))

# 外部依赖：不许有未打包的外部图片/库
missing = []
for img in bpy.data.images:
    if img.source == "FILE" and img.filepath and not img.packed_file:
        missing.append("img:" + img.filepath)
if bpy.data.libraries:
    missing.append("libs:%d" % len(bpy.data.libraries))
chk("no_external_deps", not missing, "external=%s" % (missing[:4],))

# 元数据 + 命名
names = [o.name for o in objs]
named = [n for n in names if "23553" in n or "Athlete" in n or "athlete" in n]
chk("asset_named", len(named) >= 1, "prefixed_objs=%d" % len(named))
meta = bpy.context.scene.get("gt_meta")
chk("gt_meta", bool(meta), "gt_meta=%s" % (str(meta)[:80],))

passed = sum(1 for _, ok, _ in RESULTS if ok)
failed = [(n, d) for n, ok, d in RESULTS if not ok]
print("SUMMARY pass=%d fail=%d %s" % (passed, len(failed), failed if failed else ""), flush=True)
if failed:
    os._exit(1)
