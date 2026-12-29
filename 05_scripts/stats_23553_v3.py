"""stats_23553_v3.py — v3 资产（MPFB 人体 + AI 贴图层）的真数字统计（只读）

用法:
  blender.exe -b 23553_athlete_expert.blend --python stats_23553_v3.py

输出口径与 stats_23553.txt(v1) 一致：OBJECTS / BONES / ACTION / TIMELINE / RENDER /
GEONODES / MATERIALS / IMAGES / GT_META。
"""
import bpy

sc = bpy.context.scene
objs = list(bpy.data.objects)
meshes = [o for o in objs if o.type == "MESH"]
arms = [o for o in objs if o.type == "ARMATURE"]

print("BLENDER %s" % bpy.app.version_string, flush=True)
print("OBJECTS %d  (mesh=%d armature=%d camera=%d light=%d)" % (
    len(objs), len(meshes), len(arms),
    sum(1 for o in objs if o.type == "CAMERA"), sum(1 for o in objs if o.type == "LIGHT")), flush=True)
tv = tp = 0
for o in sorted(objs, key=lambda x: x.name):
    if o.type == "MESH":
        tv += len(o.data.vertices)
        tp += len(o.data.polygons)
        print("  %-28s MESH      verts=%d polys=%d vgroups=%d mats=%s mods=%s" % (
            o.name, len(o.data.vertices), len(o.data.polygons), len(o.vertex_groups),
            [s.material.name if s.material else None for s in o.material_slots],
            [(m.type, m.name) for m in o.modifiers]), flush=True)
    elif o.type == "ARMATURE":
        print("  %-28s ARMATURE  bones=%d constraints=%s" % (
            o.name, len(o.data.bones), [(c.type, c.name) for c in o.constraints]), flush=True)
    else:
        print("  %-28s %-9s constraints=%s" % (o.name, o.type, [(c.type, c.name) for c in o.constraints]), flush=True)
print("TOTAL verts=%d polys=%d" % (tv, tp), flush=True)

bones = [b.name for a in arms for b in a.data.bones]
print("BONES %d: %s" % (len(bones), bones), flush=True)


def fcount(a):
    n = 0
    try:
        for layer in a.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    n += len(cb.fcurves)
    except Exception:
        n = len(getattr(a, "fcurves", []))
    return n


for a in bpy.data.actions:
    print("ACTION %s range=(%.1f, %.1f) fcurves=%d" % (a.name, a.frame_range[0], a.frame_range[1], fcount(a)), flush=True)
print("TIMELINE frame_start=%d frame_end=%d fps=%d" % (sc.frame_start, sc.frame_end, sc.render.fps), flush=True)
print("RENDER engine=%s res=%dx%d view_transform=%s exposure=%.3f" % (
    sc.render.engine, sc.render.resolution_x, sc.render.resolution_y,
    sc.view_settings.view_transform, sc.view_settings.exposure), flush=True)

gn = []
for o in objs:
    for m in getattr(o, "modifiers", []):
        if m.type == "NODES" and getattr(m, "node_group", None) is not None:
            gn.append((o.name, m.node_group.name, m.node_group.name, len(m.node_group.nodes),
                       len(m.node_group.links)))
print("GEONODES %s" % (gn,), flush=True)

print("MATERIALS %d" % len(bpy.data.materials), flush=True)
for m in sorted(bpy.data.materials, key=lambda x: x.name):
    nt = m.node_tree
    types = [n.bl_idname for n in nt.nodes] if nt else []
    print("  %-30s nodes=%d %s" % (m.name, len(nt.nodes) if nt else 0, types), flush=True)

imgs = [i for i in bpy.data.images if i.source == "FILE"]
packed = [i for i in imgs if i.packed_file]
print("IMAGES %d file (packed=%d unpacked=%d; bpy.data.images incl. viewer=%d)" % (
    len(imgs), len(packed), len(imgs) - len(packed), len(bpy.data.images)), flush=True)
for i in sorted(imgs, key=lambda x: x.name):
    print("  %-42s %-9s %s packed=%s %d B" % (
        i.name, i.source, tuple(i.size), bool(i.packed_file),
        i.packed_file.size if i.packed_file else 0), flush=True)
print("LIBRARIES %d %s" % (len(bpy.data.libraries), [l.filepath for l in bpy.data.libraries]), flush=True)
print("GT_META %s" % (sc.get("gt_meta"),), flush=True)
