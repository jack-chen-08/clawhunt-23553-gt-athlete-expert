import bpy

for m in bpy.data.materials:
    if m.name not in ("Human.body",):
        continue
    nt = m.node_tree
    for n in nt.nodes:
        if n.bl_idname == "ShaderNodeGroup":
            print("MAT %s GROUP %s group=%s" % (m.name, n.name, n.node_tree.name), flush=True)
            for i in n.inputs:
                v = None
                if not i.is_linked:
                    try:
                        v = tuple(i.default_value)
                    except TypeError:
                        v = i.default_value
                print("   IN %-24s linked=%s value=%s" % (i.name, i.is_linked, v), flush=True)

g = bpy.data.node_groups.get("Human.body")
if g:
    for n in g.nodes:
        if n.bl_idname == "ShaderNodeBsdfPrincipled":
            sw = n.inputs.get("Subsurface Weight")
            print("GROUP_PRINCIPLED Subsurface Weight linked=%s value=%s" % (sw.is_linked, sw.default_value), flush=True)
            if sw.is_linked:
                l = sw.links[0]
                print("  from", l.from_node.bl_idname, l.from_node.name, l.from_socket.name, flush=True)
        for k in ("Subsurface Radius", "Subsurface Scale"):
            i = n.inputs.get(k)
            if i is not None:
                print("  %s linked=%s val=%s" % (k, i.is_linked, tuple(i.default_value) if not i.is_linked else "linked"), flush=True)
