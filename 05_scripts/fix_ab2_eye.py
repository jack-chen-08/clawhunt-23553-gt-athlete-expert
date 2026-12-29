import bpy, sys, json

OUT = sys.argv[sys.argv.index("--") + 1]
ATLAS = r"C:\Users\Administrator\gt23553\tex_ai\eye_atlas_ai.png"
log = []


def setin(node, name, val):
    if name in node.inputs:
        node.inputs[name].default_value = val
        return True
    return False


img = bpy.data.images.load(ATLAS, check_existing=True)
img.name = "ai_eye_atlas.png"
img.colorspace_settings.name = "sRGB"

em = bpy.data.materials.get("Human.high-poly")
em.use_nodes = True
nt = em.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (620, 0)
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-560, 0)
tex = nt.nodes.new("ShaderNodeTexImage"); tex.location = (-340, 0)
tex.image = img
tex.extension = "CLIP"
hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.location = (-80, 0)
hs.inputs["Saturation"].default_value = 1.06
hs.inputs["Value"].default_value = 1.00
nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
nt.links.new(tex.outputs["Color"], hs.inputs["Color"])
nt.links.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(bsdf.outputs[0], out.inputs[0])
setin(bsdf, "Roughness", 0.16)
setin(bsdf, "IOR", 1.376)
setin(bsdf, "Coat Weight", 1.0)
setin(bsdf, "Coat Roughness", 0.02)
setin(bsdf, "Coat IOR", 1.376)
setin(bsdf, "Specular IOR Level", 0.75)

log.append({"eye_rebuilt": "ai_eye_atlas.png single-texture (sclera + AI iris baked, UV aligned)", "nodes": len(nt.nodes)})

bpy.ops.file.pack_all()
for i in bpy.data.images:
    if i.source == "FILE" and not i.packed_file:
        i.pack()
packed = sum(1 for i in bpy.data.images if i.source == "FILE" and i.packed_file)
total = sum(1 for i in bpy.data.images if i.source == "FILE")
log.append({"packed": packed, "total_file_images": total, "path": bpy.data.filepath})
bpy.ops.wm.save_mainfile()
json.dump(log, open(OUT, "w"), ensure_ascii=False, indent=1)
print("FIX_EYE_DONE", packed, total, flush=True)
