"""gt_gate_23553_v2.py — 23553 GT 交付包的机器闸 v2（在 Blender 里跑，只读）

v1 的 17 项（结构/骨架/蒙皮/修改器/GN/约束/动画/材质/外部依赖/命名/gt_meta）全部保留，
新增 v2 的 8 项「美术不能再是人偶」机器代理判据：
  finger_bones(≥10)  body_fused(顶点≥15000)  no_ball_joints(无 *Joint* 物体)
  face_features(≥3 个含 Face/Brow/Nose/Lip 物体)  eyes_layers(≥1 个 Eye 物体 + ≥2 眼球材质)
  hair_volume(发束网格面数≥200)  cloth_mod(服装件带 SOLIDIFY/DISPLACE/CLOTH)
  skin_sss(任一 Principled 的 Subsurface Weight > 0.1)
用法：
  /mnt/c/Blender/5.0/blender.exe -b <win_path>/23553_athlete_expert.blend \
      --python gt_gate_23553_v2.py
末尾 SUMMARY pass=N fail=M；有 FAIL 时 os._exit(1)。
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

# ---- v1 原有 17 项 ----
chk("obj_total", len(objs) >= 14, "objects=%d" % len(objs))
chk("mesh_objects", len(meshes) >= 6, "mesh=%d" % len(meshes))
chk("armature_present", len(arms) >= 1, "armature=%d" % len(arms))
chk("camera_light", len(cams) >= 1 and len(lights) >= 1,
    "cameras=%d lights=%d" % (len(cams), len(lights)))

bones = sum(len(a.data.bones) for a in arms)
chk("bone_count", bones >= 20, "bones=%d" % bones)

skinned = []
for o in meshes:
    if any(m.type == "ARMATURE" and m.object is not None for m in o.modifiers) and len(o.vertex_groups) >= 6:
        skinned.append(o.name)
chk("skinned_meshes", len(skinned) >= 2, "skinned=%d %s" % (len(skinned), skinned[:4]))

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

missing = []
for img in bpy.data.images:
    if img.source == "FILE" and img.filepath and not img.packed_file:
        missing.append("img:" + img.filepath)
if bpy.data.libraries:
    missing.append("libs:%d" % len(bpy.data.libraries))
chk("no_external_deps", not missing, "external=%s" % (missing[:4],))

names = [o.name for o in objs]
named = [n for n in names if "23553" in n or "Athlete" in n or "athlete" in n]
chk("asset_named", len(named) >= 1, "prefixed_objs=%d" % len(named))
meta = bpy.context.scene.get("gt_meta")
chk("gt_meta", bool(meta), "gt_meta=%s" % (str(meta)[:80],))

# ---- v2 新增 8 项 ----
bone_names = []
for a in arms:
    bone_names += [b.name for b in a.data.bones]
fingers = [n for n in bone_names if "finger" in n.lower()]
chk("finger_bones", len(fingers) >= 10, "finger_bones=%d" % len(fingers))

max_verts = max([len(o.data.vertices) for o in meshes], default=0)
chk("body_fused", max_verts >= 15000, "max_mesh_verts=%d" % max_verts)

joint_objs = [n for n in names if ("joint" in n.lower() or "关节" in n)]
chk("no_ball_joints", len(joint_objs) == 0, "joint_objs=%s" % (joint_objs[:4],))

face_kw = ("face", "brow", "nose", "lip", "jaw", "ear", "cheek", "eyelid")
face_objs = [n for n in names if any(k in n.lower() for k in face_kw)]
chk("face_features", len(face_objs) >= 3, "face_objs=%d %s" % (len(face_objs), face_objs[:6]))

eye_objs = [o for o in meshes if "eye" in o.name.lower() or "iris" in o.name.lower()]
eye_mats = [m.name for m in bpy.data.materials if "eye" in m.name.lower() or "iris" in m.name.lower() or "pupil" in m.name.lower()]
chk("eyes_layers", len(eye_objs) >= 1 and len(eye_mats) >= 2,
    "eye_objs=%d eye_mats=%d %s" % (len(eye_objs), len(eye_mats), eye_mats[:4]))

hair_faces = sum(len(o.data.polygons) for o in meshes if "hair" in o.name.lower())
chk("hair_volume", hair_faces >= 200, "hair_faces=%d" % hair_faces)

cloth_mods = []
for o in meshes:
    if any(k in o.name.lower() for k in ("jersey", "shirt", "short", "cloth", "bee", "bib", "sock", "shoe")):
        for m in o.modifiers:
            if m.type in ("SOLIDIFY", "DISPLACE", "CLOTH"):
                cloth_mods.append((o.name, m.type))
chk("cloth_mod", len(cloth_mods) >= 1, "cloth_mods=%s" % (cloth_mods[:4],))

sss_val = 0.0
for m in bpy.data.materials:
    if not (m.use_nodes and m.node_tree):
        continue
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            try:
                v = float(n.inputs["Subsurface Weight"].default_value)
            except Exception:
                v = 0.0
            sss_val = max(sss_val, v)
chk("skin_sss", sss_val > 0.1, "max_subsurface_weight=%.3f" % sss_val)

passed = sum(1 for _, ok, _ in RESULTS if ok)
failed = [(n, d) for n, ok, d in RESULTS if not ok]
print("SUMMARY pass=%d fail=%d %s" % (passed, len(failed), failed if failed else ""), flush=True)
if failed:
    os._exit(1)
