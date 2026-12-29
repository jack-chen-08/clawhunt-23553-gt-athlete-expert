import numpy as np
from PIL import Image

ATLAS = "/mnt/c/Users/Administrator/gt23553/eye_atlas_src.png"
AI = "/home/ubuntuuser/work/gt/won/23553/assets_ai/iris.jpg"
OUT = "/mnt/c/Users/Administrator/gt23553/tex_ai/eye_atlas_ai.png"

at = np.asarray(Image.open(ATLAS).convert("RGB")).astype(np.float32) / 255.0
H, W, _ = at.shape

# --- sclera branch, same numbers as the AB round: HueSat(sat 0.35, val 1.30) then mix 0.42 warm white
hsv = np.asarray(Image.open(ATLAS).convert("HSV")).astype(np.float32) / 255.0
hsv[..., 1] *= 0.35
hsv[..., 2] = np.clip(hsv[..., 2] * 1.30, 0, 1)
scl = np.asarray(Image.fromarray((hsv * 255).astype(np.uint8), "HSV").convert("RGB")).astype(np.float32) / 255.0
warm = np.array([0.94, 0.91, 0.87], dtype=np.float32)
scl = scl * (1 - 0.42) + warm * 0.42

# --- iris blobs (cx, cy in PIL pixel coords, R)
BLOBS = [(724.1, 301.7, 117.0), (298.1, 723.7, 117.0)]
ai = Image.open(AI).convert("RGB")
ai_np = np.asarray(ai).astype(np.float32) / 255.0
AH, AW, _ = ai_np.shape

# how bright was the old iris (after x2.15)? and how bright is our AI iris?
old_v = at[187:424, 605:839]
print("old_iris_mean_rgb", old_v.reshape(-1, 3).mean(0).round(3))
print("ai_iris_mean_rgb", ai_np.reshape(-1, 3).mean(0).round(3))
target = old_v.reshape(-1, 3).mean(0) * 2.15 * 0.55   # a bit calmer than x2.15 on old
ai_mean = ai_np.reshape(-1, 3).mean(0)
boost_vec = np.clip(target / np.maximum(ai_mean, 1e-3), 0.6, 2.4)
print("boost_vec", boost_vec.round(3))


def sample(nx, ny):
    """nx, ny in [-1,1] for the iris disc; bilinear sample of ai_np"""
    u = (0.5 + 0.5 * nx) * (AW - 1)
    v = (0.5 - 0.5 * ny) * (AH - 1)
    x0 = np.floor(u).astype(int); y0 = np.floor(v).astype(int)
    fx = (u - x0)[..., None]; fy = (v - y0)[..., None]
    x0 = np.clip(x0, 0, AW - 2); y0 = np.clip(y0, 0, AH - 2)
    c = (ai_np[y0, x0] * (1 - fx) * (1 - fy) + ai_np[y0, x0 + 1] * fx * (1 - fy) +
         ai_np[y0 + 1, x0] * (1 - fx) * fy + ai_np[y0 + 1, x0 + 1] * fx * fy)
    return c


out = scl.copy()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
for cx, cy, R in BLOBS:
    dx = (xx - cx) / R
    dy = (yy - cy) / R
    r = np.sqrt(dx * dx + dy * dy)
    inside = r < 1.2
    samp = sample(dx, dy)
    # note: atlas image row 0 = top; UV v increases upward -> flip y when sampling
    iris = np.clip(samp * boost_vec, 0, 1)
    t = np.clip((1.02 - r) / 0.12, 0, 1)          # feather 0.90..1.02
    m = (t * t * (3 - 2 * t))[..., None]
    out = np.where(inside[..., None], scl * (1 - m) + iris * m, out)
    print("pasted", cx, cy, R, "mean_after", out[int(cy - 60):int(cy + 60), int(cx - 60):int(cx + 60)].reshape(-1, 3).mean(0).round(3))

Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(OUT)
print("WROTE", OUT)
