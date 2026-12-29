import bpy, os, sys

# 只增强细节：保留原色贴图，叠加 CC0 织物的法线+粗糙度；鞋同理（橡胶）
TARGETS = [
    ("Human.female_sportsuit01", r"C:\Users\Administrator\gt23553\tex\Fabric070_1K-JPG", "fabric"),
    ("Human.shoes06", r"C:\Users\Administrator\gt23553\tex\Rubber004_1K-JPG", "rubber"),
]


def find_tex(folder, suffix):
    needle = "_" + suffix.lower() + ".jpg"
    for f in sorted(os.listdir(folder)):
        if f.lower().endswith(needle):
            return os.path.join(folder, f)
    return None


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    OUT = argv[0]
    for matname, folder, label in TARGETS:
        mat = bpy.data.materials.get(matname)
        if mat is None:
            print("WARN no material", matname, flush=True)
            continue
        mat.use_nodes = True
        nt = mat.node_tree
        nodes, links = nt.nodes, nt.links
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            print("WARN no principled in", matname, flush=True)
            continue
        # 着色器 UV 坐标
        uv = next((n for n in nodes if n.type == "TEX_COORD"), None)
        if uv is None:
            uv = nodes.new("ShaderNodeTexCoord")
        npath = find_tex(folder, "NormalGL")
        rpath = find_tex(folder, "Roughness")
        if npath:
            img = bpy.data.images.load(npath, check_existing=True)
            img.colorspace_settings.name = "Non-Color"
            t = nodes.new("ShaderNodeTexImage")
            t.image = img
            t.location = (-700, -420)
            links.new(uv.outputs["UV"], t.inputs["Vector"])
            nm = nodes.new("ShaderNodeNormalMap")
            nm.location = (-360, -420)
            nm.inputs["Strength"].default_value = 0.6
            links.new(t.outputs["Color"], nm.inputs["Color"])
            links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
        else:
            print("WARN no normal for", label, flush=True)
        if rpath:
            img = bpy.data.images.load(rpath, check_existing=True)
            img.colorspace_settings.name = "Non-Color"
            t = nodes.new("ShaderNodeTexImage")
            t.image = img
            t.location = (-700, 120)
            links.new(uv.outputs["UV"], t.inputs["Vector"])
            links.new(t.outputs["Color"], bsdf.inputs["Roughness"])
        print("OK detail", label, matname, bool(npath), bool(rpath), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("OK SAVED", OUT, flush=True)


main()
