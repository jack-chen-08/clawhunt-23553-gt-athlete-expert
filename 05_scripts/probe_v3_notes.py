"""probe_v3_notes.py — 为 gate_23553.txt 的 FAIL 项补取证（只读，不改闸判据）

核实三件被 v1 闸口径漏计的事：
1) 手指骨实际数量（闸按名字含 'finger' 计 → 0；MPFB 命名是 index_01_l …）
2) 皮肤 SSS 是否真存在（闸只看材质顶层 Principled；v3 的皮肤 Principled 在节点组 Human.body 内）
3) 头发 alpha/发量、衣服是否有 Solidify/Cloth（闸查 cloth_mod）
"""
import bpy

arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
bones = [b.name for a in arms for b in a.data.bones]
fing = [n for n in bones if any(k in n for k in ("index", "middle", "pinky", "ring", "thumb"))]
print("FINGER_BONES_ACTUAL %d %s" % (len(fing), fing), flush=True)

for g in bpy.data.node_groups:
    if "body" in g.name.lower() or "skin" in g.name.lower():
        for n in g.nodes:
            if n.bl_idname == "ShaderNodeBsdfPrincipled":
                inp = n.inputs.get("Subsurface Weight")
                print("NODE_GROUP %s :: Principled Subsurface Weight = %s" % (g.name, inp.default_value if inp else "n/a"), flush=True)
        try:
            names = [i.name for i in g.interface.items_tree if getattr(i, "in_out", "") == "INPUT"]
        except Exception:
            names = []
        print("NODE_GROUP %s interface_inputs=%s" % (g.name, names), flush=True)

for o in bpy.data.objects:
    if o.type == "MESH" and (o.name.endswith("Kit") or o.name.endswith("Shoes") or "Shoe" in o.name):
        print("MODS %s %s" % (o.name, [(m.type, m.name) for m in o.modifiers]), flush=True)
