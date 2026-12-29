import bpy, json, os
OUT = r"C:\Users\Administrator\gt23553\stats_23553.txt"
L = []
sc = bpy.context.scene
L.append("BLENDER %s" % bpy.app.version_string)
L.append("OBJECTS %d" % len(bpy.data.objects))
for o in sorted(bpy.data.objects, key=lambda x: x.name):
    extra = ""
    if o.type == "MESH":
        extra = "verts=%d polys=%d vgroups=%d mats=%s mods=%s" % (
            len(o.data.vertices), len(o.data.polygons), len(o.vertex_groups),
            [m.name for m in o.data.materials],
            [(m.type, m.name) for m in o.modifiers])
    elif o.type == "ARMATURE":
        extra = "bones=%d constraints=%s" % (len(o.data.bones), [(c.type, c.name) for c in o.constraints])
    elif o.type in ("CAMERA", "LIGHT"):
        extra = "constraints=%s" % [(c.type, c.name) for c in o.constraints]
    L.append("  %-28s %-9s %s" % (o.name, o.type, extra))

arm = bpy.data.objects["Athlete23553_Armature"]
L.append("BONES %d: %s" % (len(arm.data.bones), [b.name for b in arm.data.bones]))
for a in bpy.data.actions:
    n = 0
    for layer in a.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                n += len(cb.fcurves)
    L.append("ACTION %s range=%s fcurves=%d" % (a.name, tuple(a.frame_range), n))
L.append("TIMELINE frame_start=%d frame_end=%d fps=%d" % (sc.frame_start, sc.frame_end, sc.render.fps))
L.append("RENDER engine=%s res=%dx%d samples=%s" % (
    sc.render.engine, sc.render.resolution_x, sc.render.resolution_y,
    getattr(sc.eevee, "taa_render_samples", "?")))
gn = [(o.name, m.name, m.node_group.name, len(m.node_group.nodes), len(m.node_group.links))
      for o in bpy.data.objects if o.type == "MESH"
      for m in o.modifiers if m.type == "NODES"]
L.append("GEONODES %s" % gn)
L.append("MATERIALS %d" % len(bpy.data.materials))
for m in bpy.data.materials:
    nt = m.node_tree
    types = sorted({n.bl_idname for n in nt.nodes}) if nt else []
    L.append("  %-30s nodes=%d %s" % (m.name, len(nt.nodes) if nt else 0, types))
L.append("IMAGES %d" % len(bpy.data.images))
L.append("GT_META %s" % sc.get("gt_meta"))
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("STATS_WRITTEN", OUT, len(L), flush=True)
