import bpy, json, sys

OUT = sys.argv[sys.argv.index("--") + 1]
log = []

# skin: soften AI rosy multiply layer 0.42 -> 0.30
g = bpy.data.node_groups.get("Human.body")
mx = g.nodes.get("AI_SkinMix") if g else None
if mx:
    old = mx.inputs[0].default_value
    mx.inputs[0].default_value = 0.30
    log.append({"skin_fac": [round(old, 3), 0.30]})

# hair: raise alpha floor so density is kept while keeping wispy variation
for mn, new_floor in (("Human.ponytail01_strands", 0.55), ("Human.ponytail01", 0.66)):
    m = bpy.data.materials.get(mn)
    if not m or not m.node_tree:
        continue
    nt = m.node_tree
    mm = nt.nodes.get("AI_HairAlphaMul")
    ma = nt.nodes.get("AI_HairAlphaAdd")
    if not mm or not ma:
        continue
    o = ma.inputs[1].default_value
    ma.inputs[1].default_value = new_floor
    mm.inputs[1].default_value = 1.0 - new_floor
    log.append({"hair_floor_" + mn: [round(o, 3), new_floor]})

bpy.ops.wm.save_mainfile()
json.dump(log, open(OUT, "w"), ensure_ascii=False, indent=1)
print("TUNE_DONE", log, flush=True)
