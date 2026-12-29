import bpy
OUT = r"C:\Users\Administrator\gt23553\gn_nodes_23553.txt"
L = []
for o in bpy.data.objects:
    if o.type == "MESH" and o.modifiers:
        L.append("OBJECT %s  modifiers(stack):" % o.name)
        for i, m in enumerate(o.modifiers):
            L.append("  [%d] %s  type=%s" % (i, m.name, m.type))
            if m.type == "SUBSURF":
                L.append("      levels=%d render_levels=%d" % (m.levels, m.render_levels))
            if m.type == "MIRROR":
                L.append("      mirror_object=%s use_axis_x=%s use_mirror_vertex_groups=%s"
                         % (m.mirror_object.name if m.mirror_object else None,
                            m.use_axis[0], getattr(m, "use_mirror_vertex_groups", None)))
            if m.type == "ARMATURE":
                L.append("      object=%s use_vertex_groups=%s" % (m.object.name, m.use_vertex_groups))
            if m.type == "NODES":
                ng = m.node_group
                L.append("      node_group=%s nodes=%d links=%d" % (ng.name, len(ng.nodes), len(ng.links)))
                for n in ng.nodes:
                    L.append("        NODE %-32s %-28s loc=(%d,%d)" % (n.name, n.bl_idname, n.location.x, n.location.y))
                    for s in n.inputs:
                        dv = getattr(s, "default_value", None)
                        try:
                            if hasattr(dv, "__len__"):
                                dv = tuple(round(v, 4) for v in dv)
                            elif isinstance(dv, float):
                                dv = round(dv, 4)
                        except Exception:
                            pass
                        if dv is not None and s.enabled:
                            L.append("           in  %-18s = %s" % (s.name, dv))
                    for s in n.outputs:
                        L.append("           out %-18s linked=%s" % (s.name, s.is_linked))
                for l in ng.links:
                    L.append("        LINK %s.%s -> %s.%s" % (l.from_node.name, l.from_socket.name,
                                                             l.to_node.name, l.to_socket.name))
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("GN_DUMP", OUT, len(L))
