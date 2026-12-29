import numpy as np
from PIL import Image, ImageFilter, ImageOps

ROOT = "/home/ubuntuuser/work/gt/won/23553/assets_ai/"

# ---------- skin_tone: remove low-frequency shading, keep rosy chroma variation ----------
im = Image.open(ROOT + "skin_tone.jpg").convert("RGB")
a = np.asarray(im).astype(np.float32) / 255.0
small = np.asarray(im.filter(ImageFilter.GaussianBlur(26))).astype(np.float32) / 255.0
big = np.asarray(im.filter(ImageFilter.GaussianBlur(200))).astype(np.float32) / 255.0
target = a.mean(axis=(0, 1))
corr = small / np.maximum(big, 1e-3) * target[None, None, :]
# gentle saturation boost on red channel difference to keep blush
lum = corr.mean(axis=2, keepdims=True)
corr = lum + (corr - lum) * 1.25
corr = np.clip(corr, 0, 1)
out = Image.fromarray((corr * 255).astype(np.uint8))
# make tileable: mirror-blend edges (offset by half and cross-fade)
w, h = out.size
arr = np.asarray(out).astype(np.float32) / 255.0
rolled = np.roll(arr, (h // 2, w // 2), axis=(0, 1))
mask = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 140.0, 0, 1)
mx = mask[None, :, None] * mask[:, None, None]
tile = arr * mx + rolled * (1 - mx)
out = Image.fromarray((np.clip(tile, 0, 1) * 255).astype(np.uint8))
out.save(ROOT + "skin_tone.jpg", "JPEG", quality=96, subsampling=0)
s = np.asarray(out).astype(np.float32) / 255.0
print("skin", out.size, "mean", np.round(s.mean((0, 1)), 4), "R-B", round(float(s[..., 0].mean() - s[..., 2].mean()), 4),
      "std", np.round(s.reshape(-1, 3).std(0), 4))

# ---------- iris: is it already centered/black bg? just verify stats ----------
bi = np.asarray(Image.open(ROOT + "iris.jpg").convert("RGB")).astype(np.float32) / 255.0
print("iris corner max", round(float(bi[:40, :40].max()), 3), "center", np.round(bi[512, 512], 3),
      "mid-ring", np.round(bi[512, 800], 3), "mean", np.round(bi.mean((0, 1)), 3))

# ---------- hair_alpha: grayscale alpha, mirror-tileable, level stretch ----------
hi = Image.open(ROOT + "hair_alpha.png").convert("L")
ha = np.asarray(hi).astype(np.float32) / 255.0
print("hair raw: mean", round(float(ha.mean()), 4), "min", round(float(ha.min()), 3), "max", round(float(ha.max()), 3),
      "white>0.5 frac", round(float((ha > 0.5).mean()), 4))
# mirror-offset tile blend on alpha
w, h = hi.size
rolled = np.roll(ha, (h // 2, w // 2), axis=(0, 1))
m = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 100.0, 0, 1)
mx = m[None, :] * m[:, None]
t = ha * mx + rolled * (1 - mx)
# level stretch: crush bg to 0, lift strands
t = np.clip((t - 0.06) / 0.62, 0, 1)
t = np.clip(t * 1.15, 0, 1)
him = Image.fromarray((t * 255).astype(np.uint8)).convert("RGBA")
him.save(ROOT + "hair_alpha.png", "PNG")
print("hair out: mean", round(float(t.mean()), 4), "max", round(float(t.max()), 3),
      "white>0.5 frac", round(float((t > 0.5).mean()), 4))
