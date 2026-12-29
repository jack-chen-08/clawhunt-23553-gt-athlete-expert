import bpy, sys, json, os

OUT = sys.argv[sys.argv.index("--") + 1]
TEXDIR = r"C:\Users\Administrator\gt23553\tex_ai"
log = []


def say(k, v):
    log.append({k: v})
    print("STEP", k, v, flush=True)


def setin(node, name, val):
    if name in node.inputs:
        node.inputs[name].default_value = val
        return True
    return False


def load_img(fn, name, colorspace=None):
    p = os.path.join(TEXDIR, fn)
    im = bpy.data.images.load(p, check_existing=False)
    im.name = name
    if colorspace:
        try:
            im.colorspace_settings.name = colorspace
        except Exception as e:
            say("cs_warn", "%s %s" % (name, e))
    return im


img_skin = load_img("skin_tone.jpg", "ai_skin_tone.jpg", "sRGB")
img_iris = load_img("iris.jpg", "ai_iris.jpg", "sRGB")
img_hair = load_img("hair_alpha.png", "ai_hair_alpha.png", "Non-Color")
say("loaded", [(i.name, list(i.size)) for i in (img_skin, img_iris, img_hair)])

# ================= 1) SKIN: rosy tone layer (multiply) inside shared group =================
g = bpy.data.node_groups.get("Human.body")
if g is None:
    raise RuntimeError("skin group not found")
bc = g.nodes.get("Bright/Contrast")
bsdf = g.nodes.get("Principled BSDF")
tcs = next((n for n in g.nodes if n.type == "TEX_COORD"), None)
old = g.nodes.get("AI_SkinTone") or g.nodes.get("AI_SkinMix")
if old is None:
    mp = g.nodes.new("ShaderNodeMapping")
    mp.name = "AI_SkinMap"
    mp.label = "AI skin tone map"
    mp.location = (bc.location.x - 620, bc.location.y - 420)
    mp.inputs["Scale"].default_value = (3.0, 3.0, 1.0)
    ti = g.nodes.new("ShaderNodeTexImage")
    ti.name = "AI_SkinTone"
    ti.label = "AI skin tone (seedream)"
    ti.image = img_skin
    ti.projection = "FLAT"
    ti.extension = "REPEAT"
    ti.location = (bc.location.x - 420, bc.location.y - 420)
    mx = g.nodes.new("ShaderNodeMixRGB")
    mx.name = "AI_SkinMix"
    mx.label = "AI rosy tone multiply"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 0.42
    mx.location = (bc.location.x + 200, bc.location.y - 40)
    g.links.new(tcs.outputs["UV"], mp.inputs["Vector"])
    g.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    g.links.new(bc.outputs["Color"], mx.inputs[1])
    g.links.new(ti.outputs["Color"], mx.inputs[2])
    g.links.new(mx.outputs[0], bsdf.inputs["Base Color"])
    say("skin_layer", {"group": g.name, "blend": "MULTIPLY", "fac": 0.42, "scale": 3.0,
                       "texture": img_skin.name, "nodes": len(g.nodes)})

# ================= 2) EYES: geometric iris mapping from AI iris texture =================
em = bpy.data.materials.get("Human.high-poly")
if em is not None:
    em.use_nodes = True
    nt = em.node_tree
    nt.nodes.clear()
    N = nt.nodes
    out = N.new("ShaderNodeOutputMaterial"); out.location = (900, 0)
    bs = N.new("ShaderNodeBsdfPrincipled"); bs.location = (600, 0)
    tc = N.new("ShaderNodeTexCoord"); tc.location = (-1500, 0)
    # sclera from brown_eye
    seb = N.new("ShaderNodeTexImage"); seb.location = (-1180, 260)
    for i in bpy.data.images:
        if i.name.startswith("brown_eye"):
            seb.image = i
    hs_s = N.new("ShaderNodeHueSaturation"); hs_s.location = (-900, 260)
    hs_s.inputs["Saturation"].default_value = 0.34
    hs_s.inputs["Value"].default_value = 1.40
    mw = N.new("ShaderNodeMixRGB"); mw.location = (-640, 260)
    mw.blend_type = "MIX"
    mw.inputs[0].default_value = 0.40
    mw.inputs[2].default_value = (0.93, 0.90, 0.86, 1.0)
    # geometry: theta = acos(dot(N, forward))
    dot = N.new("ShaderNodeVectorMath"); dot.location = (-1250, -260)
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (0.0, -1.0, 0.0)
    acos = N.new("ShaderNodeMath"); acos.location = (-1050, -260)
    acos.operation = "ARCCOSINE"
    acos.use_clamp = True
    vs = N.new("ShaderNodeVectorMath"); vs.location = (-1250, -460)
    vs.operation = "SCALE"
    vs.inputs[0].default_value = (0.0, 1.0, 0.0)
    radd = N.new("ShaderNodeVectorMath"); radd.location = (-1050, -460)
    radd.operation = "ADD"
    nrm = N.new("ShaderNodeVectorMath"); nrm.location = (-880, -460)
    nrm.operation = "NORMALIZE"
    sepx = N.new("ShaderNodeSeparateXYZ"); sepx.location = (-700, -460)
    rdiv = N.new("ShaderNodeMath"); rdiv.location = (-700, -260)
    rdiv.operation = "DIVIDE"
    rdiv.inputs[1].default_value = 0.50        # iris angular radius (rad)
    ux = N.new("ShaderNodeMath"); ux.location = (-520, -560)
    ux.operation = "MULTIPLY"
    vz = N.new("ShaderNodeMath"); vz.location = (-520, -360)
    vz.operation = "MULTIPLY"
    uadd = N.new("ShaderNodeMath"); uadd.location = (-340, -700)
    uadd.operation = "ADD"; uadd.inputs[1].default_value = 0.5
    vadd = N.new("ShaderNodeMath"); vadd.location = (-340, -200)
    vadd.operation = "ADD"; vadd.inputs[1].default_value = 0.5
    comb = N.new("ShaderNodeCombineXYZ"); comb.location = (-340, -460)
    itex = N.new("ShaderNodeTexImage"); itex.location = (-160, -300)
    itex.image = img_iris
    itex.extension = "CLIP"
    itex.projection = "FLAT"
    hs_i = N.new("ShaderNodeHueSaturation"); hs_i.location = (60, -300)
    hs_i.inputs["Saturation"].default_value = 1.18
    hs_i.inputs["Value"].default_value = 1.55
    mr = N.new("ShaderNodeMapRange"); mr.location = (60, -560)
    mr.inputs["From Min"].default_value = 0.485
    mr.inputs["From Max"].default_value = 0.512
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    mr.clamp = True
    mfin = N.new("ShaderNodeMixRGB"); mfin.location = (340, 0)
    mfin.blend_type = "MIX"

    L = nt.links.new
    L(tc.outputs["UV"], seb.inputs["Vector"])
    L(seb.outputs["Color"], hs_s.inputs["Color"])
    L(hs_s.outputs["Color"], mw.inputs[1])
    L(tc.outputs["Normal"], dot.inputs[0])
    L(dot.outputs["Value"], acos.inputs[0])
    L(acos.outputs[0], rdiv.inputs[0])
    L(dot.outputs["Value"], vs.inputs["Scale"])
    L(tc.outputs["Normal"], radd.inputs[0])
    L(vs.outputs["Vector"], radd.inputs[1])
    L(radd.outputs["Vector"], nrm.inputs[0])
    L(nrm.outputs["Vector"], sepx.inputs[0])
    L(sepx.outputs["X"], ux.inputs[0])
    L(sepx.outputs["Z"], vz.inputs[0])
    L(rdiv.outputs[0], ux.inputs[1])
    nt.links.new(rdiv.outputs[0], ux.inputs[1])
    nt.links.new(sepx.outputs["X"], ux.inputs[0])
    nt.links.new(ux.outputs[0], uadd.inputs[0])
    nt.links.new(rdiv.outputs[0], vz.inputs[1])
    nt.links.new(sepx.outputs["Z"], vz.inputs[0])
    nt.links.new(vz.outputs[0], vadd.inputs[0])
    L(uadd.outputs[0], comb.inputs["X"])
    L(vadd.outputs[0], comb.inputs["Y"])
    comb.inputs["Z"].default_value = 0.0
    L(comb.outputs[0], itex.inputs["Vector"])
    L(itex.outputs["Color"], hs_i.inputs["Color"])
    L(acos.outputs[0], mr.inputs["Value"])
    L(mw.outputs[0], mfin.inputs[1])
    L(hs_i.outputs["Color"], mfin.inputs[2])
    L(mr.outputs[0], mfin.inputs[0])
    L(mfin.outputs[0], bs.inputs["Base Color"])
    L(bs.outputs[0], out.inputs[0])
    setin(bs, "Roughness", 0.05)
    setin(bs, "IOR", 1.376)
    setin(bs, "Alpha", 1.0)
    setin(bs, "Coat Weight", 1.0)
    setin(bs, "Coat Roughness", 0.004)
    setin(bs, "Coat IOR", 1.376)
    setin(bs, "Specular IOR Level", 1.0)
    say("eye_rebuilt", {"nodes": len(nt.nodes), "iris_theta": 0.50,
                        "iris_fade": [0.485, 0.512], "iris_val_boost": 1.55})

cm = bpy.data.materials.get("Human.eye_cornea")
if cm and cm.node_tree:
    b = next((n for n in cm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b:
        setin(b, "Roughness", 0.008)
        setin(b, "Alpha", 0.10)
        say("cornea", {"alpha": b.inputs["Alpha"].default_value,
                       "rough": b.inputs["Roughness"].default_value})

# ================= 3) HAIR: AI strand alpha + bump detail =================
for mn, fac_lo, do_bump in (("Human.ponytail01_strands", 0.28, True), ("Human.ponytail01", 0.45, False)):
    m = bpy.data.materials.get(mn)
    if not m or not m.node_tree:
        continue
    nt = m.node_tree
    if nt.nodes.get("AI_HairAlpha") is not None:
        continue
    mathn = next((n for n in nt.nodes if n.type == "MATH" and n.operation == "GREATER_THAN"), None)
    bs = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if mathn is None or bs is None:
        say("hair_skip", mn)
        continue
    uvn = nt.nodes.get("UV Map")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "AI_HairMap"
    mp.inputs["Scale"].default_value = (2.4, 2.4, 1.0)
    mp.location = (mathn.location.x - 620, mathn.location.y - 320)
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.name = "AI_HairAlpha"
    ti.label = "AI strand alpha (seedream)"
    ti.image = img_hair
    ti.extension = "REPEAT"
    ti.location = (mathn.location.x - 400, mathn.location.y - 320)
    mrr = nt.nodes.new("ShaderNodeMapRange"); mrr.name = "AI_HairContrast"
    mrr.inputs["From Min"].default_value = 0.18
    mrr.inputs["From Max"].default_value = 0.60
    mrr.inputs["To Min"].default_value = 0.0
    mrr.inputs["To Max"].default_value = 1.0
    mrr.clamp = True
    mrr.location = (mathn.location.x - 160, mathn.location.y - 320)
    mm = nt.nodes.new("ShaderNodeMath"); mm.name = "AI_HairAlphaMul"
    mm.operation = "MULTIPLY"
    mm.inputs[1].default_value = 1.0 - fac_lo
    mm.location = (mathn.location.x + 40, mathn.location.y - 320)
    ma = nt.nodes.new("ShaderNodeMath"); ma.name = "AI_HairAlphaAdd"
    ma.operation = "ADD"
    ma.inputs[1].default_value = fac_lo
    ma.location = (mathn.location.x + 200, mathn.location.y - 320)
    mf = nt.nodes.new("ShaderNodeMath"); mf.name = "AI_HairAlphaOut"
    mf.operation = "MULTIPLY"
    mf.use_clamp = True
    mf.location = (mathn.location.x + 360, mathn.location.y - 200)
    L = nt.links.new
    L(uvn.outputs["UV"], mp.inputs["Vector"])
    L(mp.outputs["Vector"], ti.inputs["Vector"])
    L(ti.outputs["Color"], mrr.inputs["Value"])
    L(mrr.outputs[0], mm.inputs[0])
    L(mm.outputs[0], ma.inputs[0])
    L(mathn.outputs[0], mf.inputs[0])
    L(ma.outputs[0], mf.inputs[1])
    L(mf.outputs[0], bs.inputs["Alpha"])
    say("hair_alpha_" + mn, {"floor": fac_lo, "map_scale": 2.4, "nodes": len(nt.nodes)})
    if do_bump:
        oldb = next((n for n in nt.nodes if n.type == "BUMP"), None)
        nb = nt.nodes.new("ShaderNodeBump"); nb.name = "AI_HairBump"
        nb.inputs["Strength"].default_value = 0.30
        nb.inputs["Distance"].default_value = 0.003
        nb.location = (bs.location.x - 260, bs.location.y - 520)
        L(ti.outputs["Color"], nb.inputs["Height"])
        if oldb is not None:
            L(oldb.outputs["Normal"], nb.inputs["Normal"])
        L(nb.outputs["Normal"], bs.inputs["Normal"])
        tell = True
        say("hair_bump_" + mn, {"strength": 0.30, "distance": 0.003})

# ================= 4) pack + save as v3 =================
bpy.ops.file.pack_all()
for i in bpy.data.images:
    if i.source == "FILE" and not i.packed_file:
        i.pack()
fp_imgs = [i for i in bpy.data.images if i.source == "FILE"]
say("images", {"file_images": len(fp_imgs),
               "packed": sum(1 for i in fp_imgs if i.packed_file),
               "ai": [(i.name, list(i.size), bool(i.packed_file)) for i in fp_imgs if i.name.startswith("ai_")]})
DST = r"C:\Users\Administrator\gt23553\23553_athlete_expert_tex_v3.blend"
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
say("saved", {"path": DST, "bytes": os.path.getsize(DST)})
json.dump(log, open(OUT, "w"), ensure_ascii=False, indent=1)
print("FIX_AB2_TEX_DONE", flush=True)
