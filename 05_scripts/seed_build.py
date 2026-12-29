import bpy, os, sys, math
from mathutils import Vector

from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else r"C:\Users\Administrator\gt23553\23553_athlete_expert.blend"
BIB = argv[1] if len(argv) > 1 else r"C:\Users\Administrator\gt23553\bib_23553.png"
UD = LocationService.get_user_data()


def P(*a):
    return os.path.join(UD, *a)


def find_mhclo(folder, name):
    base = os.path.join(UD, folder, name)
    for root, _, files in os.walk(base):
        for f in sorted(files):
            if f.endswith(".mhclo"):
                return os.path.join(root, f)
    return None


for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

d = TargetService.get_default_macro_info_dict()
d["gender"] = 0.0          # female athlete
d["age"] = 0.36
d["muscle"] = 0.86
d["weight"] = 0.30
d["proportions"] = 0.88
d["height"] = 0.62
d["race"] = {"asian": 0.65, "caucasian": 0.35, "african": 0.0}

bm = HumanService.create_human(macro_detail_dict=d)
arm = HumanService.add_builtin_rig(bm, "game_engine")

skin = P("skins", "young_asian_female", "young_asian_female.mhmat")
HumanService.set_character_skin(skin, bm, skin_type="ENHANCED_SSS")

ASSETS = [
    ("Eyes", "eyes", "high-poly"),
    ("Eyebrows", "eyebrows", "eyebrow001"),
    ("Eyelashes", "eyelashes", "eyelashes01"),
    ("Teeth", "teeth", "teeth_base"),
    ("Hair", "hair", "ponytail01"),
    ("Clothes", "clothes", "female_sportsuit01"),
    ("Clothes", "clothes", "shoes06"),
]
for kind, folder, name in ASSETS:
    f = find_mhclo(folder, name)
    if not f:
        print("MISSING_ASSET", kind, name, flush=True)
        continue
    try:
        HumanService.add_mhclo_asset(f, bm, asset_type=kind)
    except Exception as e:
        print("ASSET_FAIL", kind, name, repr(e), flush=True)

# ---- rename to deliverable naming ----
NAMES = {
    "Human": "Athlete23553_Body",
    "Body": "Athlete23553_Body",
    "ponytail01": "Athlete23553_Hair",
    "female_sportsuit01": "Athlete23553_Kit",
    "high-poly": "Athlete23553_Eyes",
    "eyebrow001": "Athlete23553_Brows",
    "eyelashes01": "Athlete23553_Lashes",
    "teeth_base": "Athlete23553_Teeth",
    "shoes06": "Athlete23553_Shoes",
}
for o in list(bpy.data.objects):
    if o.type != "MESH":
        continue
    stem = o.name.split(".")[-1]
    base = o.name.split(".")[0]
    new = NAMES.get(stem) or NAMES.get(base)
    if new:
        o.name = new
        o.data.name = new
        o["asset_source"] = "MPFB2 / MakeHuman system assets (CC0) + GT 23553 edits"

# ---- race bib (decal plane skinned to chest bone) ----
body = bpy.data.objects.get("Athlete23553_Body")
zb = arm.data.bones.get("spine_03")
zn = arm.data.bones.get("neck_01")
zbz = (arm.matrix_world @ zb.head_local).z if zb else 1.0
znz = (arm.matrix_world @ zn.head_local).z if zn else 1.45
zc = zbz + 0.62 * (znz - zbz)
print("CHEST_ANCHOR", round(zbz, 3), round(znz, 3), round(zc, 3), flush=True)
ys = []
dg = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(dg)
me = ev.to_mesh()
for v in me.vertices:
    w = ev.matrix_world @ v.co
    if abs(w.x) < 0.07 and abs(w.z - zc) < 0.05:
        ys.append(w.y)
ev.to_mesh_clear()
yf = min(ys) if ys else -0.12
print("BIB_ANCHOR", round(zc, 3), round(yf, 3), len(ys), flush=True)

bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=8, size=1.0,
                                location=(0, yf - 0.012, zc))
bib = bpy.context.active_object
bib.name = "Athlete23553_Bib"
bib.data.name = "Athlete23553_Bib"
bw, bh = 0.185, 0.160
bib.scale = (bw, bh, 1)
bib.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

mat = bpy.data.materials.new("Athlete23553_BibMat")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes["Principled BSDF"]
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(BIB)
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.85
bib.data.materials.append(mat)

kit = bpy.data.objects.get("Athlete23553_Kit")
src = kit if kit else body
dg = bpy.context.evaluated_depsgraph_get()
ek = src.evaluated_get(dg)
km = ek.to_mesh()
mw = ek.matrix_world
verts = [mw @ v.co for v in km.vertices]
polys = [tuple(p.vertices) for p in km.polygons]
from mathutils.bvhtree import BVHTree
bvh = BVHTree.FromPolygons(verts, polys)
ek.to_mesh_clear()
inv = bib.matrix_world.inverted()
n_hit = 0
for v in bib.data.vertices:
    w = bib.matrix_world @ v.co
    hit, nrm, idx, dist = bvh.ray_cast(Vector((w.x, -1.0, w.z)), Vector((0, 1, 0)))
    if hit is not None:
        n_hit += 1
        w2 = hit + Vector((0, -0.006, 0))
        v.co = inv @ w2
bib.data.update()
print("BIB_PROJECT", n_hit, len(bib.data.vertices), flush=True)

# ---- glue the bib to the kit: copy kit vertex weights onto the bib ----
bib.vertex_groups.clear()
kit = bpy.data.objects.get("Athlete23553_Kit")
if kit is not None:
    from mathutils.kdtree import KDTree
    kd = KDTree(len(kit.data.vertices))
    for i, kv in enumerate(kit.data.vertices):
        kd.insert(kit.matrix_world @ kv.co, i)
    kd.balance()
    names = {g.index: g.name for g in kit.vertex_groups}
    for bv in bib.data.vertices:
        co, ki, dist = kd.find(bib.matrix_world @ bv.co)
        src_v = kit.data.vertices[ki]
        for g in src_v.groups:
            nm = names.get(g.group)
            if not nm:
                continue
            vgb = bib.vertex_groups.get(nm) or bib.vertex_groups.new(name=nm)
            vgb.add([bv.index], g.weight, "REPLACE")
    print("BIB_WEIGHTS", len(bib.vertex_groups), flush=True)

mod = bib.modifiers.new("Armature", "ARMATURE")
mod.object = arm
bib.parent = arm

# ---- stats ----
tot = 0
for o in bpy.data.objects:
    if o.type == "MESH":
        tot += len(o.data.polygons)
        print("OBJ", o.name, len(o.data.polygons), len(o.data.vertices),
              [m.type for m in o.modifiers], flush=True)
print("TOTALPOLY", tot, "BONES", len(arm.data.bones), flush=True)

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, os.path.getsize(OUT), flush=True)
