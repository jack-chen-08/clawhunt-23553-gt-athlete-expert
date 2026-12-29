import bpy, math, sys, os

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND = argv[0]
NFR = int(argv[1]) if len(argv) > 1 else 32
FPS = 24

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")

sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start = 1
sc.frame_end = NFR

arm.location.z = 0.0
for pb in arm.pose.bones:
    pb.rotation_mode = "XYZ"

R = math.radians


def kf(name, frame, rot=None, loc=None):
    pb = arm.pose.bones.get(name)
    if pb is None:
        print("NOBONE", name, flush=True)
        return
    if rot is not None:
        pb.rotation_euler = (R(rot[0]), R(rot[1]), R(rot[2]))
        pb.keyframe_insert("rotation_euler", frame=frame)
    if loc is not None:
        pb.location = loc
        pb.keyframe_insert("location", frame=frame)


def run_pose(t):
    """t in [0,1) run cycle phase. Returns dict bone->(rx,ry,rz) deg."""
    s = math.sin(2 * math.pi * t)
    c = math.cos(2 * math.pi * t)
    s2 = math.sin(4 * math.pi * t)
    P = {}
    # legs: forward swing about local X (negative = forward, front is -Y)
    for side, off in (("l", 0.0), ("r", 0.5)):
        tt = (t + off) % 1.0
        cc = math.cos(2 * math.pi * tt)
        ss = math.sin(2 * math.pi * tt)
        thigh = -42 * cc - 6
        knee = 16 + 78 * max(0.0, math.sin(2 * math.pi * (tt + 0.12))) ** 1.4
        ankle = -12 * cc + 6
        P["thigh_" + side] = (thigh, 0, 0)
        P["calf_" + side] = (knee, 0, 0)
        P["foot_" + side] = (ankle + knee * 0.35, 0, 0)
        P["ball_" + side] = (-10 - 12 * max(0.0, -ss), 0, 0)
        # arms swing opposite to same-side leg
        P["upperarm_" + side] = (-14 + 40 * cc, 0, -40 if side == "l" else 40)
        P["lowerarm_" + side] = (45 + 8 * cc, 0, 0)
        P["hand_" + side] = (0, 0, 0)
        P["clavicle_" + side] = (0, 0, 0)
    P["pelvis"] = (-10, 0, 4 * s)
    P["spine_01"] = (20, 0, 0)
    P["spine_02"] = (12, 0, 6 * s)
    P["spine_03"] = (8, 0, 4 * s)
    P["neck_01"] = (8, 0, 0)
    P["head"] = (-22, 0, -3 * s)
    return P


STEP = 2
for f in range(1, NFR + 2, STEP):
    t = ((f - 1) % NFR) / NFR
    pose = run_pose(t)
    for name, rot in pose.items():
        kf(name, f, rot=rot)
    # pelvis vertical bounce (bone local Y = along bone)
    bounce = 0.035 * math.sin(4 * math.pi * t + math.pi / 2) - 0.02
    kf("pelvis", f, loc=(0, bounce, 0))

# smooth keyframes
try:
    for fc in arm.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
except Exception as e:
    print("FCURVE_WARN", repr(e), flush=True)

# ---- auto grounding: lowest foot point touches z=0 at contact frames ----
def foot_min_z():
    lo = 9e9
    sh = bpy.data.objects.get("Athlete23553_Shoes")
    if sh is not None:
        dg = bpy.context.evaluated_depsgraph_get()
        ev = sh.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        for v in me.vertices:
            z = (mw @ v.co).z
            if z < lo:
                lo = z
        ev.to_mesh_clear()
        return lo
    for n in ("foot_l", "foot_r", "ball_l", "ball_r"):
        pb = arm.pose.bones.get(n)
        if not pb:
            continue
        for v in (pb.head, pb.tail):
            lo = min(lo, (arm.matrix_world @ v).z)
    return lo


lo = 9e9
cf = 1
for f in range(1, NFR + 1):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    z = foot_min_z()
    if z < lo:
        lo, cf = z, f
print("CONTACT_FRAME", cf, round(lo, 3), flush=True)
arm.location.z -= (lo - 0.004)
bpy.context.view_layer.update()
print("GROUND_SHIFT", round(-(lo - 0.004), 3), flush=True)

print("ACTION", arm.animation_data.action.name, "frames", sc.frame_start, sc.frame_end, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("SAVED_ANIM", BLEND, os.path.getsize(BLEND), flush=True)
